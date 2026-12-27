# Insert before given node in Doubly Linked List: solutions

[Insert before given node in Doubly Linked List (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/insert-before-given-node-in-dll?category=fundamentals-doubly-ll&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

The checker builds doubly linked lists, verifies every prev link of the result, and compares the values.

## Brute force
**Idea.** Read the values into a Python list, edit it, and build a fresh doubly linked list.

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def insertBeforeGivenNode(self, node: "Node", X: int) -> None:
        head, i = node, 0
        while head.prev:
            head, i = head.prev, i + 1
        prev = head
        for _ in range(i - 1):
            prev = prev.next
        new = Node(X, prev.next, prev)
        prev.next.prev = new
        prev.next = new
```

## Approach 1: Use node.prev
**Idea.** Splice between node.prev and node. Taught on Day 12.

**Why it works.** Both neighbours of the new position are known, so four assignments insert X without walking [Certain].

**Complexity.** Time O(1), space O(1) [Certain].

```python
class Solution:
    def insertBeforeGivenNode(self, node: "Node", X: int) -> None:
        p = node.prev
        new = Node(X, node, p)
        p.next = new
        node.prev = new
```

## Interview choice
Approach 1 [Likely]; update both next and prev on every relink.
