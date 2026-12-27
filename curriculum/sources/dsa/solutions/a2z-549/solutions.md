# N meetings in one room: solutions

[N meetings in one room (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/maximum-meetings-in-one-room/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Every subset.

**Complexity.** Time O(2^n · n log n), space O(n) [Certain].

```python
class Solution:
    def maxMeetings(self, start: List[int], end: List[int]) -> int:
        n, best = len(start), 0
        for mask in range(1 << n):
            chosen = sorted((start[i], end[i]) for i in range(n) if mask >> i & 1)
            if all(chosen[j][0] > chosen[j - 1][1] for j in range(1, len(chosen))):
                best = max(best, len(chosen))
        return best
```

## Approach 1: Earliest end first
**Idea.** Sort by end and take greedily. Taught on Day 13.

**Why it works.** Exchange argument: in any optimal schedule, the first meeting can be replaced by the meeting that ends earliest overall without conflicts, since it ends no later; repeating the argument on the remaining meetings shows the greedy choice is optimal [Certain].

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
class Solution:
    def maxMeetings(self, start: List[int], end: List[int]) -> int:
        count, last = 0, float("-inf")
        for e, s in sorted(zip(end, start)):
            if s > last:
                count += 1
                last = e
        return count
```

## Interview choice
Approach 1 [Likely].
