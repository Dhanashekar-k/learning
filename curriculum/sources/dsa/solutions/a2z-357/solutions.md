# Insertion at the Kth position of Linked List: solutions

[Insertion at the Kth position of LL (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/insertion-at-the-kth-position-of-ll?category=fundamentals-single-ll&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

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
    def insertAtKthPosition(self, head: Optional[ListNode], X: int, K: int) -> Optional[ListNode]:
        vals = _to_list(head)
        vals.insert(K - 1, X)
        return _from_list(vals)
```

## Approach 1: Dummy node and predecessor
**Idea.** Splice after node K − 1.

**Why it works.** After K − 1 steps from the dummy, prev is the node that must precede X; splicing keeps every other link [Certain].

**Complexity.** Time O(K), space O(1) [Certain].

```python
class Solution:
    def insertAtKthPosition(self, head: Optional[ListNode], X: int, K: int) -> Optional[ListNode]:
        dummy = ListNode(0, head)
        prev = dummy
        for _ in range(K - 1):
            prev = prev.next
        prev.next = ListNode(X, prev.next)
        return dummy.next
```

## Interview choice
Approach 1 [Likely].
