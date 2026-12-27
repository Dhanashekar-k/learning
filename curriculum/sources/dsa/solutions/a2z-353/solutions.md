# Deletion of the Kth element of Linked List: solutions

[Deletion of the Kth element of LL (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/deletion-of-the-kth-element-of-ll?category=fundamentals-single-ll&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

The checker compares the values of the returned list.

## Brute force
**Idea.** Copy, delete, rebuild.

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
    def deleteKthNode(self, head: Optional[ListNode], k: int) -> Optional[ListNode]:
        vals = _to_list(head)
        del vals[k - 1]
        return _from_list(vals)
```

## Approach 1: Dummy node and predecessor
**Idea.** Unlink prev.next. Taught on Day 12.

**Why it works.** After k − 1 steps from the dummy, prev is the node before the k-th; skipping its next removes exactly the k-th node [Certain].

**Complexity.** Time O(k), space O(1) [Certain].

```python
class Solution:
    def deleteKthNode(self, head: Optional[ListNode], k: int) -> Optional[ListNode]:
        dummy = ListNode(0, head)
        prev = dummy
        for _ in range(k - 1):
            prev = prev.next
        prev.next = prev.next.next
        return dummy.next
```

## Interview choice
Approach 1 [Likely].
