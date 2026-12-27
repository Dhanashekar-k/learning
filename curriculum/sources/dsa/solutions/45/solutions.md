# 45. Jump Game II: solutions

[LeetCode 45](https://leetcode.com/problems/jump-game-ii/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** BFS over indices with every jump as an edge.

**Complexity.** Time O(n · max jump), space O(n) [Certain].

```python
from collections import deque

class Solution:
    def jump(self, nums: List[int]) -> int:
        n = len(nums)
        dist = [-1] * n
        dist[0] = 0
        q = deque([0])
        while q:
            i = q.popleft()
            for j in range(i + 1, min(n, i + nums[i] + 1)):
                if dist[j] < 0:
                    dist[j] = dist[i] + 1
                    q.append(j)
        return dist[-1]
```

## Approach 1: Greedy BFS by windows
**Idea.** Track the end of the current jump's window and the farthest reach from it. Greedy is taught on Day 32.

**Why it works.** Invariant: indices 0..end are reachable in at most `jumps` jumps and end is the largest such index. The indices reachable with one more jump are exactly those up to far, the maximum i + nums[i] over i ≤ end. Each window boundary therefore costs exactly one jump, which matches the BFS distances [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def jump(self, nums: List[int]) -> int:
        jumps = end = far = 0
        for i in range(len(nums) - 1):
            if i + nums[i] > far:
                far = i + nums[i]
            if i == end:
                jumps += 1
                end = far
        return jumps
```

## Approach 2: DP over indices
**Idea.** `dp[j]` = fewest jumps to reach j, relaxing from every i that can reach j. DP is taught on Day 29.

**Why it works.** The last jump into j comes from some i < j with i + nums[i] ≥ j [Certain].

**Complexity.** Time O(n · max jump), space O(n) [Certain].

```python
class Solution:
    def jump(self, nums: List[int]) -> int:
        n = len(nums)
        INF = n
        dp = [0] + [INF] * (n - 1)
        for i in range(n):
            for j in range(i + 1, min(n, i + nums[i] + 1)):
                if dp[i] + 1 < dp[j]:
                    dp[j] = dp[i] + 1
        return dp[-1]
```

## Interview choice
Approach 1 [Likely]; explain it as BFS where each layer is a contiguous window.
