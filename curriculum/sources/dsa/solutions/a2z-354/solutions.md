# Deletion of the tail of Linked List: solutions

[Deletion of the tail of Linked List (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/deletion-at-the-end-of-a-linked-list/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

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
    def deleteTail(self, head: Optional[ListNode]) -> Optional[ListNode]:
        return _from_list(_to_list(head)[:-1])
```

## Approach 1: Stop at the second-to-last node
**Idea.** One walk, one pointer change.

**Why it works.** After the loop, cur.next is the last node; cutting it leaves every other link intact [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def deleteTail(self, head: Optional[ListNode]) -> Optional[ListNode]:
        if head is None or head.next is None:
            return None
        cur = head
        while cur.next.next:
            cur = cur.next
        cur.next = None
        return head
```

## Interview choice
Approach 1 [Likely].
