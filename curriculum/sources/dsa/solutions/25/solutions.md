# 25. Reverse Nodes in k-Group: solutions

[LeetCode 25](https://leetcode.com/problems/reverse-nodes-in-k-group/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Every solution below relinks the original nodes; the checker verifies that no node is created and no value is changed.

## Brute force
**Idea.** Put the nodes in an array, reverse each full block of k in the array, then relink.

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def reverseKGroup(self, head: Optional[ListNode], k: int) -> Optional[ListNode]:
        nodes = []
        while head:
            nodes.append(head)
            head = head.next
        for i in range(0, len(nodes) - k + 1, k):
            nodes[i:i + k] = nodes[i:i + k][::-1]
        for a, b in zip(nodes, nodes[1:]):
            a.next = b
        nodes[-1].next = None
        return nodes[0]
```

## Approach 1: Iterative in-place block reversal
**Idea.** For each full block, reverse its links so the block's first node points at the node after the block, then hook the block in after `prev`. Reversal is taught on Day 12.

**Why it works.** Invariant: everything from `dummy` to `prev` is finished and `prev.next` is the first unprocessed node. Reversing a block with `cur.next` initialised to the successor leaves the old first node pointing at the successor; linking `prev` to the old k-th node and moving `prev` to the old first node restores the invariant. A block shorter than k is detected by the look-ahead before any link changes [Certain].

**Complexity.** Time O(n) (each node is visited twice: look-ahead and reversal), space O(1) [Certain].

```python
class Solution:
    def reverseKGroup(self, head: Optional[ListNode], k: int) -> Optional[ListNode]:
        dummy = ListNode(0, head)
        prev = dummy
        while True:
            kth = prev
            for _ in range(k):
                kth = kth.next
                if kth is None:
                    return dummy.next
            nxt = kth.next
            cur, back = prev.next, nxt
            for _ in range(k):
                cur.next, back, cur = back, cur, cur.next
            first = prev.next
            prev.next = kth
            prev = first
```

## Approach 2: Recursive
**Idea.** If at least k nodes remain, reverse the first k, and attach the result of recursing on the rest to the old first node. Recursion is taught on Day 15.

**Why it works.** By induction on the number of full blocks: the recursive call returns the correctly processed remainder, and the first block's old head becomes its tail, pointing at that remainder [Certain].

**Complexity.** Time O(n), space O(n/k) call stack (at most 5000 frames when k = 1, beyond Python's default limit of 1000; LeetCode's limit is [Unclear]) [Certain].

```python
class Solution:
    def reverseKGroup(self, head: Optional[ListNode], k: int) -> Optional[ListNode]:
        node, count = head, 0
        while node and count < k:
            node = node.next
            count += 1
        if count < k:
            return head
        rest = self.reverseKGroup(node, k)
        cur, back = head, rest
        for _ in range(k):
            cur.next, back, cur = back, cur, cur.next
        return back
```

## Approach 3: Stack of k nodes
**Idea.** Push k nodes on a stack; if the stack is full, pop them to relink in reverse order; if the list ran out first, link the remaining nodes in their original order. Stacks are taught on Day 8.

**Why it works.** Popping a full stack yields the block in reverse; the tail of the rebuilt list is then linked to the next block's first node [Certain].

**Complexity.** Time O(n), space O(k) [Certain].

```python
class Solution:
    def reverseKGroup(self, head: Optional[ListNode], k: int) -> Optional[ListNode]:
        dummy = ListNode()
        tail, cur = dummy, head
        while True:
            stack, probe = [], cur
            while probe and len(stack) < k:
                stack.append(probe)
                probe = probe.next
            if len(stack) < k:
                tail.next = cur
                return dummy.next
            while stack:
                tail.next = stack.pop()
                tail = tail.next
            tail.next = None
            cur = probe
```

## Interview choice
Approach 1 [Likely], because the follow-up asks for O(1) memory. Draw the block before coding; the three pointers (`prev`, `kth`, `nxt`) are the whole solution.
