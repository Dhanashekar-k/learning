# Delete Kth Element of Doubly Linked List: solutions

[Delete Kth Element of Doubly Linked List (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/delete-kth-element-of-dll?category=fundamentals-doubly-ll&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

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
    def deleteKthElement(self, head: "Node", k: int) -> "Node":
        vals = _vals(head)
        del vals[k - 1]
        return _build(vals)
```

## Approach 1: Join the neighbours
**Idea.** Find node k and splice it out.

**Why it works.** x.prev and x.next become adjacent in both directions, which is exactly the list without x [Certain].

**Complexity.** Time O(k), space O(1) [Certain].

```python
class Solution:
    def deleteKthElement(self, head: "Node", k: int) -> "Node":
        x = head
        for _ in range(k - 1):
            x = x.next
        if x.prev:
            x.prev.next = x.next
        if x.next:
            x.next.prev = x.prev
        new_head = x.next if x is head else head
        x.prev = x.next = None
        return new_head
```

## Interview choice
Approach 1 [Likely]; update both next and prev on every relink.
