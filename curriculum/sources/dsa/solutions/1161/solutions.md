# 1161. Maximum Level Sum of a Binary Tree: solutions

[LeetCode 1161](https://leetcode.com/problems/maximum-level-sum-of-a-binary-tree/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

LeetCode defines `TreeNode` (fields `val`, `left`, `right`); the code below uses it as given.

## Brute force
**Idea.** Compute the height, then for each level traverse the whole tree and add the values found at that depth.

**Complexity.** Time O(n·h), O(n^2) on a path-shaped tree; space O(h) for the explicit stack [Certain].

```python
class Solution:
    def maxLevelSum(self, root: Optional[TreeNode]) -> int:
        def nodes_with_depth():
            st = [(root, 1)]
            while st:
                node, d = st.pop()
                if node:
                    yield node, d
                    st.append((node.left, d + 1))
                    st.append((node.right, d + 1))

        height = max(d for _, d in nodes_with_depth())
        best_level, best_sum = 1, None
        for level in range(1, height + 1):
            s = sum(node.val for node, d in nodes_with_depth() if d == level)
            if best_sum is None or s > best_sum:
                best_level, best_sum = level, s
        return best_level
```

## Approach 1: Breadth-first search, one level per round
**Idea.** Keep a queue; each round processes exactly the nodes that were in the queue when the round began, which is one level. Level-order traversal is taught on Day 17.

**Why it works.** Invariant: at the start of round L the queue holds exactly the nodes at depth L, because round L - 1 removed all depth-(L - 1) nodes and added only their children. So the round's sum is the level-L total, and a strict comparison keeps the smallest level on ties [Certain].

**Complexity.** Time O(n), space O(w) where w is the widest level (up to about n/2) [Certain].

```python
from collections import deque

class Solution:
    def maxLevelSum(self, root: Optional[TreeNode]) -> int:
        q = deque([root])
        level, best_level, best_sum = 0, 1, float("-inf")
        while q:
            level += 1
            s = 0
            for _ in range(len(q)):
                node = q.popleft()
                s += node.val
                if node.left:
                    q.append(node.left)
                if node.right:
                    q.append(node.right)
            if s > best_sum:
                best_level, best_sum = level, s
        return best_level
```

## Approach 2: Depth-first search with a list of level sums
**Idea.** Traverse in any order carrying the depth; add each value to `sums[depth]`, growing the list when a new depth appears. Then take the first index of the maximum. Depth-first search on trees is taught on Day 16. Written with an explicit stack so a path 10^4 deep does not hit Python's recursion limit.

**Why it works.** Every node is visited once with its true depth, so after the traversal `sums[d]` is the total of level d + 1. `sums.index(max(sums))` returns the first, hence smallest, level among ties [Certain].

**Complexity.** Time O(n), space O(h) for the stack plus O(h) for the sums [Certain].

```python
class Solution:
    def maxLevelSum(self, root: Optional[TreeNode]) -> int:
        sums = []
        st = [(root, 0)]
        while st:
            node, d = st.pop()
            if not node:
                continue
            if d == len(sums):
                sums.append(0)
            sums[d] += node.val
            st.append((node.right, d + 1))
            st.append((node.left, d + 1))
        return sums.index(max(sums)) + 1
```

## Interview choice
Approach 1 [Likely]: "per level" in the statement is the cue for level-order traversal, and the frozen queue size is the one detail worth saying aloud. Mention Approach 2 when the interviewer asks for a DFS, and explain why you used an explicit stack (recursion depth up to 10^4 on a skewed tree).
