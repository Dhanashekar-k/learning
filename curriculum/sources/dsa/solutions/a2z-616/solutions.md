# Sort LL: solutions

[Sort List (LeetCode 148, Striver A2Z item)](https://leetcode.com/problems/sort-list/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Insertion sort with a dummy head.

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def sortList(self, head: Optional[ListNode]) -> Optional[ListNode]:
        dummy = ListNode(0)
        cur = head
        while cur:
            nxt = cur.next
            p = dummy
            while p.next and p.next.val <= cur.val:
                p = p.next
            cur.next = p.next
            p.next = cur
            cur = nxt
        return dummy.next
```

## Approach 1: Top-down merge sort
**Idea.** Split with slow/fast pointers and merge. Taught on Days 12-13.

**Why it works.** Each level splits every sublist into halves and merges them in linear time, and merging two sorted lists yields a sorted list; there are log n levels [Certain].

**Complexity.** Time O(n log n), space O(log n) recursion [Certain].

```python
class Solution:
    def sortList(self, head: Optional[ListNode]) -> Optional[ListNode]:
        if head is None or head.next is None:
            return head
        slow, fast = head, head.next
        while fast and fast.next:
            slow = slow.next
            fast = fast.next.next
        right = slow.next
        slow.next = None
        a, b = self.sortList(head), self.sortList(right)
        dummy = t = ListNode(0)
        while a and b:
            if a.val <= b.val:
                t.next, a = a, a.next
            else:
                t.next, b = b, b.next
            t = t.next
        t.next = a or b
        return dummy.next
```

## Interview choice
Approach 1 [Likely]; bottom-up merge sort achieves O(1) extra space if asked.
