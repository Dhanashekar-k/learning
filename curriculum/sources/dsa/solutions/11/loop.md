# 11. Container With Most Water: model 7-step loop

[LeetCode 11](https://leetcode.com/problems/container-with-most-water/) · Day 4, core · Tools allowed: Days 1 to 4 (converging two pointers).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n between 2 and 10^5; heights between 0 and 10^4 [Likely].
- n^2/2 = 5·10^9 pairs is impossible; the budget is O(n) or O(n log n) [Certain].

**Common wrong turn here:** confusing this with Trapping Rain Water; here only two walls hold water and everything between them is ignored.

## 2. Contract
- **Input:** a list `height` of wall heights at positions 0..n − 1.
- **Output:** the largest `(j − i) · min(height[i], height[j])` over pairs `i < j` [Certain].
- **Edge cases the output must handle:**
  - n = 2;
  - zero heights (area 0);
  - the best pair uses two walls far apart but short, rather than tall walls close together;
  - equal heights at both ends.

**Common wrong turn here:** using the taller wall in the formula; water spills over the shorter one.

## 3. Brute force
Try every pair. Time O(n^2), space O(1) [Certain].

**Common wrong turn here:** only pairing each wall with its tallest partner, which ignores width.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** sorting walls by height and losing track of widths; there is an O(n log n) method that way, but it needs extra bookkeeping (see the solutions).

## 5. Redundancy
> The brute force tries every right wall for each left wall, though once the shorter of the two end walls is known, every narrower container that keeps it is no better.

**Common wrong turn here:** "it computes areas we know are small" without the argument that shows which ones.

## 6. Tool and invariant
> Converging pointers at the two ends, always moving the shorter wall inward: the best container not yet measured has both walls inside `[lo, hi]`, because the discarded shorter wall can only form narrower containers with height at most its own.

**Common wrong turn here:** moving the taller wall, which can discard the wall that belongs to the answer.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `lo, hi = 0, n − 1`, `best = 0`.
2. While `lo < hi`: update `best` with `(hi − lo) · min(height[lo], height[hi])`; move the shorter wall inward (either one on a tie).
3. Return `best`.

| Input | Expected | What it catches |
|---|---|---|
| `height = [1, 8, 6, 2, 5, 4, 8, 3, 7]` | `49` | the ordinary case |
| `height = [1, 1]` | `1` | n = 2 |
| `height = [4, 3, 2, 1, 4]` | `16` | short walls far apart beat tall walls near |
| `height = [1, 2, 1]` | `2` | the middle wall is not part of the answer |
| `height = [0, 0]` | `0` | zero heights |
| `height = [2, 3, 4, 5, 18, 17, 6]` | `17` | two tall walls side by side |

**Common wrong turn here:** worrying that a tie needs special handling; on a tie, moving either wall is safe, because any better container must be inside both walls anyway.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the first example and shade the best container by hand: width times the shorter wall.
- **At step 5:** the real algorithmic difficulty. The lesson's derive question: with `height[lo] < height[hi]`, what is true of every container that keeps `lo` and a nearer right wall? It is narrower and no taller, so `lo` is finished.
- **At step 7:** an implementation problem. Measure before moving, and move only the shorter wall.
