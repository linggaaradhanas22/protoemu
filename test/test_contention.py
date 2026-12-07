# SPDX-License-Identifier: Apache-2.0

from collections import defaultdict
from fractions import Fraction
from types import SimpleNamespace

import cocotb

from models.benchmarks.cycle import Peer, Pins
from models.benchmarks.encoded import Image
from models.benchmarks.g4_isa import MASK, assemble, execute
from models.benchmarks.g4_pad_encoding import PIN_ORDERS
from models.benchmarks.g4_payload import PayloadProbe, build as overlap_image, prepare
from models.benchmarks.g4_suite import DECODE, FORMATS, i2c_program, spi_program
from models.benchmarks.i2c_fixture import I2CCase, I2CPeer, i2c_check
from models.benchmarks.run_encoded import words_to_bytes
from models.benchmarks.spi_uart import OVERLAP_RX, RX, TX, SPIPeer, spi_check, uart_rx_check, uart_stimulus
from test import DONE, EMPTY, FAULTED, READ, START, STOP, WRITE, PinHost, word16


WRAP = MASK - 63
SPI_WORD = int.from_bytes(bytes(TX), 'big')
SPI_RESULT = int.from_bytes(bytes(RX), 'big')


class Peers(Peer):
    def __init__(self, *members):
        self.members = members

    def before_dut(self, bus, at, updates):
        return {pin: level for member in self.members for pin, level in member.before_dut(bus, at, updates).items()}

    def observe(self, bus, at, changes):
        for member in self.members:
            member.observe(bus, at, changes)


class Scoreboard:
    """Rebuild scheduled pad state from accepted transactions, not the DUT update bus."""

    def __init__(self, host, bus, epoch):
        self.host, self.bus, self.epoch = host, bus, epoch
        chip = host.dut.user_project
        self.timer = chip.timer.cycle
        self.ports = {name: getattr(chip, name) for name in (
            'drive_valid drive_ctx drive_ready drive_deadline drive_mask drive_value drive_oe '
            'capture_arm capture_consume capture_ctx capture_pin capture_mode capture_stamp capture_bit '
            'flush core_done core_faulted ingress_pop egress_push open_drain'
        ).split()}
        self.core = {name: getattr(chip.core, name) for name in (
            'runnable boundary chosen fetch_live fetch_ctx retry'
        ).split()}
        self.open_drain = self.read('open_drain')
        self.schedule = defaultdict(list)
        self.capture_slots = {}
        self.captures, self.samples = [], []
        self.capture_modes = []
        self.admitted, self.retired, self.flushed, self.blocked = [], [], [], []
        self.full = self.peak = self.longest_wait = 0
        self.slack = []
        self.since = [None, None]
        self.transfers = [0, 0]
        self.pushes = []
        self.prev = (0, 0)

    def read(self, name):
        return int((self.ports[name] if name in self.ports else self.core[name]).value)

    def arbitration(self, t):
        ready = self.read('runnable')
        if self.read('fetch_live'):
            ready &= ~(1 << self.read('fetch_ctx'))
        for ctx in range(2):
            if not ready & (1 << ctx):
                self.since[ctx] = None
            elif self.since[ctx] is None:
                self.since[ctx] = t
        if self.read('boundary'):
            chosen = self.read('chosen')
            self.longest_wait = max(self.longest_wait, t - self.since[chosen])
            self.since[chosen] = None

    async def edge(self, t):
        self.bus.advance(t)
        if self.read('flush'):
            self.flushed.extend(event for events in self.schedule.values() for event in events)
            self.schedule.clear()
            self.capture_slots.clear()
            expected = (0, 0)
        else:
            self.arbitration(t)
            count = sum(map(len, self.schedule.values()))
            due = self.schedule.pop(t, [])
            expected = self.prev
            driven = 0
            for event in due:
                _, _, mask, value, oe = event
                assert not driven & mask
                driven |= mask
                expected = ((expected[0] & ~mask) | (value & mask & ~self.open_drain),
                            (expected[1] & ~mask) | (oe & mask & ~(self.open_drain & value)))
                self.retired.append(event)
            if self.read('drive_valid'):
                deadline = (self.read('drive_deadline') - self.epoch) & MASK
                ctx = self.read('drive_ctx')
                if self.read('drive_ready'):
                    assert 0 < deadline - t <= MASK // 2
                    event = (deadline, ctx, self.read('drive_mask'), self.read('drive_value'), self.read('drive_oe'))
                    self.schedule[deadline].append(event)
                    self.admitted.append((t, event, count - len(due), bool(self.read('retry'))))
                    self.slack.append(deadline - t)
                elif count == 4 and not due:
                    self.full += 1
                    self.blocked.append((t, ctx, deadline))
            self.peak = max(self.peak, sum(map(len, self.schedule.values())))
            assert self.peak <= 4
            if self.read('capture_arm'):
                ctx = self.read('capture_ctx')
                assert ctx not in self.capture_slots
                self.capture_slots[ctx] = (tuple(self.bus.idle)[self.read('capture_pin')], self.read('capture_mode'))
            if self.read('capture_consume'):
                ctx = self.read('capture_ctx')
                pin, mode = self.capture_slots.pop(ctx)
                stamp, bit = self.read('capture_stamp'), self.read('capture_bit')
                observed = (stamp - self.epoch) & MASK
                assert observed < t
                self.captures.append((observed, ctx, pin, bit, stamp))
                self.capture_modes.append(mode)
                if mode == 0:
                    self.samples.append((observed, pin, bit))
            self.transfers[0] += self.read('ingress_pop').bit_count()
            self.transfers[1] += self.read('egress_push').bit_count()
            if self.read('egress_push') & 1:
                self.pushes.append(t)

        levels = sum(self.bus.level[pin] << i for i, pin in enumerate(self.bus.idle))
        await self.host.step(uio_in=levels)
        value, oe = self.host.pins
        assert (value, oe) == expected, (t, (value, oe), expected)
        prev_value, prev_oe = self.prev
        changed = (prev_oe ^ oe) | ((prev_value ^ value) & oe)
        if changed:
            self.bus.apply(t, 'dut', {pin: ((value >> i) & 1) if oe & (1 << i) else None
                                     for i, pin in enumerate(self.bus.idle) if changed & (1 << i)})
        self.prev = value, oe

    async def run(self, limit):
        assert int(self.timer.value) == self.epoch
        for t in range(limit):
            await self.edge(t)
            if self.read('core_done') and not self.bus.events:
                assert not self.capture_slots and not self.flushed and not self.schedule
                assert sorted(self.retired) == sorted(event for _, event, _, _ in self.admitted)
                self.end = t
                return
            if self.read('core_faulted'):
                # Keep watching past any queued post-fault deadline.
                end = max([t + 4, *(event[0] + 2 for event in self.flushed)])
                for later in range(t + 1, end + 1):
                    await self.edge(later)
                assert not self.schedule and not self.capture_slots
                assert sorted(self.retired + self.flushed) == sorted(event for _, event, _, _ in self.admitted)
                return
        raise AssertionError(f'image did not finish within {limit} clocks')

    def metrics(self):
        return self.peak, self.longest_wait, min(self.slack, default=None)


