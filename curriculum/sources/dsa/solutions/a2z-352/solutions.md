# Deletion of the head of LL: solutions

[Deletion of the head of LL (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/deletion-of-the-head-of-ll?category=fundamentals-single-ll&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

The checker compares the values of the returned list.

## Brute force
**Idea.** Copy, drop, rebuild.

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
    def deleteHead(self, head: Optional[ListNode]) -> Optional[ListNode]:
        return _from_list(_to_list(head)[1:])
```

## Approach 1: Move the head
**Idea.** Return head.next. Taught on Day 12.

**Why it works.** The list starting at head.next is exactly the original without its first node [Certain].

**Complexity.** Time O(1), space O(1) [Certain].

```python
class Solution:
    def deleteHead(self, head: Optional[ListNode]) -> Optional[ListNode]:
        return head.next if head else None
```

## Interview choice
Approach 1 [Likely].
