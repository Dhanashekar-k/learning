# 42. Trapping Rain Water: solutions

[LeetCode 42](https://leetcode.com/problems/trapping-rain-water/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** For every bar, scan for the tallest bar on each side.

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def trap(self, height: List[int]) -> int:
        n = len(height)
        total = 0
        for i in range(n):
            left = max(height[: i + 1])
            right = max(height[i:])
            total += min(left, right) - height[i]
        return total
```

## Approach 1: Prefix and suffix maxima
**Idea.** Precompute the tallest bar up to each position from the left and from the right; each bar holds the smaller of the two minus its height. Prefix accumulation is taught on Day 6.

**Why it works.** Water above bar i rises to the lower of the highest walls on each side, which are `L[i]` and `R[i]` by construction; both include bar i, so each term is at least 0 [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def trap(self, height: List[int]) -> int:
        n = len(height)
        L, R = [0] * n, [0] * n
        best = 0
        for i in range(n):
            best = max(best, height[i])
            L[i] = best
        best = 0
        for i in range(n - 1, -1, -1):
            best = max(best, height[i])
            R[i] = best
        return sum(min(L[i], R[i]) - height[i] for i in range(n))
```

## Approach 2: Two pointers with running maxima
**Idea.** Move inward from both ends, always advancing the side with the lower running maximum; that side's water is fully determined. Two pointers are taught on Day 4.

**Why it works.** Invariant: `lmax` is the maximum of `height[0..lo]` and `rmax` the maximum of `height[hi..n − 1]`. If `lmax ≤ rmax`, the true right maximum for position `lo` is at least `rmax ≥ lmax`, so the water at `lo` is exactly `lmax − height[lo]` whatever lies between; symmetrically for `hi` [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def trap(self, height: List[int]) -> int:
        lo, hi = 0, len(height) - 1
        lmax = rmax = total = 0
        while lo <= hi:
            if lmax <= rmax:
                lmax = max(lmax, height[lo])
                total += lmax - height[lo]
                lo += 1
            else:
                rmax = max(rmax, height[hi])
                total += rmax - height[hi]
                hi -= 1
        return total
```

## Approach 3: Monotonic stack, water by horizontal layers
**Idea.** Keep a stack of indices with non-increasing heights. When a taller bar arrives, pop the bottom of a basin and add the water trapped above it between the new bar and the bar now on top of the stack. Monotonic stacks are taught on Day 9.

**Why it works.** Each pop identifies a basin floor bounded on the left by the new stack top and on the right by the current bar; it adds one horizontal layer of width `i − left − 1` and height `min(height[left], height[i]) − height[floor]`. Every unit of water belongs to exactly one such layer [Certain].

**Complexity.** Time O(n): each index is pushed and popped once. Space O(n) [Certain]. It computes water by rows instead of columns, the form that generalises to some histogram problems.

```python
class Solution:
    def trap(self, height: List[int]) -> int:
        st = []
        total = 0
        for i, h in enumerate(height):
            while st and height[st[-1]] < h:
                floor = st.pop()
                if not st:
                    break
                left = st[-1]
                width = i - left - 1
                total += width * (min(height[left], h) - height[floor])
            st.append(i)
        return total
```

## Interview choice
Start from Approach 1 (it follows directly from the column formula), then improve to Approach 2 when asked for O(1) space [Likely]. The proof that the lower side is safe to settle is the point of the question. Mention Approach 3 to show the row-by-row view.
