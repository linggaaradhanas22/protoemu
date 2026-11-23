# SPDX-License-Identifier: Apache-2.0

import cocotb

from models.benchmarks.test_g4_stop import machine, queue_then_fault, queue_then_halt
from test import (
    BAD, BEGIN, COMMIT, COMPLETE, DATA, DONE, EMPTY, FAULTED, HALT, OK, READ, RET, RUNNING,
    SAVE_NOW, START, STATE, STOP, WRITE, PinHost, bits, edge_save, frame, image, pad, word16,
)


CTX0 = b'\0'
STATE_RUNNING = bytes((RUNNING, 0, 0, 0))
BAD_FETCH, BAD_STACK, BAD_TIME = 1, 3, 4
DRIVE_FIRST, DRIVE_LATE = 24, 1536
GET_R1, PUT_R1 = 23 | 1 << 5, 24 | 1 << 5
EDGE_DELTA_R1 = 26 | 1 << 5 | 1 << 8 | 1 << 10  # rising on pad 1


class Boundary(PinHost):
    def __init__(self, dut):
        super().__init__(dut, half=4, guard=5)
        self.chip = dut.user_project
        self.watch_uncommitted = False

    def read(self, signal):
        return int(getattr(self.chip, signal).value)

    async def until(self, edge, **pins):
        assert edge >= self.edges, f'missed edge {edge} (now {self.edges})'
        await self.step(edge - self.edges, **pins)

    async def step(self, n=1, **pins):
        if not self.watch_uncommitted:
            await super().step(n, **pins)
            return
        for index in range(n):
            await super().step(1, **(pins if index == 0 else {}))
            assert not self.read('fetch_req_valid') and not self.read('fetch_rsp_valid')
            assert self.pins == (0, 0)

    async def first_drive(self):
        for _ in range(90):
            if self.pins == (1, 1):
                return self.edges
            await self.step()
        raise AssertionError('committed START did not drive pad 0')

    def assert_flushed(self):
        assert self.pins == (0, 0)
        assert self.read('drive_empty') and not int(self.chip.capture.occupied.value)
        assert not self.read('fetch_req_valid') and not self.read('fetch_rsp_valid')
        assert not self.read('ingress_pop') and not self.read('egress_push')
        assert int(self.chip.core.stamp_valid.value) == 0
        assert all(int(self.chip.core.wait_kind[ctx].value) == 0 for ctx in range(2))

    async def arm_stop_case(self, tail=EDGE_DELTA_R1):
        offset = DRIVE_LATE - 128
        await self.load([SAVE_NOW, pad(0, DRIVE_FIRST), 16 | offset << 5, pad(0, 128, 0), tail, PUT_R1, HALT])
        await self.request(START)
        first = await self.first_drive()
        return first + DRIVE_LATE - DRIVE_FIRST

    async def check_clean_reload(self):
        await self.command(START, STATE)
        await self.load([pad(0, 30)])  # First instruction needs a fresh saved timestamp.
        await self.command(START)
        await self.command(READ, EMPTY, body=CTX0)
        await self.command(STOP, returned=bytes((FAULTED, 0, 0, BAD_TIME)))
        assert self.pins == (0, 0)


async def malformed_reload(s):
    await s.reset()
    s.watch_uncommitted = True
    cfg = bytes((3, 1, 0, 0, 1, 0, 0))
    code = image([SAVE_NOW, pad(0, 32), HALT])
    data = bits(frame(DATA, code))
    for broken in (data[:-1] + [1 - data[-1]], data[:-32]):
        await s.command(BEGIN, body=cfg)
        await s.transfer(broken)
        await s.reply(BAD)
        await s.command(COMMIT, BAD)
        await s.command(START, STATE)
        assert not s.read('image_valid') and not s.read('fetch_req_valid')
        assert s.pins == (0, 0)

    await s.command(BEGIN, body=cfg)
    await s.command(DATA, body=code)
    await s.command(START, STATE)  # Valid data alone is not a published image.
    assert not s.read('image_valid') and not s.read('fetch_req_valid')
    await s.command(COMMIT, COMPLETE)
    s.watch_uncommitted = False
    await s.command(START)
    assert s.pins == (1, 1)
    await s.command(STOP, returned=bytes((DONE, 0, 0, 0)))
    await s.load([11 | 1 << 5])  # Jump into the old (physically retained) second word.
    await s.command(START)
    assert s.pins == (0, 0)
    await s.command(STOP, returned=bytes((FAULTED, 0, 1, BAD_FETCH)))


async def release_priority(s, how):
    await s.reset()
    due = await s.arm_stop_case()
    await s.reply()
    assert int(s.chip.core.wait_kind[0].value) == 2, 'EDGE_DELTA is not pending'
    if how == 'stop':
        await s.request(STOP, close=False)
        await s.until(due - 4)
        await s.step(ui_in=1)  # CS reaches the loader on due - 1.
    else:
        await s.until(due - 3)
    await s.step(uio_in=2, **({'ena': 0} if how == 'deselect' else {}))
    await s.step()
    assert s.edges == due - 1 and s.pins == (1, 1)
    assert not s.read('capture_ready')
    if how == 'stop':
        assert s.read('flush') and not s.ready
    await s.step(**({'rst_n': 0} if how == 'reset' else {}))
    assert s.edges == due
    s.assert_flushed()
    await s.step(6)
    s.assert_flushed()
    if how == 'stop':
        await s.reply(OK, STATE_RUNNING)
    else:
        assert not s.ready
        await s.reset()
    await s.check_clean_reload()


