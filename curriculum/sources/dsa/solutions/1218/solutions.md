# 1218. Longest Arithmetic Subsequence of Given Difference: solutions

[LeetCode 1218](https://leetcode.com/problems/longest-arithmetic-subsequence-of-given-difference/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** LIS-style DP over earlier indices with the exact predecessor value.

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def longestSubsequence(self, arr: List[int], difference: int) -> int:
        best = [1] * len(arr)
        for i in range(len(arr)):
            for j in range(i):
                if arr[j] == arr[i] - difference and best[j] + 1 > best[i]:
                    best[i] = best[j] + 1
        return max(best)
```

## Approach 1: Dictionary keyed by value
**Idea.** Best length ending at each value seen so far. Hash maps are taught on Day 3.

**Why it works.** The element before x in a valid subsequence must have value x − difference and appear earlier; the dictionary holds the best length over all earlier occurrences of that value, because each later occurrence overwrites with a value at least as large [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def longestSubsequence(self, arr: List[int], difference: int) -> int:
        best = {}
        for x in arr:
            best[x] = best.get(x - difference, 0) + 1
        return max(best.values())
```

## Approach 2: Array indexed by offset value
**Idea.** Values lie in a known range, so an array replaces the dictionary.

**Why it works.** Same recurrence as Approach 1; x − difference outside the value range has length 0 [Certain].

**Complexity.** Time O(n + R) with R = 2·10^4 + 1 possible values, space O(R) [Certain].

```python
class Solution:
    def longestSubsequence(self, arr: List[int], difference: int) -> int:
        OFF = 10 ** 4
        best = [0] * (2 * OFF + 1)
        ans = 1
        for x in arr:
            p = x - difference
            prev = best[p + OFF] if -OFF <= p <= OFF else 0
            best[x + OFF] = prev + 1
            if prev + 1 > ans:
                ans = prev + 1
        return ans
```

## Interview choice
Approach 1 [Likely]: three lines, and the invariant is easy to state.
