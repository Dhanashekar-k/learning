# 19. Remove Nth Node From End of List: solutions

[LeetCode 19](https://leetcode.com/problems/remove-nth-node-from-end-of-list/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Copy the values, drop the one at index L − n, and rebuild.

**Complexity.** Time O(L), space O(L) [Certain].

```python
class Solution:
    def removeNthFromEnd(self, head: Optional[ListNode], n: int) -> Optional[ListNode]:
        vals = []
        while head:
            vals.append(head.val)
            head = head.next
        del vals[len(vals) - n]
        new = None
        for v in reversed(vals):
            new = ListNode(v, new)
        return new
```

## Approach 1: Two passes with a dummy node
**Idea.** Count the length, then stop at the node before index L − n and unlink. Taught on Day 12.

**Why it works.** Walking L − n steps from a dummy placed before the head lands on the predecessor of the target; the dummy makes the head removable without a special case [Certain].

**Complexity.** Time O(L), space O(1) [Certain].

```python
class Solution:
    def removeNthFromEnd(self, head: Optional[ListNode], n: int) -> Optional[ListNode]:
        length, cur = 0, head
        while cur:
            length += 1
            cur = cur.next
        dummy = ListNode(0, head)
        prev = dummy
        for _ in range(length - n):
            prev = prev.next
        prev.next = prev.next.next
        return dummy.next
```

## Approach 2: One pass with a gap of n + 1
**Idea.** Advance `fast` n + 1 nodes from the dummy, then move both pointers together until `fast` falls off the end. Taught on Day 12.

**Why it works.** Invariant: `fast` is always n + 1 nodes ahead of `slow`. When `fast` is `None` (one past the last node), `slow` is n + 1 nodes before that position, which is the predecessor of the n-th node from the end [Certain].

**Complexity.** Time O(L), one pass; space O(1) [Certain].

```python
class Solution:
    def removeNthFromEnd(self, head: Optional[ListNode], n: int) -> Optional[ListNode]:
        dummy = ListNode(0, head)
        slow = fast = dummy
        for _ in range(n + 1):
            fast = fast.next
        while fast:
            slow, fast = slow.next, fast.next
        slow.next = slow.next.next
        return dummy.next
```

## Interview choice
Approach 2 [Likely]: it answers the one-pass follow-up. Say the gap invariant and why the dummy node is needed (removing the head).
