# Insertion at the head of Linked List: solutions

[Insertion at the head of LL (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/insertion-at-the-head-of-ll?category=fundamentals-single-ll&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

The checker compares the values of the returned list.

## Brute force
**Idea.** Copy, prepend, rebuild.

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
    def insertAtHead(self, head: Optional[ListNode], X: int) -> Optional[ListNode]:
        return _from_list([X] + _to_list(head))
```

## Approach 1: New node before the head
**Idea.** One link.

**Why it works.** The new node points to the old list, so following next from it visits X and then every old node [Certain].

**Complexity.** Time O(1), space O(1) [Certain].

```python
class Solution:
    def insertAtHead(self, head: Optional[ListNode], X: int) -> Optional[ListNode]:
        return ListNode(X, head)
```

## Interview choice
Approach 1 [Likely].
