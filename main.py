import os

bit_count = int.bit_count


def solve_one(universe, masks):
    full = (1 << universe) - 1
    masks = list({m for m in masks if m})
    union = 0
    for m in masks:
        union |= m
    if union != full:
        return -1
    if full in masks:
        return 1

    # Largest subsets first; drop any subset contained in another,
    # since it can never belong to a strictly smaller cover.
    masks.sort(key=bit_count, reverse=True)
    kept = []
    for m in masks:
        for k in kept:
            if m | k == k:
                break
        else:
            kept.append(m)
    masks = kept
    sizes = tuple(bit_count(m) for m in masks)

    # Greedy cover gives an upper bound.
    rest = full
    upper = 0
    while rest:
        best = 0
        best_gain = -1
        for m in masks:
            gain = bit_count(m & rest)
            if gain > best_gain:
                best_gain = gain
                best = m
        rest &= ~best
        upper += 1

    # Lower bound: even the largest subsets together must reach the
    # whole universe.
    lower = 0
    total = 0
    while total < universe:
        total += sizes[lower]
        lower += 1
    if lower >= upper:
        return upper

    # cover[e]: subsets covering e. conflict[e]: elements sharing a
    # subset with e, used for the packing bound below.
    cover = [[] for _ in range(universe)]
    conflict = [0] * universe
    for m in masks:
        scan = m
        while scan:
            bit = scan & -scan
            e = bit.bit_length() - 1
            cover[e].append(m)
            conflict[e] |= m
            scan ^= bit
    cover = [tuple(c) for c in cover]
    # Branch on the uncovered element covered by the fewest subsets:
    # with this order it is the first uncovered element in the list.
    branch_order = sorted(
        range(universe), key=lambda e: (len(cover[e]), -bit_count(conflict[e]))
    )
    pack_order = [
        (1 << e, conflict[e])
        for e in sorted(range(universe), key=lambda e: bit_count(conflict[e]))
    ]
    # top[k]: most elements k subsets can cover, by size alone.
    top = [0]
    for s in sizes:
        top.append(top[-1] + s)
    while len(top) <= upper:
        top.append(top[-1])

    seen = {}

    def search(rest, k, rest_size):
        # Can k subsets cover rest?
        if rest_size > top[k]:
            return False
        if seen.get(rest, -1) >= k:
            return False
        seen[rest] = k
        if k == 1:
            for m in masks:
                if m & rest == rest:
                    return True
            return False
        # No subset gains more than max_gain new elements. Subsets are
        # sorted by size, so the scan stops once sizes cannot beat it.
        if rest_size > 3 * k:
            max_gain = 0
            for m, s in zip(masks, sizes):
                if s <= max_gain:
                    break
                gain = bit_count(m & rest)
                if gain > max_gain:
                    max_gain = gain
            if rest_size > k * max_gain:
                return False
        # Packing bound: greedily pack uncovered elements no two of
        # which share a subset; each packed element needs its own
        # subset, so packing more than k proves this branch dead.
        if k <= 4:
            blocked = 0
            packed = 0
            for bit, conf in pack_order:
                if rest & bit and not blocked & bit:
                    packed += 1
                    if packed > k:
                        return False
                    blocked |= conf
        chosen = -1
        for e in branch_order:
            if rest >> e & 1:
                chosen = e
                break
        # Candidate gains from subsets covering the chosen element,
        # best first, with duplicate and dominated gains removed.
        gains = []
        for m in cover[chosen]:
            gain = m & rest
            if gain not in gains:
                gains.append(gain)
        gains.sort(key=bit_count, reverse=True)
        branch = []
        for gain in gains:
            for other in branch:
                if gain | other == other:
                    break
            else:
                branch.append(gain)
        for gain in branch:
            new_rest = rest & ~gain
            if not new_rest or search(new_rest, k - 1, rest_size - bit_count(gain)):
                return True
        return False

    for k in range(lower, upper):
        seen.clear()
        if search(full, k, universe):
            return k
    return upper


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        numbers = list(map(int, f.read().split()))
    pos = 1
    answers = []
    for _ in range(numbers[0]):
        universe, count = numbers[pos], numbers[pos + 1]
        pos += 2
        masks = []
        for _ in range(count):
            size = numbers[pos]
            pos += 1
            mask = 0
            for e in numbers[pos:pos + size]:
                mask |= 1 << e
            pos += size
            masks.append(mask)
        answers.append(str(solve_one(universe, masks)))
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name.rsplit(".", 1)[0] + ".out"), "w") as f:
        f.write("\n".join(answers) + "\n")


main()