async def run_image(host, code, entries, owners, ingress, bus, epoch, *, limit, open_drain=0):
    await host.reset()
    await host.load_binary(code, entries, owners, open_drain)
    for ctx, words in enumerate(ingress):
        for word in words:
            await host.command(WRITE, body=bytes([ctx]) + word16(word))
    await host.request(START, close=False)
    bench = Scoreboard(host, bus, epoch)
    # Deposit the counter only in simulation. The fourth edge launches the core;
    # its first fetch is the next edge, matching the model's elapsed cycle zero.
    bench.timer.value = (epoch - 4) & MASK
    await host.step(4, ui_in=1, uio_in=sum(level << i for i, level in enumerate(bus.idle.values())))
    await bench.run(limit)
    await host.reply()  # No host command or reply was clocked during the protocol work.
    return bench


def reference(code, entries, bus, owners, ingress, epoch, limit):
    image = Image((code,), entries, (b'',) * len(entries))
    endpoint, _ = prepare(image, ingress, enabled=(1 << len(entries)) - 1,
                          owner0=owners[0], owner1=owners[1])
    programs = [execute(code, pc, tuple(bus.idle), bus.open_drain, epoch, table=DECODE) for pc in entries]
    writable = [{pin for i, pin in enumerate(bus.idle) if mask & (1 << i)} for mask in owners][:len(entries)]
    probe = PayloadProbe(programs, bus, writable, epoch=epoch, endpoint=endpoint)
    probe.run(limit)
    assert not any(endpoint.ingress)
    return probe, list(map(list, endpoint.egress))


