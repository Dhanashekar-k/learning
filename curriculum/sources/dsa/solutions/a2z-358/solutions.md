# Insertion at the tail of Linked List: solutions

[Insertion at the tail of Linked List (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/linked-list-insertion-1587115620/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

The checker compares the values of the returned list.

## Brute force
**Idea.** Copy, append, rebuild.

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
    def insertAtTail(self, head: Optional[ListNode], X: int) -> Optional[ListNode]:
        return _from_list(_to_list(head) + [X])
```

## Approach 1: Walk to the tail and link
**Idea.** One walk, one link.

**Why it works.** Only the tail's next was None; pointing it at the new node appends it and keeps every other link [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def insertAtTail(self, head: Optional[ListNode], X: int) -> Optional[ListNode]:
        node = ListNode(X)
        if head is None:
            return node
        cur = head
        while cur.next:
            cur = cur.next
        cur.next = node
        return head
```

## Interview choice
Approach 1 [Likely].
