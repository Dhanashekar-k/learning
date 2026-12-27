# 143. Reorder List: solutions

[LeetCode 143](https://leetcode.com/problems/reorder-list/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

All approaches relink the given nodes and never change their values.

## Brute force
**Idea.** Repeatedly move the current last node to just after the current front node.

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def reorderList(self, head: Optional[ListNode]) -> None:
        front = head
        while front and front.next and front.next.next:
            prev = front
            while prev.next.next:
                prev = prev.next
            last = prev.next
            prev.next = None
            last.next = front.next
            front.next = last
            front = last.next
```

## Approach 1: Array of nodes, two pointers
**Idea.** Store the nodes in a list, then link them from both ends inward. Two pointers are taught on Day 4.

**Why it works.** Alternately taking `nodes[i]` and `nodes[j]` from the outside in produces L0, Ln, L1, Ln−1, ...; the final node is cut with `next = None` [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def reorderList(self, head: Optional[ListNode]) -> None:
        nodes = []
        while head:
            nodes.append(head)
            head = head.next
        i, j = 0, len(nodes) - 1
        while i < j:
            nodes[i].next = nodes[j]
            i += 1
            if i == j:
                break
            nodes[j].next = nodes[i]
            j -= 1
        if nodes:
            nodes[i].next = None
```

## Approach 2: Middle, reverse, merge (O(1) space)
**Idea.** Find the end of the first half with fast/slow pointers, reverse the second half, and interleave the two halves. All three steps are taught on Day 12.

**Why it works.** The first half (rounded up) is L0..Lm in order and the reversed second half is Ln..Lm+1; alternating them, starting with the first half, gives the required order, and the first half's extra node (odd n) ends the list [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def reorderList(self, head: Optional[ListNode]) -> None:
        if not head or not head.next:
            return
        slow = fast = head
        while fast.next and fast.next.next:
            slow = slow.next
            fast = fast.next.next
        prev, cur = None, slow.next
        slow.next = None
        while cur:
            cur.next, prev, cur = prev, cur, cur.next
        first, second = head, prev
        while second:
            f_next, s_next = first.next, second.next
            first.next = second
            second.next = f_next
            first, second = f_next, s_next
```

## Interview choice
Approach 2 [Likely]: it is the expected O(1)-space answer and a compact test of three primitives. Describe Approach 1 first if you need a correct baseline quickly.
