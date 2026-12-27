# 876. Middle of the Linked List: solutions

[LeetCode 876](https://leetcode.com/problems/middle-of-the-linked-list/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Collect the nodes in a list and return the one at index `n // 2`.

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def middleNode(self, head: Optional[ListNode]) -> Optional[ListNode]:
        nodes = []
        while head:
            nodes.append(head)
            head = head.next
        return nodes[len(nodes) // 2]
```

## Approach 1: Count, then walk
**Idea.** One pass to count, a second to walk `n // 2` steps.

**Why it works.** Index `n // 2` is the middle for odd n and the second middle for even n [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def middleNode(self, head: Optional[ListNode]) -> Optional[ListNode]:
        n, cur = 0, head
        while cur:
            n += 1
            cur = cur.next
        for _ in range(n // 2):
            head = head.next
        return head
```

## Approach 2: Fast and slow pointers
**Idea.** Move one pointer one step and another two steps; when the fast one stops, the slow one is in the middle. Taught on Day 12.

**Why it works.** After k iterations `slow` is at index k and `fast` at index 2k. The loop stops at the first k with `2k ≥ n − 1`, which is `k = n // 2` [Certain].

**Complexity.** Time O(n), one pass; space O(1) [Certain].

```python
class Solution:
    def middleNode(self, head: Optional[ListNode]) -> Optional[ListNode]:
        slow = fast = head
        while fast and fast.next:
            slow = slow.next
            fast = fast.next.next
        return slow
```

## Interview choice
Approach 2 [Likely]: the fast/slow pattern reused in Reorder List, cycle detection and palindrome lists. Say which middle the loop condition produces.
