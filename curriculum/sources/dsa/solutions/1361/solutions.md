# 1361. Validate Binary Tree Nodes: solutions

[LeetCode 1361](https://leetcode.com/problems/validate-binary-tree-nodes/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Try every node as the root.

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def validateBinaryTreeNodes(self, n: int, leftChild: List[int], rightChild: List[int]) -> bool:
        for root in range(n):
            seen = {root}
            stack = [root]
            ok = True
            while stack and ok:
                u = stack.pop()
                for c in (leftChild[u], rightChild[u]):
                    if c == -1:
                        continue
                    if c in seen:
                        ok = False
                        break
                    seen.add(c)
                    stack.append(c)
            if ok and len(seen) == n:
                return True
        return False
```

## Approach 1: In-degrees, unique root, reachability
**Idea.** Find the only possible root, then check it reaches everything. In-degrees are taught on Day 24, BFS on Day 23.

**Why it works.** A binary tree has exactly one node with no parent and every other node has exactly one parent. If in-degrees satisfy that, the edges number n − 1; if the root also reaches all n nodes, the structure is a connected graph with n − 1 edges, which is a tree, and each node has at most two children by construction [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
from collections import deque

class Solution:
    def validateBinaryTreeNodes(self, n: int, leftChild: List[int], rightChild: List[int]) -> bool:
        indeg = [0] * n
        for c in leftChild + rightChild:
            if c != -1:
                indeg[c] += 1
                if indeg[c] > 1:
                    return False
        roots = [i for i in range(n) if indeg[i] == 0]
        if len(roots) != 1:
            return False
        seen = 1
        q = deque(roots)
        while q:
            u = q.popleft()
            for c in (leftChild[u], rightChild[u]):
                if c != -1:
                    seen += 1
                    q.append(c)
        return seen == n
```

## Approach 2: Union-find on parent-child links
**Idea.** Each link must join a child that has no parent yet to a different component. Union-find is taught on Day 25.

**Why it works.** Rejecting a link whose child already has a parent enforces in-degree ≤ 1; rejecting a link inside one component rules out cycles; finishing with exactly one component means the n − 1 accepted links connect all nodes [Certain].

**Complexity.** Time O(n · α(n)), space O(n) [Certain].

```python
class Solution:
    def validateBinaryTreeNodes(self, n: int, leftChild: List[int], rightChild: List[int]) -> bool:
        parent = list(range(n))
        has_parent = [False] * n

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        comps = n
        for p in range(n):
            for c in (leftChild[p], rightChild[p]):
                if c == -1:
                    continue
                if has_parent[c]:
                    return False
                has_parent[c] = True
                rp, rc = find(p), find(c)
                if rp == rc:
                    return False
                parent[rc] = rp
                comps -= 1
        return comps == 1
```

## Interview choice
Approach 1 [Likely]; it states the tree conditions directly.
