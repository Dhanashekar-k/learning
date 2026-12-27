# Insert node before head in Doubly Linked List: solutions

[Insert node before head in Doubly Linked List (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/insert-node-before-head-in-dll?category=fundamentals-doubly-ll&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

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
    def insertBeforeHead(self, head: "Node", X: int) -> "Node":
        return _build([X] + _vals(head))
```

## Approach 1: Two links at the front
**Idea.** Link the new node and the old head both ways.

**Why it works.** Following next from the new node visits X then the old list, and every prev link is consistent [Certain].

**Complexity.** Time O(1), space O(1) [Certain].

```python
class Solution:
    def insertBeforeHead(self, head: "Node", X: int) -> "Node":
        node = Node(X, head, None)
        if head:
            head.prev = node
        return node
```

## Interview choice
Approach 1 [Likely]; update both next and prev on every relink.