async def check_protocol(host, code, entries, owners, ingress, make_bus, epoch, limit, open_drain=0):
    model, results = reference(code, entries, make_bus(), owners, ingress, epoch, limit)
    rtl = await run_image(host, code, entries, owners, ingress, make_bus(), epoch, limit=limit, open_drain=open_drain)
    assert not rtl.read('core_faulted')
    assert sorted(rtl.captures) == sorted(model.capture_log), 'capture times/values differ from reference'
    def dut_trace(bus):
        # Simultaneous writes to different pads have no ordering within an edge.
        return sorted((t, pin, val) for t, side, pin, val in bus.raw if side == 'dut')

    assert dut_trace(rtl.bus) == dut_trace(model.bus), 'drive trace differs from reference'
    assert rtl.transfers == [sum(map(len, ingress)), sum(map(len, results))]
    for ctx, words in enumerate(results):
        for word in words:
            await host.command(READ, body=bytes([ctx]), returned=word16(word))
        await host.command(READ, EMPTY, body=bytes([ctx]))
    await host.command(STOP, returned=bytes((DONE, 0, 0, 0)))
    return rtl, results


def spi_starts(bus):
    return [t for t, pin, level in bus.edges if pin == 'cs' and level == 0]


async def overlap(host, epoch, phase, tx):
    profile = overlap_image(0)
    period = Fraction(3125, 6)

    def make_bus():
        pins = {pin: int(pin in ('cs', 'uart_rx')) for pin in PIN_ORDERS['overlap']}
        bus = Pins(pins, peer=SPIPeer(0, 30))
        uart_stimulus(bus, phase, period, OVERLAP_RX)
        return bus

    rtl, (uart, spi) = await check_protocol(host, profile.programs[0], profile.entries, (0, 0x0b),
                                            ((), tx), make_bus, epoch, 20_000)
    errors, _, spans = spi_check(rtl.bus, words_to_bytes(spi), 0, 30, [360, 5550], transmit=words_to_bytes(tx))
    uart_errors, _ = uart_rx_check(SimpleNamespace(samples=rtl.samples, report={'uart_rx': uart}),
                                   OVERLAP_RX, phase, period)
    assert not errors and not uart_errors, errors + uart_errors
    assert all(any(a < t < b for t, pin, _ in rtl.bus.edges if pin == 'uart_rx') for a, b in spans)
    return rtl.metrics()


@cocotb.test()
async def test_concurrent_uart_spi(dut):
    """TEST-ACC-008: UART RX and two mode-0 SPI exchanges run concurrently at 60 MHz."""
    host = PinHost(dut, half=4, guard=5)
    profile = overlap_image(0)
    period = Fraction(3125, 6)

    def make_bus():
        pins = {pin: int(pin in ('cs', 'uart_rx')) for pin in PIN_ORDERS['overlap']}
        bus = Pins(pins, peer=SPIPeer(0, 30))
        uart_stimulus(bus, Fraction(28), period, OVERLAP_RX)
        return bus

    rtl, (uart, spi) = await check_protocol(host, profile.programs[0], profile.entries, (0, 0x0b),
                                            ((), (SPI_WORD, SPI_WORD)), make_bus, 0, 20_000)
    errors, margin, spans = spi_check(rtl.bus, words_to_bytes(spi), 0, 30, [360, 5550],
                                      transmit=words_to_bytes((SPI_WORD, SPI_WORD)))
    uart_errors, _ = uart_rx_check(SimpleNamespace(samples=rtl.samples, report={'uart_rx': uart}),
                                   OVERLAP_RX, Fraction(28), period)
    assert not errors and not uart_errors, errors + uart_errors
    assert len(spans) == 2
    assert all(any(a < t < b for t, pin, _ in rtl.bus.edges if pin == 'uart_rx') for a, b in spans)
    assert margin is not None and margin[0] >= 0
    dut._log.info('UART RX %d bytes with %d SPI exchanges, minimum SPI margin %s clocks',
                  len(OVERLAP_RX), len(spans), margin[0])


