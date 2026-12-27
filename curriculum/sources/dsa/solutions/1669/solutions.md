# 1669. Merge In Between Linked Lists: solutions

[LeetCode 1669](https://leetcode.com/problems/merge-in-between-linked-lists/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Through Python lists, then rebuild.

**Complexity.** Time O(n + m), space O(n + m) [Certain].

```python
class Solution:
    def mergeInBetween(self, list1: ListNode, a: int, b: int, list2: ListNode) -> ListNode:
        def vals(h):
            out = []
            while h:
                out.append(h.val)
                h = h.next
            return out

        merged = vals(list1)
        merged[a:b + 1] = vals(list2)
        dummy = cur = ListNode(0)
        for v in merged:
            cur.next = ListNode(v)
            cur = cur.next
        return dummy.next
```

## Approach 1: Relink two pointers
**Idea.** Find node a − 1 and node b + 1, then splice. Linked lists are taught on Day 12.

**Why it works.** After `before.next = list2` and `tail2.next = after`, following next from the head visits list1[0..a−1], then list2, then list1[b+1..], which is the required list; the removed nodes are no longer reachable [Certain].

**Complexity.** Time O(n + m), space O(1) [Certain].

```python
class Solution:
    def mergeInBetween(self, list1: ListNode, a: int, b: int, list2: ListNode) -> ListNode:
        before = list1
        for _ in range(a - 1):
            before = before.next
        after = before
        for _ in range(b - a + 2):
            after = after.next
        tail = list2
        while tail.next:
            tail = tail.next
        before.next = list2
        tail.next = after
        return list1
```

## Interview choice
Approach 1 [Likely].
