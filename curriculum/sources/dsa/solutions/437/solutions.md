# 437. Path Sum III: solutions

[LeetCode 437](https://leetcode.com/problems/path-sum-iii/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** From every node, walk all downward paths and count the hits.

**Complexity.** Time O(n·h), space O(h) [Certain].

```python
class Solution:
    def pathSum(self, root: Optional[TreeNode], targetSum: int) -> int:
        def from_here(node, s):
            if node is None:
                return 0
            s += node.val
            return (s == targetSum) + from_here(node.left, s) + from_here(node.right, s)

        total, stack = 0, [root]
        while stack:
            node = stack.pop()
            if node:
                total += from_here(node, 0)
                stack += [node.left, node.right]
        return total
```

## Approach 1: Prefix sums on the root path with backtracking
**Idea.** Count, at each node, the earlier prefixes on its root path that differ from the current prefix by exactly the target. Prefix sums are taught on Day 6, hash maps on Day 3, tree DFS on Day 16.

**Why it works.** Let `P(x)` be the sum from the root to x. A downward path from u to v sums to `P(v) − P(parent(u))`, with `P(parent(root)) = 0`. While v is being visited, the counter holds exactly the values `P(w)` for the strict ancestors w of v plus the 0 for "above the root", so `count[P(v) − target]` counts the valid start points. Decrementing after the subtree restores the invariant for siblings [Certain].

**Complexity.** Time O(n), space O(h) for the counter and stack [Certain].

```python
from collections import defaultdict

class Solution:
    def pathSum(self, root: Optional[TreeNode], targetSum: int) -> int:
        count = defaultdict(int)
        count[0] = 1

        def dfs(node, s):
            if node is None:
                return 0
            s += node.val
            found = count[s - targetSum]
            count[s] += 1
            found += dfs(node.left, s) + dfs(node.right, s)
            count[s] -= 1
            return found

        return dfs(root, 0)
```

## Approach 2: Iterative version of the prefix-sum DFS
**Idea.** The same with an explicit stack and an "exit" marker that undoes the counter.

**Why it works.** Entering and leaving a node happen in the same order as in the recursion, so the counter holds the same contents [Certain].

**Complexity.** Time O(n), space O(h) [Certain]. No recursion limit.

```python
from collections import defaultdict

class Solution:
    def pathSum(self, root: Optional[TreeNode], targetSum: int) -> int:
        count = defaultdict(int)
        count[0] = 1
        ans = 0
        stack = [(root, 0, False)] if root else []
        while stack:
            node, s, leaving = stack.pop()
            if leaving:
                count[s] -= 1
                continue
            s += node.val
            ans += count[s - targetSum]
            count[s] += 1
            stack.append((node, s, True))
            if node.right:
                stack.append((node.right, s, False))
            if node.left:
                stack.append((node.left, s, False))
        return ans
```

## Interview choice
Approach 1 [Likely]. Present the brute force first (it is O(n^2) only on skewed trees), then the prefix-sum identity borrowed from Subarray Sum Equals K.
