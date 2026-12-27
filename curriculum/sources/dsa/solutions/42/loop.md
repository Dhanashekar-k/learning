# 42. Trapping Rain Water: model 7-step loop

[LeetCode 42](https://leetcode.com/problems/trapping-rain-water/) · Day 7, coverage set · Tools allowed: Days 1 to 7 (prefix and suffix maxima from Day 6, two pointers from Day 4). The monotonic stack in the solutions comes on Day 9.

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n between 1 and 2·10^4; heights between 0 and 10^5 [Likely].
- Scanning left and right from every bar is O(n^2) = 4·10^8: too slow in Python; O(n) fits [Certain].

**Common wrong turn here:** confusing it with Container With Most Water, where only two walls matter; here every bar holds its own column of water.

## 2. Contract
- **Input:** a list `height` of bar heights, each bar one unit wide.
- **Output:** the total units of water held after rain [Certain].
- **Edge cases the output must handle:**
  - fewer than three bars: 0;
  - strictly increasing or decreasing heights: 0;
  - a single deep valley;
  - plateaus of equal heights.

**Common wrong turn here:** counting water above the outermost bars, which spills off the ends.

## 3. Brute force
For each bar, find the tallest bar to its left and to its right (including itself); it holds `min(leftMax, rightMax) − height[i]`. Time O(n^2), space O(1) [Certain].

**Common wrong turn here:** using the nearest taller bar on each side instead of the tallest, which undercounts deep valleys.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** thinking O(n log n) sorting is needed to find "the tallest bars"; running maxima give them directly.

## 5. Redundancy
> The brute force rescans for the left and right maximum at every bar, though both are running maxima that one pass in each direction computes for every bar.

**Common wrong turn here:** "it adds water bar by bar"; adding per bar is fine, the rescans are the waste.

## 6. Tool and invariant
> Prefix maxima `L[i] = max(height[0..i])` and suffix maxima `R[i] = max(height[i..n − 1])`, so bar i holds exactly `min(L[i], R[i]) − height[i]` units.

**Common wrong turn here:** computing `L` and `R` exclusive of bar i and then getting negative water on peaks; including the bar itself keeps every term non-negative.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Build `L` left to right and `R` right to left.
2. Sum `min(L[i], R[i]) − height[i]` over all i.
3. Return the sum.

| Input | Expected | What it catches |
|---|---|---|
| `height = [0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1]` | `6` | the ordinary case |
| `height = [4, 2, 0, 3, 2, 5]` | `9` | one wide valley with steps |
| `height = [1]` | `0` | a single bar |
| `height = [3, 2, 1]` | `0` | decreasing: water spills |
| `height = [2, 0, 2]` | `2` | the smallest valley |
| `height = [5, 4, 1, 2]` | `1` | the right side bounds the water |

**Common wrong turn here:** testing only valleys bounded by equal walls, where using the wrong side's maximum goes unnoticed.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the first example and write the water above each bar; each column is bounded by the shorter of the tallest walls on its two sides.
- **At step 5:** the real algorithmic difficulty. Name what the brute force recomputes: the same maxima. Running maxima are the prefix idea of Day 6 with `max` instead of `+`.
- **At step 7:** an implementation problem. Include bar i in both maxima, and sum `min − height`.
