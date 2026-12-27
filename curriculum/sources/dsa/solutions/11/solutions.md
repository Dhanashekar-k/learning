# 11. Container With Most Water: solutions

[LeetCode 11](https://leetcode.com/problems/container-with-most-water/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Measure every pair of walls.

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def maxArea(self, height: List[int]) -> int:
        n = len(height)
        best = 0
        for i in range(n):
            for j in range(i + 1, n):
                best = max(best, (j - i) * min(height[i], height[j]))
        return best
```

## Approach 1: Converging pointers, move the shorter wall
**Idea.** Start with the widest container and repeatedly discard the shorter end wall. Taught on Day 4.

**Why it works.** Invariant: the best container is either already measured or has both walls in `[lo, hi]`. If `height[lo] ≤ height[hi]`, every container `(lo, k)` with `k < hi` is narrower and its height is at most `height[lo]`, so its area is at most the one just measured; `lo` can be discarded. Symmetrically for `hi` [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def maxArea(self, height: List[int]) -> int:
        lo, hi = 0, len(height) - 1
        best = 0
        while lo < hi:
            h = min(height[lo], height[hi])
            best = max(best, (hi - lo) * h)
            if height[lo] <= height[hi]:
                lo += 1
            else:
                hi -= 1
        return best
```

## Approach 2: Walls from tallest to shortest, tracking extreme positions
**Idea.** Process walls in decreasing height. When wall `i` is processed, every wall already seen is at least as tall, so `i` is the shorter wall of any pair with them; the widest such pair uses the leftmost or rightmost position seen so far. Sorting is taught on Day 13.

**Why it works.** For the optimal pair, let `i` be the shorter wall (ties broken by processing order). When `i` is processed, its partner has been seen, and the farthest seen position gives width at least the partner's, with height `height[i]`; so the maximum over all `i` is at least the optimum, and every value computed is a real container [Certain].

**Complexity.** Time O(n log n), space O(n) [Certain]. Slower than Approach 1, but it is a reusable trick: "process by value, keep the extreme indices seen".

```python
class Solution:
    def maxArea(self, height: List[int]) -> int:
        order = sorted(range(len(height)), key=lambda i: -height[i])
        lo = hi = order[0]
        best = 0
        for i in order[1:]:
            best = max(best, height[i] * max(i - lo, hi - i))
            lo, hi = min(lo, i), max(hi, i)
        return best
```

## Interview choice
Approach 1 [Likely]. The interviewer will ask "why is it safe to move the shorter wall?"; the answer is the discard argument in the Why-it-works paragraph, and it is the reason this problem is asked.
