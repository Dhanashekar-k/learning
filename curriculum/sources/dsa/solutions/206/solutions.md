# 206. Reverse Linked List: solutions

[LeetCode 206](https://leetcode.com/problems/reverse-linked-list/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

LeetCode defines `ListNode` (fields `val`, `next`); the code uses it as given.

## Brute force
**Idea.** Copy the values out and build a reversed list of new nodes.

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def reverseList(self, head: Optional[ListNode]) -> Optional[ListNode]:
        vals = []
        while head:
            vals.append(head.val)
            head = head.next
        new = None
        for v in vals:
            new = ListNode(v, new)
        return new
```

## Approach 1: Iterative, three pointers
**Idea.** Turn each `next` pointer around while walking. Taught on Day 12.

**Why it works.** Invariant: `prev` heads the reversed list of all nodes before `cur`, and `cur` heads the untouched rest. Each step moves one node from the rest to the front of the reversed part; when `cur` is `None`, `prev` heads the whole reversed list [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def reverseList(self, head: Optional[ListNode]) -> Optional[ListNode]:
        prev, cur = None, head
        while cur:
            nxt = cur.next
            cur.next = prev
            prev, cur = cur, nxt
        return prev
```

## Approach 2: Recursive
**Idea.** Reverse the rest of the list, then hang the current node at its end (`head.next.next = head`). Recursion is taught on Day 15.

**Why it works.** By induction, the call on `head.next` returns the reversed rest, whose last node is `head.next`; pointing it back at `head` and cutting `head.next` appends `head` at the end [Certain].

**Complexity.** Time O(n), space O(n) for the call stack [Certain]. With 5000 nodes the depth exceeds Python's default limit of 1000, so the code raises it; prefer Approach 1 in Python.

```python
import sys

class Solution:
    def reverseList(self, head: Optional[ListNode]) -> Optional[ListNode]:
        sys.setrecursionlimit(10000)

        def rev(node):
            if node is None or node.next is None:
                return node
            new_head = rev(node.next)
            node.next.next = node
            node.next = None
            return new_head

        return rev(head)
```

## Interview choice
Approach 1 [Likely]: O(1) space and the canonical pointer exercise. Give Approach 2 if asked for recursion, and mention the recursion depth in Python.
