# 21. Merge Two Sorted Lists: solutions

[LeetCode 21](https://leetcode.com/problems/merge-two-sorted-lists/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Gather all values, sort, rebuild.

**Complexity.** Time O((n + m) log(n + m)), space O(n + m) [Certain].

```python
class Solution:
    def mergeTwoLists(self, list1: Optional[ListNode], list2: Optional[ListNode]) -> Optional[ListNode]:
        vals = []
        for node in (list1, list2):
            while node:
                vals.append(node.val)
                node = node.next
        head = None
        for v in sorted(vals, reverse=True):
            head = ListNode(v, head)
        return head
```

## Approach 1: Iterative splice with a dummy head
**Idea.** Repeatedly attach the smaller head to the tail of the result. Taught on Day 12.

**Why it works.** Invariant: `dummy.next .. tail` is a sorted list of all nodes taken so far, and every taken node is ≤ every node still in either list. Taking the smaller head preserves both facts; the leftover list is sorted and ≥ everything taken, so attaching it finishes the merge [Certain].

**Complexity.** Time O(n + m), space O(1) [Certain].

```python
class Solution:
    def mergeTwoLists(self, list1: Optional[ListNode], list2: Optional[ListNode]) -> Optional[ListNode]:
        dummy = tail = ListNode()
        while list1 and list2:
            if list1.val <= list2.val:
                tail.next, list1 = list1, list1.next
            else:
                tail.next, list2 = list2, list2.next
            tail = tail.next
        tail.next = list1 or list2
        return dummy.next
```

## Approach 2: Recursive
**Idea.** The smaller head is the merged head; its `next` is the merge of the rest. Recursion is taught on Day 15.

**Why it works.** By induction on the total length: the recursive call returns a sorted merge of the remaining nodes, all ≥ the chosen head [Certain].

**Complexity.** Time O(n + m), space O(n + m) call stack (at most 100 here) [Certain].

```python
class Solution:
    def mergeTwoLists(self, list1: Optional[ListNode], list2: Optional[ListNode]) -> Optional[ListNode]:
        if not list1 or not list2:
            return list1 or list2
        if list1.val <= list2.val:
            list1.next = self.mergeTwoLists(list1.next, list2)
            return list1
        list2.next = self.mergeTwoLists(list1, list2.next)
        return list2
```

## Interview choice
Approach 1 [Likely]: O(1) space and the dummy-node idiom you will reuse in many list problems. Approach 2 is elegant; mention its stack cost.
