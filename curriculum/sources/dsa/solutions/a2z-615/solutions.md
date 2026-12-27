# Rotate a LL: solutions

[Rotate List (LeetCode 61, Striver A2Z item)](https://leetcode.com/problems/rotate-list/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** k mod n single rotations.

**Complexity.** Time O(n · (k mod n)), space O(1) [Certain].

```python
class Solution:
    def rotateRight(self, head: Optional[ListNode], k: int) -> Optional[ListNode]:
        n, cur = 0, head
        while cur:
            n, cur = n + 1, cur.next
        if n <= 1:
            return head
        for _ in range(k % n):
            prev, cur = None, head
            while cur.next:
                prev, cur = cur, cur.next
            prev.next = None
            cur.next = head
            head = cur
        return head
```

## Approach 1: Close the ring and cut once
**Idea.** One length pass, one cut. Taught on Day 12.

**Why it works.** Rotating right by k moves the last k mod n nodes to the front in order; in a ring, cutting after node n − k mod n produces exactly that order [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def rotateRight(self, head: Optional[ListNode], k: int) -> Optional[ListNode]:
        if head is None or head.next is None:
            return head
        n, tail = 1, head
        while tail.next:
            tail = tail.next
            n += 1
        k %= n
        if k == 0:
            return head
        tail.next = head
        new_tail = tail
        for _ in range(n - k):
            new_tail = new_tail.next
        new_head = new_tail.next
        new_tail.next = None
        return new_head
```

## Interview choice
Approach 1 [Likely].
