# 230. Kth Smallest Element in a BST: solutions

[LeetCode 230](https://leetcode.com/problems/kth-smallest-element-in-a-bst/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Collect every value, sort, index.

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
class Solution:
    def kthSmallest(self, root: Optional[TreeNode], k: int) -> int:
        vals, stack = [], [root]
        while stack:
            node = stack.pop()
            if node:
                vals.append(node.val)
                stack += [node.left, node.right]
        return sorted(vals)[k - 1]
```

## Approach 1: Iterative in-order, stop at the k-th node
**Idea.** Pop nodes in increasing order with a stack; the k-th pop is the answer. Taught on Day 17.

**Why it works.** Invariant: the stack holds the ancestors whose left subtrees are being or have been processed but who have not been visited; each pop yields the smallest unvisited value. So pops come out in sorted order [Certain].

**Complexity.** Time O(h + k), space O(h) [Certain].

```python
class Solution:
    def kthSmallest(self, root: Optional[TreeNode], k: int) -> int:
        stack, node = [], root
        while True:
            while node:
                stack.append(node)
                node = node.left
            node = stack.pop()
            k -= 1
            if k == 0:
                return node.val
            node = node.right
```

## Approach 2: Subtree sizes (for repeated queries)
**Idea.** Compute each node's subtree size once; at a node with left size L, the answer is the node if `k = L + 1`, in the left subtree if `k ≤ L`, else in the right subtree with `k − L − 1`.

**Why it works.** The left subtree holds exactly the L smallest values of the node's subtree [Certain].

**Complexity.** Time O(n) to compute sizes, then O(h) per query; space O(n) [Certain]. This is the answer to the follow-up "the tree is modified often and kth smallest is asked often" (store and maintain sizes on insert/delete).

```python
class Solution:
    def kthSmallest(self, root: Optional[TreeNode], k: int) -> int:
        size = {None: 0}
        stack = [(root, False)]
        while stack:
            node, done = stack.pop()
            if node is None:
                continue
            if done:
                size[node] = 1 + size[node.left] + size[node.right]
            else:
                stack += [(node, True), (node.left, False), (node.right, False)]
        node = root
        while True:
            left = size[node.left]
            if k == left + 1:
                return node.val
            if k <= left:
                node = node.left
            else:
                k -= left + 1
                node = node.right
```

## Interview choice
Approach 1 [Likely]. Answer the follow-up about frequent queries with Approach 2's augmented sizes.