async def blocked_payload(s):
    await s.reset()
    due = await s.arm_stop_case(GET_R1)
    await s.reply()
    assert int(s.chip.core.wait_kind[0].value) == 3
    await s.command(STOP, returned=STATE_RUNNING)
    await s.until(max(s.edges, due + 1))
    s.assert_flushed()
    await s.load([GET_R1, PUT_R1, HALT])
    await s.command(START)
    await s.command(READ, EMPTY, body=CTX0)
    await s.command(WRITE, body=CTX0 + word16(0x1234))
    await s.command(READ, body=CTX0, returned=word16(0x1234))
    await s.command(READ, EMPTY, body=CTX0)
    await s.command(STOP, returned=bytes((DONE, 0, 0, 0)))


async def uncertain_reply(s, op):
    await s.reset()
    due = await s.arm_stop_case()
    if op == START:
        # Lose the reply after START has executed. An abbreviated reply must not restart it.
        await s.wait_reply()
        await s.transfer([1] * 11)
        assert s.ready and s.read('image_running')
    else:
        await s.reply()
        await s.request(WRITE, CTX0 + word16(0x6a82))
        await s.wait_reply()
        expected = bits(frame(OK))
        received = await s.transfer([1] * len(expected))
        assert received == expected and not s.ready
        # Corrupt what the peer sampled, not the transmitted request or the ASIC state.
        received[-1] ^= 1
        assert received[:-16] == expected[:-16] and received[-16:] != expected[-16:]
        assert s.read('ingress_ready') == 1 and s.read('ingress_words') & 0xffff == 0x6a82

    # Recovery peer sends no more requests. Reset wins even with a due pad update.
    await s.until(due - 1)
    assert s.pins == (1, 1)
    await s.step(1, rst_n=0, ui_in=1)
    s.assert_flushed()
    await s.step(3)
    assert not s.ready and not s.read('image_valid') and not s.read('ingress_ready')
    await s.step(120, rst_n=1)
    await s.command(START, STATE)
    await s.load([SAVE_NOW, pad(0, 32), HALT])
    await s.step(40)
    assert s.pins == (0, 0), 'recovery automatically started the new image'
    await s.command(START)
    assert s.pins == (1, 1)
    await s.command(STOP, returned=bytes((DONE, 0, 0, 0)))


async def fault_order(s, pending):
    await s.reset()
    fault_delay = 480
    # The other context is halted, waiting for a due sample, in a future fence,
    # or blocked on ingress. Only one instruction per context can be pending.
    tail = {
        'halt': [HALT],
        'capture': [5 | 4 << 5 | 1 << 8 | fault_delay << 13, PUT_R1, HALT],
        'guard': [14 | 500 << 5, PUT_R1, HALT],
        'payload': [1 | 1 << 5 | 0xa617 << 8, PUT_R1, GET_R1, PUT_R1, HALT],
    }[pending]
    context0 = [SAVE_NOW, pad(0, DRIVE_FIRST), pad(1, fault_delay), pad(2, fault_delay + 1)] + tail
    context1 = [edge_save(3), 14 | 16 << 5, RET]
    await s.load(context0 + context1, entry1=len(context0), owner0=7)
    await s.command(WRITE, body=b'\1' + word16(0x21b7))
    await s.request(START)
    fault_edge = await s.first_drive() + fault_delay - DRIVE_FIRST
    await s.reply()
    await s.until(fault_edge - 21)
    wait_kind = {'halt': 0, 'capture': 2, 'guard': 5, 'payload': 3}[pending]
    assert int(s.chip.core.wait_kind[0].value) == wait_kind
    if pending == 'halt':
        assert not int(s.chip.core.active.value) & 1
    # The edge is observed three clock edges later; FENCE+16 then RET takes 18 more.
    await s.step(1, uio_in=0x18)
    await s.until(fault_edge - 3)

    # Compare pin transitions relative to F with the G4 model's halted-context case.
    model = machine([queue_then_halt([(50, {'a': 1}), (51, {'b': 1})]), queue_then_fault(50, [])],
                    [{'a', 'b'}, set()])
    assert model.run(100) == 51 and model.fault[0] == 50
    pad_bits = {'a': 2, 'b': 4}
    expected = 1  # Pad 0 was already high and remains high through F.
    trace = {(t - 50, pin): level for t, src, pin, level in model.bus.raw if src == 'dut'}
    for rel_edge in range(-2, 5):
        await s.step()
        for pin, mask in pad_bits.items():
            if (rel_edge, pin) in trace:
                expected = expected | mask if trace[rel_edge, pin] == 1 else expected & ~mask
        if rel_edge == model.stopped_at - model.fault[0]:
            expected &= ~1
        assert s.pins == (expected, expected), (pending, rel_edge)
        assert s.read('core_fault_safe') == (rel_edge == 0)
        if rel_edge == 0:
            assert s.read('capture_ready') == (1 if pending == 'capture' else 0)
        if rel_edge >= 1:
            s.assert_flushed()
    assert s.read('ingress_ready') == 2, 'fault discarded the preserved FIFO'
    if pending == 'payload':
        await s.command(READ, body=CTX0, returned=word16(0xa617))
    await s.command(READ, EMPTY, body=CTX0)
    await s.command(STOP, returned=bytes((FAULTED, 1, len(context0) + 2, BAD_STACK)))
    assert not s.read('ingress_ready') and not s.read('image_valid')


@cocotb.test()
async def test_load_run_stop_boundary(dut):
    """TEST-INT-002: Directed stop, reset, deselect, fault and reload ordering."""
    boundary = Boundary(dut)
    await malformed_reload(boundary)
    for how in ('stop', 'deselect', 'reset'):
        await release_priority(boundary, how)
    await blocked_payload(boundary)
    for op in (START, WRITE):
        await uncertain_reply(boundary, op)
    for pending in ('halt', 'capture', 'guard', 'payload'):
        await fault_order(boundary, pending)