async def stretched(host, epoch):
    case = I2CCase('combined', True, 600)
    i2c = i2c_program(True, case.variant)
    spi = spi_program(0, 30)
    # Make room for both startup sequences before the first deadline. Change only launch offsets.
    assert i2c[2] == ('addoff', 16) and spi[4:6] == [('pad', 0, 0, 1, 16), ('addoff', 32)]
    i2c[2] = ('addoff', 64)
    spi[4:6] = [('pad', 0, 0, 1, 64), ('addoff', 80)]
    code, labels = assemble(['i2c_entry', *i2c, 'spi_entry', *spi], formats=FORMATS)

    def make_bus():
        pads = ('cs', 'mosi', 'miso', 'sclk', 'unused4', 'unused5', 'scl', 'sda')
        return Pins({pin: int(pin in ('cs', 'scl', 'sda')) for pin in pads}, open_drain=('scl', 'sda'),
                    peer=Peers(I2CPeer(case), SPIPeer(0, 30)))

    rtl, (i2c_words, spi_words) = await check_protocol(host, code, (labels['i2c_entry'], labels['spi_entry']),
                                                      (0xc0, 0x0b), ((SPI_WORD,), (SPI_WORD,)), make_bus,
                                                      epoch, 15_000, open_drain=0xc0)
    error_i2c, _ = i2c_check(rtl.bus, {'i2c_ok': [i2c_words[-1] == 0],
                                       'i2c_rx': words_to_bytes(i2c_words[:-1])}, case)
    starts = spi_starts(rtl.bus)
    assert len(starts) == 1 and any(starts[0] < t < starts[0] + 950 for t, pin, _ in rtl.bus.edges if pin == 'scl')
    error_spi, _, _ = spi_check(rtl.bus, words_to_bytes(spi_words), 0, 30, starts)
    assert not error_i2c and not error_spi, error_i2c + error_spi
    return rtl.metrics()


async def queue_pressure(host, overcommit):
    delay = 60 if overcommit else 80
    code, labels = assemble([
        ('edge_save', 6, 1), ('pad', 0, 1, 1, 60), ('pad', 1, 1, 1, 100),
        ('set', 7, 3), ('drivev', 7, 2, 132), ('cap', 6, 1, 0, 180), ('host_put', 1), ('halt',),
        'other', ('edge_save', 7, 1), ('pad', 3, 1, 1, 60), ('fence', 32), ('pad', 4, 1, 1, delay),
        ('cap', 7, 1, 0, 180), ('host_put', 1), ('halt',),
    ], formats=FORMATS)

    def make_bus():
        bus = Pins({f'p{i}': 0 for i in range(8)})
        bus.external(20, {'p6': 1, 'p7': 1})
        bus.external(170, {'p6': 0})
        return bus

    if overcommit:
        rtl = await run_image(host, code, (0, labels['other']), (7, 0x18), ((), ()), make_bus(), WRAP, limit=230)
        assert rtl.read('core_faulted') and rtl.prev == (0, 0)
        assert [event[0] for event in rtl.retired] == [82, 82]
        assert sorted(event[0] for event in rtl.flushed) == [122, 154]
        assert not any(pin == 'p4' for _, side, pin, _ in rtl.bus.raw if side == 'dut')
        await host.command(STOP, returned=bytes((FAULTED, 1, labels['other'] + 3, 5)))
    else:
        rtl, results = await check_protocol(host, code, (0, labels['other']), (7, 0x18), ((), ()), make_bus, WRAP, 230)
        assert results == [[0], [1]]
        simultaneous = [(t, ctx) for t, ctx, _, _, _ in rtl.captures]
        assert sorted(simultaneous) == [(22, 0), (22, 1), (202, 0), (202, 1)]
        # The mixed-enable vector used the last slot. The deferred compact drive
        # reuses credit on the first due edge without moving its saved deadline.
        assert [(event, before, retry) for _, event, before, retry in rtl.admitted if event[2] == 3] == [
            ((154, 0, 3, 0, 2), 3, False)]
        assert [(t, event[0], retry) for t, event, _, retry in rtl.admitted if event[2] == 0x10] == [(82, 102, True)]
        assert {(pin, level) for t, side, pin, level in rtl.bus.raw if t == 154 and side == 'dut'} == {
            ('p0', None), ('p1', 0)}
    assert rtl.peak == 4 and rtl.full and rtl.blocked[-1][1:] == (1, 22 + delay)
    return rtl.metrics()


@cocotb.test()
async def test_shared_issue_deadlines(dut):
    """TEST-INT-001: Compare shared-issue protocol and directed deadline traces with G4."""
    host = PinHost(dut, half=4, guard=5)
    results = {}
    for epoch in (0, WRAP):
        for phase in (Fraction(28), Fraction(65, 2), Fraction(36)):
            results[f'overlap epoch={epoch} phase={phase}'] = await overlap(host, epoch, phase, (SPI_WORD, SPI_WORD))
        results[f'stretched I2C + SPI epoch={epoch}'] = await stretched(host, epoch)
    results['changed SPI word'] = await overlap(host, WRAP, Fraction(65, 2), (SPI_WORD, 0x53a9))
    results['queue pressure'] = await queue_pressure(host, False)
    results['overcommit'] = await queue_pressure(host, True)
    for case, (peak, wait, slack) in results.items():
        dut._log.info('%s: peak=%d, max wait=%d clocks, min slack=%d clocks', case, peak, wait, slack)
