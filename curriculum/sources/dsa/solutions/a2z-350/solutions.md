# Delete Tail of Doubly Linked List: solutions

[Delete Tail of Doubly Linked List (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/delete-tail-of-dll?category=fundamentals-doubly-ll&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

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
    def deleteTail(self, head: "Node") -> "Node":
        return _build(_vals(head)[:-1])
```

## Approach 1: Unlink the last node
**Idea.** Walk to the tail and cut it off.

**Why it works.** Only the new tail's next and the old tail's prev change; every other link is untouched [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def deleteTail(self, head: "Node") -> "Node":
        if head.next is None:
            return None
        tail = head
        while tail.next:
            tail = tail.next
        tail.prev.next = None
        tail.prev = None
        return head
```

## Interview choice
Approach 1 [Likely]; update both next and prev on every relink.
