# 173. Binary Search Tree Iterator: solutions

[LeetCode 173](https://leetcode.com/problems/binary-search-tree-iterator/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

The checker builds trees from level-order lists.

## Brute force
**Idea.** Store the inorder list.

**Complexity.** Time O(n) setup, O(1) per call, space O(n) [Certain].

```python
class BSTIterator:
    def __init__(self, root):
        self.vals, stack, node = [], [], root
        while stack or node:
            while node:
                stack.append(node)
                node = node.left
            node = stack.pop()
            self.vals.append(node.val)
            node = node.right
        self.i = 0

    def next(self) -> int:
        self.i += 1
        return self.vals[self.i - 1]

    def hasNext(self) -> bool:
        return self.i < len(self.vals)
```

## Approach 1: Controlled stack of the left spine
**Idea.** Lazy inorder. Trees are Day 16-17; design composition Day 45.

**Why it works.** The stack always holds the leftmost unvisited path; each node is pushed and popped once, so n calls cost O(n) total [Certain].

**Complexity.** Time amortised O(1) per call, space O(h) [Certain].

```python
class BSTIterator:
    def __init__(self, root):
        self.stack = []
        self._push(root)

    def _push(self, node):
        while node:
            self.stack.append(node)
            node = node.left

    def next(self) -> int:
        node = self.stack.pop()
        self._push(node.right)
        return node.val

    def hasNext(self) -> bool:
        return bool(self.stack)
```

## Interview choice
Approach 1 [Likely].
