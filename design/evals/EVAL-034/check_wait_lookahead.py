"""Compare current-cycle wait predicates with a registered lookahead model."""

from dataclasses import dataclass, replace
from itertools import product
from random import Random


def reference(width, now, target):
    distance = (target - now) % (1 << width)
    return 0 < distance < (1 << (width - 1)), distance == 0


def held_match(width, successor, target):
    half = 1 << (width - 1)
    borrow = (target & (half - 1)) < (successor & (half - 1))
    opposite_half = bool((target ^ successor) & half)
    hit = target == successor
    return not hit and opposite_half == borrow, hit


def new_match(successor, target):
    # DRIVE and GUARD can only install a target that is future at the current edge.
    hit = target == successor
    return not hit, hit


def check_arithmetic(width, cases):
    count = new_count = 0
    for now, target in cases:
        successor = (now + 1) % (1 << width)
        assert held_match(width, successor, target) == reference(width, successor, target)
        count += 1
        if reference(width, now, target)[0]:
            assert new_match(successor, target) == reference(width, successor, target)
            new_count += 1
    print(f"{width}-bit: {count:,} held-target and {new_count:,} legal new-target checks passed")


@dataclass(frozen=True)
class Wait:
    kind: str = 'NONE'
    target: int = 0
    mask: int = 0
    opened: bool = False


@dataclass(frozen=True)
class Drive:
    target: int
    mask: int


@dataclass(frozen=True)
class Edge:
    chosen: int | None
    action: str
    request: Drive | None
    update_mask: int
    pad_oe: int
    safe: bool


class Scheduler:
    def __init__(self, width, now, waits, slots, pad_oe, lookahead):
        self.width = width
        self.now = now
        self.waits = list(waits)
        self.slots = list(slots)
        self.pad_oe = pad_oe
        self.lookahead = lookahead
        self.predicates = [reference(width, now, w.target) for w in waits]
        self.rr_next = 0
        self.fault_pending = False
        self.running = True

    def step(self, *, reset=False, stop=False, selected=True, launch=False,
             boundary=True, execute=None, ready=(False, False)):
        successor = (self.now + 1) % (1 << self.width)
        safe = reset or stop or not selected or self.fault_pending
        due = [i for i, d in enumerate(self.slots) if d is not None and d.target == self.now]
        free = [i for i, d in enumerate(self.slots) if d is None or i in due]
        credit = bool(free) and not safe
        predicates = self.predicates if self.lookahead else [
            reference(self.width, self.now, w.target) for w in self.waits
        ]
        chosen, action, request = None, 'idle', None
        installed = None
        update_mask = 0
        following = self.waits.copy()

        if safe or launch:
            following = [Wait(), Wait()]
            self.rr_next = 0
            self.running = launch and not safe
            self.fault_pending = False
        elif self.running:
            for i, (wait, (_, hit)) in enumerate(zip(self.waits, predicates)):
                if wait.kind == 'GUARD' and hit:
                    following[i] = replace(wait, opened=True)

            if execute is not None:
                i, incoming = execute
                future, _ = reference(self.width, self.now, incoming.target)
                assert self.waits[i].kind == 'NONE'
                assert incoming.kind == 'GUARD' or (incoming.kind == 'DRIVE' and not credit)
                if future:
                    chosen, action = i, 'install'
                    following[i] = incoming
                    installed = i
            elif boundary:
                runnable = [i for i, (w, (future, hit)) in enumerate(zip(self.waits, predicates))
                            if w.kind == 'NONE' or (w.kind == 'DRIVE' and (credit or not future))
                            or (w.kind == 'GUARD' and (w.opened or hit))
                            or (w.kind in ('CAPTURE', 'GET', 'PUT') and ready[i])]
                if runnable:
                    chosen = self.rr_next if self.rr_next in runnable else runnable[0]
                    self.rr_next = 1 - chosen
                    w = self.waits[chosen]
                    if w.kind == 'DRIVE':
                        future, _ = predicates[chosen]
                        if future:
                            request = Drive(w.target, w.mask)
                        conflict = request is not None and any(
                            d is not None and d.target == w.target and d.mask & w.mask for d in self.slots
                        )
                        if not future or conflict:
                            action = 'fault'
                            self.fault_pending = True
                        else:
                            assert credit
                            action = 'admit'
                    else:
                        action = 'fetch' if w.kind == 'NONE' else 'retire'
                    if action in ('retire', 'admit'):
                        following[chosen] = replace(w, kind='NONE', opened=False)

        if safe:
            self.slots = [None] * len(self.slots)
            self.pad_oe = 0
        else:
            for i in due:
                update_mask |= self.slots[i].mask
                self.slots[i] = None
            self.pad_oe |= update_mask
            if action == 'admit':
                self.slots[free[0]] = request

        if self.lookahead:
            self.predicates = [
                (False, False) if reset else
                new_match(successor, following[i].target) if i == installed else
                held_match(self.width, successor, w.target)
                for i, w in enumerate(self.waits)
            ]
        self.waits = following
        self.now = 0 if reset else successor
        return Edge(chosen, action, request, update_mask, self.pad_oe, safe)


