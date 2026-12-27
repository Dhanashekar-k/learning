# 84. Largest Rectangle in Histogram: model 7-step loop

[LeetCode 84](https://leetcode.com/problems/largest-rectangle-in-histogram/) · Day 14, coverage set · Tools allowed: Days 1 to 14 (monotonic stack from Day 9).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n up to 10^5; heights between 0 and 10^4 [Likely].
- All (left, right) pairs with a running minimum is O(n^2) = 5·10^9: too slow; O(n) or O(n log n) is needed [Certain].

**Common wrong turn here:** two pointers as in Container With Most Water; here every bar between the ends limits the height.

## 2. Contract
- **Input:** `heights`, bars of width 1.
- **Output:** the area of the largest rectangle that fits under the histogram [Certain].
- **Edge cases the output must handle:**
  - one bar;
  - all bars equal (the full width);
  - increasing or decreasing heights;
  - zero-height bars that split the histogram.

**Common wrong turn here:** taking only rectangles as tall as some bar but ignoring how far they extend past equal bars.

## 3. Brute force
For each left end, extend right keeping the minimum height, and record `min · width`. Time O(n^2), space O(1) [Certain].

**Common wrong turn here:** recomputing the minimum of each range from scratch (O(n^3)).

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** sorting bars by height; positions matter.

## 5. Redundancy
> The brute force rescans ranges for every left end, though the best rectangle that uses bar i at full height spans exactly from just after the previous shorter bar to just before the next shorter bar.

**Common wrong turn here:** "too many ranges" without the per-bar characterisation.

## 6. Tool and invariant
> A stack of indices with increasing heights: when a shorter bar arrives at i, each popped bar's next shorter bar is i and its previous shorter bar is the new stack top, so its widest rectangle has width `i − top − 1`.

**Common wrong turn here:** computing the width as `i − popped` instead of from the new top, which ignores the taller bars already popped to its left.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Append a sentinel height 0 at the end; `st = [-1]` conceptually (empty stack means left boundary −1).
2. For each i: while the stack's top bar is taller than `heights[i]`, pop it as `h`, set `left = st[-1] if st else −1`, area `h · (i − left − 1)`.
3. Push i; return the best area.

| Input | Expected | What it catches |
|---|---|---|
| `heights = [2, 1, 5, 6, 2, 3]` | `10` | the ordinary case |
| `heights = [2, 4]` | `4` | two bars |
| `heights = [1]` | `1` | one bar |
| `heights = [2, 2, 2]` | `6` | equal bars span the full width |
| `heights = [5, 4, 3, 2, 1]` | `9` | decreasing |
| `heights = [2, 0, 2]` | `2` | a zero bar splits |

**Common wrong turn here:** forgetting the sentinel, which leaves bars on the stack at the end unprocessed.

## If you got stuck
- **At step 3:** a comprehension gap. For each bar, ask how far a rectangle of exactly its height can stretch.
- **At step 5:** the real algorithmic difficulty. "Previous smaller and next smaller" for every element is the monotonic stack of Day 9.
- **At step 7:** an implementation problem. Width from the new stack top, and a sentinel to flush the stack.
