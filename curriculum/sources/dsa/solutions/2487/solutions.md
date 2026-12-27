# 2487. Remove Nodes From Linked List: solutions

[LeetCode 2487](https://leetcode.com/problems/remove-nodes-from-linked-list/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** For each node, look for a larger value to its right.

**Complexity.** Time O(n^2), space O(n) for the list of survivors [Certain].

```python
class Solution:
    def removeNodes(self, head: Optional[ListNode]) -> Optional[ListNode]:
        keep, node = [], head
        while node:
            probe = node.next
            while probe and probe.val <= node.val:
                probe = probe.next
            if probe is None:
                keep.append(node)
            node = node.next
        for a, b in zip(keep, keep[1:]):
            a.next = b
        keep[-1].next = None
        return keep[0]
```

## Approach 1: Monotonic stack
**Idea.** Keep survivors with non-increasing values; a larger node evicts the smaller ones. Taught on Day 9.

**Why it works.** Invariant: after processing a prefix, the stack holds exactly the nodes of that prefix with no strictly greater node later in the prefix, and their values are non-increasing. A new node with value v makes every earlier node with a smaller value non-surviving (they are on top, because values are non-increasing), and does not affect the others. The last node is never removed, so the stack is never empty at the end [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def removeNodes(self, head: Optional[ListNode]) -> Optional[ListNode]:
        stack = []
        while head:
            while stack and stack[-1].val < head.val:
                stack.pop()
            stack.append(head)
            head = head.next
        for a, b in zip(stack, stack[1:]):
            a.next = b
        stack[-1].next = None
        return stack[0]
```

## Approach 2: Reverse, keep a running maximum, reverse back
**Idea.** Reversed, the rule becomes "drop a node smaller than some node before it": keep a running maximum, drop nodes below it, then reverse again. Reversal is taught on Day 12.

**Why it works.** In the reversed list, the nodes before a node are exactly the original nodes after it, so the running maximum is the original suffix maximum [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def removeNodes(self, head: Optional[ListNode]) -> Optional[ListNode]:
        def reverse(node):
            prev = None
            while node:
                node.next, prev, node = prev, node, node.next
            return prev

        head = reverse(head)
        node = head
        while node.next:
            if node.next.val < node.val:
                node.next = node.next.next
            else:
                node = node.next
        return reverse(head)
```

## Why the recursive version is not used
Process the rest of the list first; keep the current node if its value is at least the processed tail's head, which is the tail's maximum [Certain]. Time O(n), but O(n) call stack: 10^5 frames exceed Python's default limit of 1000 [Certain]. Recursion is taught on Day 15. The checker runs this function on small inputs only and does not time it.

```python
def remove_nodes_recursive(head):
    if head is None or head.next is None:
        return head
    rest = remove_nodes_recursive(head.next)
    if head.val < rest.val:
        return rest
    head.next = rest
    return head
```

## Interview choice
Approach 1 [Likely]; then mention Approach 2 if asked for O(1) extra space.