def check_trace(name, now, waits, slots, steps, pad_oe=0):
    ref, trial = [Scheduler(24, now, waits, slots, pad_oe, flag) for flag in (False, True)]
    for inputs, expected in steps:
        edge = ref.step(**inputs)
        assert edge == trial.step(**inputs) == expected, (name, edge, expected)
        for field in ('now', 'waits', 'slots', 'rr_next', 'fault_pending', 'running'):
            assert getattr(ref, field) == getattr(trial, field), (name, field)
        for i, w in enumerate(ref.waits):
            if w.kind in ('GUARD', 'DRIVE'):
                assert trial.predicates[i] == reference(24, ref.now, w.target), (name, i)
    print(f"{name}: {len(steps)} edges matched")


def check_scheduler():
    idle = Wait('GET')
    clear = Edge(None, 'idle', None, 0, 0, True)
    wrap = (1 << 24) - 1
    replacement = Drive(0, 8)
    check_trace('full queue retry on retirement across wrap', wrap - 1, [Wait(), idle],
                [Drive(wrap, 1), Drive(wrap, 2), Drive(1, 4), Drive(2, 16)], [
                    ({'execute': (0, Wait('DRIVE', 0, 8))}, Edge(0, 'install', None, 0, 0, False)),
                    ({}, Edge(0, 'admit', replacement, 3, 3, False)),
                    ({'boundary': False}, Edge(None, 'idle', None, 8, 11, False)),
                ])
    check_trace('new guard can retire on its first eligible edge', wrap, [Wait(), idle], [None] * 4, [
        ({'execute': (0, Wait('GUARD', 0))}, Edge(0, 'install', None, 0, 0, False)),
        ({}, Edge(0, 'retire', None, 0, 0, False)),
    ])
    check_trace('guard hit sticks while issue is busy', wrap,
                [Wait('GUARD', 0), Wait('PUT')], [None] * 4, [
                    ({}, Edge(None, 'idle', None, 0, 0, False)),
                    ({'boundary': False}, Edge(None, 'idle', None, 0, 0, False)),
                    ({}, Edge(0, 'retire', None, 0, 0, False)),
                    ({'ready': (False, True)}, Edge(1, 'retire', None, 0, 0, False)),
                ])
    check_trace('same-edge FIFO ready can win over a guard hit', wrap - 1,
                [Wait(), Wait('PUT')], [None] * 4, [
                    ({}, Edge(0, 'fetch', None, 0, 0, False)),
                    ({'execute': (0, Wait('GUARD', 0))}, Edge(0, 'install', None, 0, 0, False)),
                    ({'ready': (False, True)}, Edge(1, 'retire', None, 0, 0, False)),
                    ({}, Edge(0, 'retire', None, 0, 0, False)),
                ])
    check_trace('new DRIVE expires even with same-edge credit', wrap, [Wait(), idle],
                [Drive(0, 1), Drive(1, 2), Drive(2, 4), Drive(3, 8)], [
                    ({'execute': (0, Wait('DRIVE', 0, 16))}, Edge(0, 'install', None, 0, 0, False)),
                    ({}, Edge(0, 'fault', None, 1, 1, False)),
                    ({}, clear),
                ])
    for name, controls in [('STOP', {'stop': True}), ('deselect', {'selected': False}),
                           ('reset', {'reset': True})]:
        check_trace(f'{name} suppresses due update and waiter', wrap,
                    [Wait('GUARD', wrap), Wait('DRIVE', 0, 2)], [Drive(wrap, 1), None, None, None], [
                        (controls, clear),
                        ({'launch': True}, Edge(None, 'idle', None, 0, 0, False)),
                    ], pad_oe=4)


if __name__ == '__main__':
    for width in (4, 8):
        check_arithmetic(width, product(range(1 << width), repeat=2))
    modulus = 1 << 24
    half = modulus // 2
    rng = Random(98)
    epochs = [0, 1, half - 1, half, half + 1, modulus - 2, modulus - 1]
    epochs += [rng.randrange(modulus) for _ in range(2048)]
    deltas = [0, 1, 2, half - 1, half, half + 1, modulus - 2, modulus - 1]
    check_arithmetic(24, ((now, (now + d) % modulus) for now, d in product(epochs, deltas)))
    check_scheduler()
