# Traversal in Linked List: solutions

[Traversal in Linked List (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/linkedlist-traversal/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

The checker builds lists from Python lists and compares the values of the returned list.

## Brute force
**Idea.** Copy the values into a Python list, edit the list, build new nodes.

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def traverse(self, head: Optional[ListNode]) -> List[int]:
        if head is None:
            return []
        return [head.val] + self.traverse(head.next)
```

## Approach 1: Iterative walk
**Idea.** Follow next pointers. Taught on Day 12.

**Why it works.** Each node is visited once in order; the loop stops at None [Certain].

**Complexity.** Time O(n), space O(1) besides the output [Certain].

```python
class Solution:
    def traverse(self, head: Optional[ListNode]) -> List[int]:
        out, cur = [], head
        while cur:
            out.append(cur.val)
            cur = cur.next
        return out
```

## Interview choice
Approach 1 [Likely]; draw the pointers before and after.
