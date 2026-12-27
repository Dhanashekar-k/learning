# Insertion before the value X in Linked List: solutions

[Insertion before the value X in LL (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/insertion-before-the-value-x-in-ll?category=fundamentals-single-ll&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

The checker compares the values of the returned list.

## Brute force
**Idea.** Copy, insert, rebuild.

**Complexity.** Time O(n), space O(n) [Certain].

```python
def _to_list(head):
    out = []
    while head:
        out.append(head.val)
        head = head.next
    return out

def _from_list(vals):
    dummy = cur = ListNode(0)
    for v in vals:
        cur.next = ListNode(v)
        cur = cur.next
    return dummy.next


class Solution:
    def insertBeforeX(self, head: Optional[ListNode], X: int, val: int) -> Optional[ListNode]:
        vals = _to_list(head)
        if X in vals:
            vals.insert(vals.index(X), val)
        return _from_list(vals)
```

## Approach 1: Dummy node and predecessor search
**Idea.** Stop before the first X and splice.

**Why it works.** prev ends at the node right before the first X (or at the end); splicing there puts val immediately before X [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def insertBeforeX(self, head: Optional[ListNode], X: int, val: int) -> Optional[ListNode]:
        dummy = ListNode(0, head)
        prev = dummy
        while prev.next and prev.next.val != X:
            prev = prev.next
        if prev.next:
            prev.next = ListNode(val, prev.next)
        return dummy.next
```

## Interview choice
Approach 1 [Likely].
