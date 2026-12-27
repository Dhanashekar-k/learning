# Delete the element with value X: solutions

[Delete the element with value X (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/delete-the-element-with-value-x?category=fundamentals-single-ll&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

The checker compares the values of the returned list.

## Brute force
**Idea.** Copy, remove, rebuild.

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
    def deleteNodeWithValueX(self, head: Optional[ListNode], X: int) -> Optional[ListNode]:
        vals = _to_list(head)
        if X in vals:
            vals.remove(X)
        return _from_list(vals)
```

## Approach 1: Dummy node and predecessor search
**Idea.** Find the node before the first X.

**Why it works.** prev stops at the last node before the first X (or at the end); unlinking its next removes exactly that node [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def deleteNodeWithValueX(self, head: Optional[ListNode], X: int) -> Optional[ListNode]:
        dummy = ListNode(0, head)
        prev = dummy
        while prev.next and prev.next.val != X:
            prev = prev.next
        if prev.next:
            prev.next = prev.next.next
        return dummy.next
```

## Interview choice
Approach 1 [Likely].
