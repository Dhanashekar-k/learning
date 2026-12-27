# Sort a Linked List of 0's 1's and 2's: solutions

[Sort a Linked List of 0s, 1s and 2s (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/given-a-linked-list-of-0s-1s-and-2s-sort-it/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

The checker compares the values of the returned list.

## Brute force
**Idea.** Copy, sort, rebuild.

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
class Solution:
    def segregate(self, head: Optional[ListNode]) -> Optional[ListNode]:
        vals = []
        while head:
            vals.append(head.val)
            head = head.next
        dummy = cur = ListNode(0)
        for v in sorted(vals):
            cur.next = ListNode(v)
            cur = cur.next
        return dummy.next
```

## Approach 1: Three chains
**Idea.** Distribute nodes by value, then join.

**Why it works.** Each chain keeps its nodes; joining 0s, 1s and 2s in that order is sorted, and the final None prevents a stale link [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def segregate(self, head: Optional[ListNode]) -> Optional[ListNode]:
        dummies = [ListNode(0) for _ in range(3)]
        tails = dummies[:]
        cur = head
        while cur:
            tails[cur.val].next = cur
            tails[cur.val] = cur
            cur = cur.next
        out = ListNode(0)
        t = out
        for d, tail in zip(dummies, tails):
            if d.next:
                t.next = d.next
                t = tail
        t.next = None
        return out.next
```

## Interview choice
Approach 1 [Likely]; counting and overwriting values is simpler if rewriting values is allowed.
