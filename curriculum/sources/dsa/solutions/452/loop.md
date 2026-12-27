# 452. Minimum Number of Arrows to Burst Balloons: model 7-step loop

[LeetCode 452](https://leetcode.com/problems/minimum-number-of-arrows-to-burst-balloons/) · Day 13, core · Tools allowed: Days 1 to 13 (sorting, interval sweeps).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 10^5 balloons; endpoints are 32-bit integers (from −2^31 to 2^31 − 1) [Likely].
- Exhaustive search over arrow positions is exponential; sorting is O(n log n) [Certain].
- In languages with fixed-width integers, comparing by subtraction overflows at these extremes; Python is unaffected [Certain].

**Common wrong turn here:** sorting with a comparator `a[1] − b[1]` in Java or C++, which overflows.

## 2. Contract
- **Input:** `points`, each `[xstart, xend]`.
- **Output:** the minimum number of vertical arrows so every balloon is hit; an arrow at x bursts a balloon when `xstart ≤ x ≤ xend` (touching counts) [Certain].
- **Edge cases the output must handle:**
  - balloons that only touch at an endpoint (one arrow suffices);
  - nested balloons;
  - disjoint balloons;
  - extreme coordinates.

**Common wrong turn here:** treating touching balloons as separate.

## 3. Brute force
Some optimal set of arrows uses only balloon end points as positions (shift any arrow right to the nearest end it still covers). Try sets of end points of size 1, 2, ... until one covers every balloon. Exponential time, O(n) space [Certain].

**Common wrong turn here:** placing arrows at starts instead of ends.

## 4. Target complexity
O(n log n) [Certain].

**Common wrong turn here:** merging overlapping balloons like Merge Intervals, which can merge a chain that no single arrow pierces.

## 5. Redundancy
> The brute force tries many sets of positions, though the balloon that ends first must be hit by some arrow, and shooting at its end hits every balloon that starts before that point.

**Common wrong turn here:** "subsets are many" without saying where the first arrow must go.

## 6. Tool and invariant
> Sort by end; shoot an arrow at the end of the first balloon not yet burst, and skip every balloon that starts at or before that arrow; each arrow is forced (some arrow must hit the earliest-ending remaining balloon) and placed as far right as possible.

**Common wrong turn here:** comparing with `<` instead of `<=` when skipping, which misses touching balloons.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Sort by end; `arrows = 0`, `pos = −infinity`.
2. For each `[s, e]`: if `s > pos`, shoot a new arrow at `e` (`arrows += 1`, `pos = e`).
3. Return `arrows`.

| Input | Expected | What it catches |
|---|---|---|
| `points = [[10, 16], [2, 8], [1, 6], [7, 12]]` | `2` | the ordinary case |
| `points = [[1, 2], [3, 4], [5, 6], [7, 8]]` | `4` | disjoint |
| `points = [[1, 2], [2, 3], [3, 4], [4, 5]]` | `2` | touching counts as a hit |
| `points = [[1, 2]]` | `1` | one balloon |
| `points = [[-2147483648, 2147483647]]` | `1` | extremes |
| `points = [[1, 10], [2, 3], [4, 5]]` | `2` | a chain that merging would wrongly count as one |

**Common wrong turn here:** sorting by start and shooting at starts, which fails on nested balloons.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the first example and decide by hand where two arrows go.
- **At step 5:** the real algorithmic difficulty. The earliest-ending balloon forces an arrow at or before its end; putting it exactly at the end is never worse.
- **At step 7:** an implementation problem. Sort by end and use `s > pos` to decide a new arrow.
