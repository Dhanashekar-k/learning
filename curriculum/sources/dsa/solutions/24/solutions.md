# 24. Swap Nodes in Pairs: solutions

[LeetCode 24](https://leetcode.com/problems/swap-nodes-in-pairs/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Every solution relinks the original nodes; the checker verifies that no node is created and no value is changed.

## Brute force
**Idea.** Put the nodes in an array, swap neighbours, relink.

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def swapPairs(self, head: Optional[ListNode]) -> Optional[ListNode]:
        nodes = []
        while head:
            nodes.append(head)
            head = head.next
        for i in range(0, len(nodes) - 1, 2):
            nodes[i], nodes[i + 1] = nodes[i + 1], nodes[i]
        for a, b in zip(nodes, nodes[1:]):
            a.next = b
        if nodes:
            nodes[-1].next = None
        return nodes[0] if nodes else None
```

## Approach 1: Recursive
**Idea.** Swap the first pair and attach the swapped rest. Taught on Day 15.

**Why it works.** By induction on the length: lists of length 0 or 1 are returned as they are; otherwise `b` becomes the head, `a` follows, and `a.next` is the correctly swapped remainder [Certain].

**Complexity.** Time O(n), space O(n) stack (at most 50 frames here) [Certain].

```python
class Solution:
    def swapPairs(self, head: Optional[ListNode]) -> Optional[ListNode]:
        if not head or not head.next:
            return head
        a, b = head, head.next
        a.next = self.swapPairs(b.next)
        b.next = a
        return b
```

## Approach 2: Iterative with a dummy head
**Idea.** Keep `prev`, the node before the next pair; relink the pair and move `prev` two nodes on. Lists are taught on Day 12.

**Why it works.** Invariant: the list from `dummy` to `prev` is finished and `prev.next` starts the unprocessed part. The three assignments turn `prev → a → b → rest` into `prev → b → a → rest`, and `a` becomes the new `prev` [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def swapPairs(self, head: Optional[ListNode]) -> Optional[ListNode]:
        dummy = ListNode(0, head)
        prev = dummy
        while prev.next and prev.next.next:
            a, b = prev.next, prev.next.next
            a.next = b.next
            b.next = a
            prev.next = b
            prev = a
        return dummy.next
```

## Interview choice
Approach 2 [Likely] (O(1) space), after sketching the recursive idea, which states the problem most clearly. It is Reverse Nodes in k-Group with k = 2.
