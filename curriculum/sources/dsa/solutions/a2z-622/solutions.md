# Find the starting point in LL: solutions

[Linked List Cycle II (LeetCode 142, Striver A2Z item)](https://leetcode.com/problems/linked-list-cycle-ii/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

The checker builds the cycle from pos and reports the index of the returned node (None if no cycle).

## Brute force
**Idea.** Set of visited nodes.

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def detectCycle(self, head: Optional[ListNode]) -> Optional[ListNode]:
        seen = set()
        while head:
            if id(head) in seen:
                return head
            seen.add(id(head))
            head = head.next
        return None
```

## Approach 1: Floyd's tortoise and hare
**Idea.** Meet, then walk from the head and the meeting point. Taught on Day 12.

**Why it works.** From the identity a = kc − b, a pointer starting at the meeting point and one starting at the head reach the cycle entrance at the same step [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def detectCycle(self, head: Optional[ListNode]) -> Optional[ListNode]:
        slow = fast = head
        while fast and fast.next:
            slow = slow.next
            fast = fast.next.next
            if slow is fast:
                p = head
                while p is not slow:
                    p = p.next
                    slow = slow.next
                return p
        return None
```

## Interview choice
Approach 1 [Likely]; derive a = kc − b on the board.
