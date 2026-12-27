# Find Pairs with Given Sum in Doubly Linked List: solutions

[Find pairs with given sum in doubly linked list (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/find-pairs-with-given-sum-in-doubly-linked-list/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

The checker builds a doubly linked list.

## Brute force
**Idea.** Every pair.

**Complexity.** Time O(n^2), space O(1) besides the output [Certain].

```python
class Solution:
    def findPairsWithGivenSum(self, target: int, head: "Node") -> List[List[int]]:
        vals = []
        while head:
            vals.append(head.data)
            head = head.next
        return [[a, b] for i, a in enumerate(vals) for b in vals[i + 1:] if a + b == target]
```

## Approach 1: Two pointers from both ends
**Idea.** Use prev pointers to walk inward from the tail. Taught on Day 4.

**Why it works.** In a sorted list, if left + right < target then left pairs with nothing at or before right, so it can be dropped; symmetrically for a large sum. Each pair is found when both its nodes are the pointers [Certain].

**Complexity.** Time O(n), space O(1) besides the output [Certain].

```python
class Solution:
    def findPairsWithGivenSum(self, target: int, head: "Node") -> List[List[int]]:
        left = right = head
        while right and right.next:
            right = right.next
        out = []
        while left and right and left is not right and left.prev is not right:
            s = left.data + right.data
            if s == target:
                out.append([left.data, right.data])
                left, right = left.next, right.prev
            elif s < target:
                left = left.next
            else:
                right = right.prev
        return out
```

## Interview choice
Approach 1 [Likely].
