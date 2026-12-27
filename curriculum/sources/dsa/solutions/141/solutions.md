# 141. Linked List Cycle: solutions

[LeetCode 141](https://leetcode.com/problems/linked-list-cycle/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Remember every visited node; a repeat means a cycle.

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def hasCycle(self, head: Optional[ListNode]) -> bool:
        seen = set()
        while head:
            if head in seen:
                return True
            seen.add(head)
            head = head.next
        return False
```

## Approach 1: Fast and slow pointers (Floyd)
**Idea.** One pointer moves one step, the other two; they meet only if there is a cycle. Taught on Day 12.

**Why it works.** Without a cycle, `fast` reaches `None`. With a cycle of length L, once `slow` enters it, `fast` is somewhere in the cycle; each step increases `fast`'s lead by one node modulo L, so within L steps the lead becomes 0 and they meet [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def hasCycle(self, head: Optional[ListNode]) -> bool:
        slow = fast = head
        while fast and fast.next:
            slow = slow.next
            fast = fast.next.next
            if slow is fast:
                return True
        return False
```

## Interview choice
Approach 1 [Likely]. Give the brute force first in one sentence, then answer the O(1)-memory follow-up with the lapping argument. Expect the follow-up "where does the cycle start?" (LeetCode 142): reset one pointer to the head and move both one step at a time; they meet at the cycle's entry.
