# Insert node before tail in Doubly Linked List: solutions

[Insert node before tail in Doubly Linked List (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/insert-node-before-tail-in-dll?category=fundamentals-doubly-ll&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

The checker builds doubly linked lists, verifies every prev link of the result, and compares the values.

## Brute force
**Idea.** Read the values into a Python list, edit it, and build a fresh doubly linked list.

**Complexity.** Time O(n), space O(n) [Certain].

```python
def _vals(head):
    out = []
    while head:
        out.append(head.data)
        head = head.next
    return out


def _build(vals):
    head = prev = None
    for v in vals:
        node = Node(v, None, prev)
        if prev:
            prev.next = node
        else:
            head = node
        prev = node
    return head


class Solution:
    def insertBeforeTail(self, head: "Node", X: int) -> "Node":
        vals = _vals(head)
        vals.insert(len(vals) - 1, X)
        return _build(vals)
```

## Approach 1: Splice before the tail
**Idea.** Walk to the tail and splice.

**Why it works.** The new node is linked both ways to the tail and to the tail's old predecessor, so it sits exactly before the tail [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def insertBeforeTail(self, head: "Node", X: int) -> "Node":
        t = head
        while t.next:
            t = t.next
        node = Node(X, t, t.prev)
        if t.prev:
            t.prev.next = node
        else:
            head = node
        t.prev = node
        return head
```

## Interview choice
Approach 1 [Likely]; update both next and prev on every relink.
