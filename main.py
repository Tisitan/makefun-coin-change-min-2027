"""Minimum number of unbounded positive coins for each target."""

import os
from math import gcd


# Append each successive bit in the reverse position.
REVERSE = bytes(1)
for bit in (128, 64, 32, 16, 8, 4, 2, 1):
    REVERSE += bytes(x + bit for x in REVERSE)


def minimum(target, coins):
    if not target:
        return 0
    coins = sorted(coins)
    while coins[-1] > target:
        coins.pop()
        if not coins:
            return -1
    largest = coins[-1]
    if target % largest == 0:
        return target // largest
    if len(coins) == 1:
        return -1
    divisor = gcd(*coins)
    if divisor > 1:
        if target % divisor:
            return -1
        target //= divisor
        coins = [c // divisor for c in coins]
        largest //= divisor
    if len(coins) == 2:
        # Fewest small coins in the required residue class.
        small = coins[0]
        n = target * pow(small, -1, largest) % largest
        rest = target - n * small
        return n + rest // largest if rest >= 0 else -1
    if target >= 25 * largest:
        answer = small_coins(target, coins, largest)
        if answer:
            return answer
    # Pay the large coins first if the small ones are isolated.
    if coins[1] > 8 * coins[0] or (
        coins[1] <= 32 and all(c <= 32 or c * 32 > target for c in coins)
    ):
        return one_sided(target, coins)

    # Deal the coins in descending order alternately into two hands.
    # The sums differ by at most the largest coin, even for odd counts.
    base = (target + largest) // 2
    span = 2 * base - target
    width = span // 8 + 1
    pad = 8 * width - span - 1
    mask = (1 << (span + 1)) - 1

    # A hand with k coins cannot exceed k * largest. Keep the bitset
    # relative to that smaller ceiling until a match becomes possible.
    hand = 0
    for coin in coins:
        hand |= 1 << (largest - coin)
    ceiling = largest
    count = 2
    # Skip counts 2k and 2k+1 only if even 2k+1 largest coins fall short.
    while 2 * ceiling + largest < target:
        padded = hand << largest
        hand = 0
        for coin in coins:
            hand |= padded >> coin
        ceiling += largest
        count += 2
    hand <<= base - ceiling
    while hand:
        # For sums a,b with bits i=base-a and j=base-b, we want
        # i+j=span. Only the bottom span+1 bits can participate.
        low = hand & mask
        if low:
            reflected = int.from_bytes(low.to_bytes(width, "little").translate(REVERSE)) >> pad
            if low & reflected:
                return count
        else:
            reflected = 0
        count += 1
        # The next position in either hand is at least count in the
        # original order, so count copies of that coin must fit.
        cap = target // count
        if cap < coins[0]:
            return -1
        while coins[-1] > cap:
            coins.pop()
        following = 0
        for coin in coins:
            following = (hand >> coin) | following
        if following & reflected:
            return count
        hand = following
        count += 1
    return -1


def small_coins(target, coins, largest):
    # Start with k largest coins. Each replacement reduces their sum by
    # one of the gaps. Test the first two counts, falling back on a miss.
    k = target // largest + 1
    gaps = [largest - c for c in coins[:-1]]
    for _ in range(2):
        remaining = 1 << (k * largest - target)
        for _ in range(k):
            following = 0
            for gap in gaps:
                following |= remaining >> gap
            if not following:
                break
            if following & 1:
                return k
            remaining = following
        k += 1


def one_sided(target, coins):
    remaining = 1 << target
    depth = 0
    while remaining:
        # Pay largest first. The next coin cannot exceed the mean of
        # the first depth + 1 coins, even if those spend the whole target.
        cap = target // (depth + 1)
        while len(coins) > 1 and coins[-1] > cap:
            coins.pop()
        if len(coins) == 1 or coins[-1] <= 32:
            break
        following = 0
        for coin in coins:
            following |= remaining >> coin
        depth += 1
        if following & 1:
            return depth
        remaining = following
    if not remaining:
        return -1

    # An optimal suffix has fewer than m coins smaller than m. Otherwise
    # two of their prefix sums agree modulo m, and the intervening coins
    # can be replaced by fewer m's. Try all smaller-coin counts in turn.
    m = coins.pop()
    mask = ((1 << ((target // m + 1) * m)) - 1) // ((1 << m) - 1)
    best = target + 1
    lower = depth + ((remaining & -remaining).bit_length() - 1 + m - 1) // m
    for k in range(m):
        tails = remaining & mask
        if tails:
            copies = ((tails & -tails).bit_length() - 1) // m
            best = min(best, depth + k + copies)
            if best == lower:
                return best
        following = 0
        for coin in coins:
            following |= remaining >> coin
        if not following:
            break
        remaining = following
    return best if best <= target else -1


def main():
    src = os.getenv("MAKEFUN_INPUT_DIR", "/input")
    dst = os.getenv("MAKEFUN_OUTPUT_DIR", "/output")
    name, = os.listdir(src)
    with open(src + "/" + name, "rb") as f:
        lines = iter(f.read().splitlines())
    next(lines)
    answers = [str(minimum(int(t), map(int, row.split()))) for t, row in zip(lines, lines)]
    with open(dst + "/" + name[:-3] + ".out", "w") as f:
        f.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
