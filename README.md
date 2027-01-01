[![Coin Change Sprint](https://make.fun/badge/u-kin-coin-change-sprint-fastest-exact-solver-wins-96a8fb42.svg)](https://make.fun/bounty/u-kin-coin-change-sprint-fastest-exact-solver-wins-96a8fb42)
[![Rank](https://make.fun/badge/u-kin-coin-change-sprint-fastest-exact-solver-wins-96a8fb42/Tisitan/makefun-coin-change-min-2027/rank.svg)](https://make.fun/bounty/u-kin-coin-change-sprint-fastest-exact-solver-wins-96a8fb42)
[![Reward](https://make.fun/badge/u-kin-coin-change-sprint-fastest-exact-solver-wins-96a8fb42/Tisitan/makefun-coin-change-min-2027/reward.svg)](https://make.fun/bounty/u-kin-coin-change-sprint-fastest-exact-solver-wins-96a8fb42)

# Coin Change Sprint

Find the **fewest coins** that sum to each target. Every denomination can be
used any number of times. A zero target takes zero coins. An impossible target
returns `-1`.

## Run

The solver uses Python 3.13 and the standard library. It reads the only
`/input/<id>.in` file and writes `/output/<id>.out`. The first input line
gives the instance count. Each instance has a target line followed by a line
of space-separated denominations. The output has one decimal answer per line.

To run locally, put one input file in an existing `input` directory and create
an empty `output` directory. From the repository root, run

```sh
MAKEFUN_INPUT_DIR="$PWD/input" MAKEFUN_OUTPUT_DIR="$PWD/output" python3.13 -P -s main.py
```

## Why the search is exact

Imagine sorting a payment from largest to smallest and dealing its coins
alternately into two hands. For example, a payment of 29 with coins
`10, 10, 6, 3` becomes hands worth 16 and 13.

For target `T` and largest usable coin `M`, the difference between hand sums
is an alternating sum of decreasing values. It lies between zero and `M`,
so neither hand can exceed `B = floor((T + M) / 2)`. Positive coins keep every
prefix within that same bound.

The solver builds one bitset for both hands. Bit `B - s` records a reachable
sum `s`. A right shift adds a coin, and OR combines the choices. The next
coin after `k` coins in either hand has position at least `2k + 1` in the
sorted payment. It can be no larger than `floor(T / (2k + 1))`. This removes
large shifts as the search advances.

Two bit positions complete a payment exactly when they sum to `2B - T`.
Reversing the low `2B - T + 1` bits turns that test into an intersection.
The solver pairs the current layer with itself for `2k` coins and with the
next layer for `2k + 1`. It skips a pair of counts only when even
`(2k + 1) M < T`. Every valid payment has a split the search retains, and
every intersection describes a valid payment. The first hit is optimal.

## Special cases

- The solver discards oversized coins and divides out the common divisor
  after checking divisibility. With two denominations, a modular inverse
  gives the smallest feasible number of smaller coins.
- When many coins are needed, the solver tries replacing some of the largest
  coins to remove the excess above the target. If the first two possible
  counts both miss, the full search still runs.
- For isolated small denominations, a search from the target pays larger
  coins first. Once the largest remaining denomination is `m`, an optimal
  suffix uses fewer than `m` smaller coins. Otherwise two prefix sums of
  those smaller coins agree modulo `m`, giving a group replaceable by fewer
  copies of `m`. A bit mask tests all multiples of `m` at once.

## Validation

The solver matched all 3,649 public answers byte for byte. Local checks also
covered all 4,095 nonempty subsets of denominations 1 through 12 for targets
0 through 81, plus randomized and adversarial cases. Independent checks used
an amount-by-amount dynamic program and forward breadth-first searches.
