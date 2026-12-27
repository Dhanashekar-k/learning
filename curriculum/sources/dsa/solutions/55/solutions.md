# 55. Jump Game: solutions

[LeetCode 55](https://leetcode.com/problems/jump-game/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Mark every index each reachable index can reach.

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def canJump(self, nums: List[int]) -> bool:
        n = len(nums)
        ok = [False] * n
        ok[0] = True
        for i in range(n):
            if ok[i]:
                for j in range(i + 1, min(n, i + nums[i] + 1)):
                    ok[j] = True
        return ok[-1]
```

## Approach 1: Farthest reach
**Idea.** Keep the farthest index reachable so far. Greedy is taught on Day 32.

**Why it works.** By induction the reachable indices among 0..i form the prefix 0..reach: any index ≤ reach can be reached because some earlier reachable j jumps at least that far, and nothing beyond reach is reachable from indices ≤ i [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def canJump(self, nums: List[int]) -> bool:
        reach = 0
        for i, x in enumerate(nums):
            if i > reach:
                return False
            if i + x > reach:
                reach = i + x
        return True
```

## Approach 2: Move the goal backward
**Idea.** Scan from the right; whenever index i can reach the current goal, make i the new goal; succeed if the goal reaches 0.

**Why it works.** If i can reach the goal and the goal can reach the end, then i can reach the end; and if no index between can reach the goal, the closest one that can is the best next goal, since any index that can reach a farther goal can reach a nearer one too [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def canJump(self, nums: List[int]) -> bool:
        goal = len(nums) - 1
        for i in range(len(nums) - 2, -1, -1):
            if i + nums[i] >= goal:
                goal = i
        return goal == 0
```

## Interview choice
Approach 1 [Likely]; state the prefix invariant out loud.
