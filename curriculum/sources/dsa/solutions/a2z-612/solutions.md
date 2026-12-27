# Flattening of LL: solutions

[Flattening a Linked List (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/flattening-a-linked-list/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

The checker builds the structure from a list of sorted lists and reads the result along bottom pointers, checking that every next pointer is cleared.

## Brute force
**Idea.** Collect, sort, rebuild along bottom.

**Complexity.** Time O(N log N), space O(N) [Certain].

```python
class Solution:
    def flatten(self, root: "Node") -> "Node":
        vals = []
        col = root
        while col:
            cur = col
            while cur:
                vals.append(cur.data)
                cur = cur.bottom
            col = col.next
        dummy = Node(0)
        t = dummy
        for v in sorted(vals):
            t.bottom = Node(v)
            t = t.bottom
        return dummy.bottom
```

## Approach 1: Merge vertical lists from the right
**Idea.** Recursive pairwise merge on bottom pointers. Merging sorted lists is taught on Day 12.

**Why it works.** By induction the flattened rest is sorted along bottom; merging two sorted bottom lists with the standard two-pointer merge gives a sorted list containing both [Certain].

**Complexity.** Time O(N · k) in the worst case, space O(k) recursion [Certain].

```python
class Solution:
    def flatten(self, root: "Node") -> "Node":
        def merge(a, b):
            dummy = Node(0)
            t = dummy
            while a and b:
                if a.data <= b.data:
                    t.bottom, a = a, a.bottom
                else:
                    t.bottom, b = b, b.bottom
                t = t.bottom
                t.next = None
            t.bottom = a or b
            while t:
                t.next = None
                t = t.bottom
            return dummy.bottom

        if root is None or root.next is None:
            if root:
                root.next = None
            return root
        rest = self.flatten(root.next)
        root.next = None
        return merge(root, rest)
```

## Approach 2: Heap of current heads
**Idea.** Always take the smallest head among the vertical lists. Heaps are taught on Day 18.

**Why it works.** The heap holds the smallest unused node of every vertical list, so its minimum is the global next value [Certain].

**Complexity.** Time O(N log k), space O(k) [Certain].

```python
import heapq

class Solution:
    def flatten(self, root: "Node") -> "Node":
        heap, k = [], 0
        col = root
        while col:
            heapq.heappush(heap, (col.data, k, col))
            k += 1
            col = col.next
        dummy = Node(0)
        t = dummy
        while heap:
            _, i, node = heapq.heappop(heap)
            t.bottom = node
            t = node
            t.next = None
            if node.bottom:
                heapq.heappush(heap, (node.bottom.data, i, node.bottom))
        t.bottom = None
        return dummy.bottom
```

## Interview choice
Approach 1 is the expected answer; Approach 2 is faster when there are many lists [Likely].
