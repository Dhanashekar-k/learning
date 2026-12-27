# 23. Merge k Sorted Lists: solutions

[LeetCode 23](https://leetcode.com/problems/merge-k-sorted-lists/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Gather all values, sort, rebuild.

**Complexity.** Time O(N log N), space O(N) [Certain].

```python
class Solution:
    def mergeKLists(self, lists: List[Optional[ListNode]]) -> Optional[ListNode]:
        vals = []
        for node in lists:
            while node:
                vals.append(node.val)
                node = node.next
        dummy = tail = ListNode()
        for v in sorted(vals):
            tail.next = ListNode(v)
            tail = tail.next
        return dummy.next
```

## Approach 1: Min-heap of current heads
**Idea.** Repeatedly take the smallest head among k lists. Heaps are taught on Day 18.

**Why it works.** Invariant: the heap holds the first unmerged node of every list that still has nodes. The global minimum of the remaining nodes is one of those heads, so popping it extends the output correctly; pushing its successor restores the invariant. The list index breaks ties so nodes are never compared [Certain].

**Complexity.** Time O(N log k), space O(k) [Certain].

```python
import heapq

class Solution:
    def mergeKLists(self, lists: List[Optional[ListNode]]) -> Optional[ListNode]:
        heap = [(node.val, i, node) for i, node in enumerate(lists) if node]
        heapq.heapify(heap)
        dummy = tail = ListNode()
        while heap:
            _, i, node = heapq.heappop(heap)
            tail.next = node
            tail = node
            if node.next:
                heapq.heappush(heap, (node.next.val, i, node.next))
        return dummy.next
```

## Approach 2: Divide and conquer, merge in pairs
**Idea.** Merge lists in pairs, halving the number of lists each round, with the two-list merge from Day 12.

**Why it works.** Each round merges sorted lists into sorted lists; after about log2 k rounds one list remains. Every node takes part in one merge per round [Certain].

**Complexity.** Time O(N log k), space O(1) extra besides the list of lists [Certain].

```python
class Solution:
    def mergeKLists(self, lists: List[Optional[ListNode]]) -> Optional[ListNode]:
        def merge(a, b):
            dummy = tail = ListNode()
            while a and b:
                if a.val <= b.val:
                    tail.next, a = a, a.next
                else:
                    tail.next, b = b, b.next
                tail = tail.next
            tail.next = a or b
            return dummy.next

        lists = [x for x in lists if x]
        if not lists:
            return None
        while len(lists) > 1:
            lists = [merge(lists[i], lists[i + 1] if i + 1 < len(lists) else None) for i in range(0, len(lists), 2)]
        return lists[0]
```

## Interview choice
Approach 1 [Likely]; mention Approach 2 as the heap-free alternative with the same bound, and explain why merging one list at a time is O(k·N).
