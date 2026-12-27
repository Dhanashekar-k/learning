# 2095. Delete the Middle Node of a Linked List: solutions

[LeetCode 2095](https://leetcode.com/problems/delete-the-middle-node-of-a-linked-list/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Array of nodes, drop the middle, relink.

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def deleteMiddle(self, head: Optional[ListNode]) -> Optional[ListNode]:
        nodes = []
        while head:
            nodes.append(head)
            head = head.next
        del nodes[len(nodes) // 2]
        for a, b in zip(nodes, nodes[1:]):
            a.next = b
        if nodes:
            nodes[-1].next = None
        return nodes[0] if nodes else None
```

## Approach 1: Count, then walk to the predecessor
**Idea.** One pass to count n, a second to stop at index ⌊n/2⌋ − 1 and unlink the next node.

**Why it works.** After ⌊n/2⌋ − 1 steps from the head the pointer is at the predecessor of the middle [Certain].

**Complexity.** Time O(n) (two passes), space O(1) [Certain].

```python
class Solution:
    def deleteMiddle(self, head: Optional[ListNode]) -> Optional[ListNode]:
        n, node = 0, head
        while node:
            n += 1
            node = node.next
        if n == 1:
            return None
        node = head
        for _ in range(n // 2 - 1):
            node = node.next
        node.next = node.next.next
        return head
```

## Approach 2: Fast and slow pointers, fast starting two ahead
**Idea.** Slow stops at the predecessor of the middle in one pass. Taught on Day 12.

**Why it works.** After k iterations slow is at index k and fast at index 2k + 2. The loop stops when index 2k + 2 or 2k + 3 is past the end, i.e. at the first k with `2k + 3 ≥ n`, which gives `k = ⌊n/2⌋ − 1` for n ≥ 2 [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def deleteMiddle(self, head: Optional[ListNode]) -> Optional[ListNode]:
        if head.next is None:
            return None
        slow, fast = head, head.next.next
        while fast and fast.next:
            slow = slow.next
            fast = fast.next.next
        slow.next = slow.next.next
        return head
```

## Interview choice
Approach 2 [Likely]; explain the offset with the k-iterations argument or a dry run on n = 4.
