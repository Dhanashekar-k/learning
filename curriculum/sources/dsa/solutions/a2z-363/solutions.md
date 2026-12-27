# Removing given node in Doubly Linked List: solutions

[Removing given node in Doubly Linked List (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/removing-given-node-in-dll?category=fundamentals-doubly-ll&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

The checker builds doubly linked lists, verifies every prev link of the result, and compares the values.

## Brute force
**Idea.** Read the values into a Python list, edit it, and build a fresh doubly linked list.

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def deleteGivenNode(self, node: "Node") -> None:
        head, i = node, 0
        while head.prev:
            head, i = head.prev, i + 1
        prev = head
        for _ in range(i - 1):
            prev = prev.next
        target = prev.next
        prev.next = target.next
        if target.next:
            target.next.prev = prev
        target.prev = target.next = None
```

## Approach 1: Use the node's own neighbours
**Idea.** Splice with prev and next. Taught on Day 12.

**Why it works.** The node knows both neighbours, so joining them removes it in O(1); the head is unchanged because the node is not the head [Certain].

**Complexity.** Time O(1), space O(1) [Certain].

```python
class Solution:
    def deleteGivenNode(self, node: "Node") -> None:
        p, q = node.prev, node.next
        p.next = q
        if q:
            q.prev = p
        node.prev = node.next = None
```

## Interview choice
Approach 1 [Likely]; update both next and prev on every relink.
