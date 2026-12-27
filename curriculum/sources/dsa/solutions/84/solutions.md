# 84. Largest Rectangle in Histogram: solutions

[LeetCode 84](https://leetcode.com/problems/largest-rectangle-in-histogram/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** For each left end, extend right with a running minimum.

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def largestRectangleArea(self, heights: List[int]) -> int:
        best = 0
        for i in range(len(heights)):
            low = heights[i]
            for j in range(i, len(heights)):
                low = min(low, heights[j])
                best = max(best, low * (j - i + 1))
        return best
```

## Approach 1: One-pass monotonic stack with a sentinel
**Idea.** Keep indices with increasing heights; a shorter bar pops taller ones and settles their widest rectangles. Taught on Day 9.

**Why it works.** Invariant: the stack holds indices with strictly increasing heights, each bar's previous shorter (or equal) bar being the entry below it. When bar i is shorter than the top, i is the top's next shorter bar, so the top's rectangle spans `(below, i)`. Every bar is popped once (the trailing 0 forces it), and the optimal rectangle is the widest one for its shortest bar, which is computed when that bar is popped [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def largestRectangleArea(self, heights: List[int]) -> int:
        st = []
        best = 0
        for i, h in enumerate(heights + [0]):
            while st and heights[st[-1]] >= h:
                top = st.pop()
                left = st[-1] if st else -1
                best = max(best, heights[top] * (i - left - 1))
            st.append(i)
        return best
```

## Approach 2: Previous-smaller and next-smaller arrays
**Idea.** Compute, for every bar, the index of the previous strictly smaller bar and the next strictly smaller bar with two monotonic-stack passes; the answer is the max of `heights[i] · (right[i] − left[i] − 1)`.

**Why it works.** The widest rectangle of height exactly `heights[i]` extends until a strictly shorter bar on each side; the largest rectangle is one of these [Certain].

**Complexity.** Time O(n), space O(n) [Certain]. Two clean passes; easier to explain than the one-pass version.

```python
class Solution:
    def largestRectangleArea(self, heights: List[int]) -> int:
        n = len(heights)
        left, right = [-1] * n, [n] * n
        st = []
        for i in range(n):
            while st and heights[st[-1]] >= heights[i]:
                st.pop()
            left[i] = st[-1] if st else -1
            st.append(i)
        st = []
        for i in range(n - 1, -1, -1):
            while st and heights[st[-1]] >= heights[i]:
                st.pop()
            right[i] = st[-1] if st else n
            st.append(i)
        return max(heights[i] * (right[i] - left[i] - 1) for i in range(n))
```

## Interview choice
Approach 2 [Likely] for clarity (it states the idea directly), or Approach 1 for one pass. In either case say "for each bar, its widest rectangle is bounded by the nearest shorter bars", which is the whole problem.
