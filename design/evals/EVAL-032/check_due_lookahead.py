from itertools import product


def check(width, cycles, deadlines):
    mask = (1 << width) - 1
    cases = 0
    for cycle, old, incoming, live, request, flush, reset in product(
        cycles, deadlines, deadlines, (False, True), (False, True), (False, True), (False, True)
    ):
        now_due = live and old == cycle
        distance = (incoming - cycle) & mask
        accept = request and (not live or now_due) and 0 < distance < 1 << (width - 1)
        accept = accept and not (flush or reset)
        next_cycle = 0 if reset else (cycle + 1) & mask
        next_live = not (flush or reset) and (accept or (live and not now_due))
        next_deadline = incoming if accept else old
        expected = next_live and next_deadline == next_cycle

        successor = (cycle + 1) & mask
        held_hit = old == successor
        new_hit = incoming == successor
        candidate = next_live and (new_hit if accept else held_hit)
        assert candidate == expected, (width, cycle, old, incoming, live, request, flush, reset)
        cases += 1
    print(f"{width}-bit one-edge recurrence: {cases} cases passed")


if __name__ == "__main__":
    check(4, range(16), range(16))
    points = [0, 1, 2, (1 << 23) - 1, 1 << 23, (1 << 23) + 1, (1 << 24) - 2, (1 << 24) - 1]
    check(24, points, points)
