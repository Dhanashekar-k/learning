# Delete all occurrences of a key in DLL: solutions

[Delete all occurrences of a given key in a doubly linked list (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/delete-all-occurrences-of-a-given-key-in-a-doubly-linked-list/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

The checker verifies every prev link of the result.

## Brute force
**Idea.** Filter and rebuild.

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def deleteAllOccurOfX(self, head: "Node", x: int) -> "Node":
        vals = []
        while head:
            if head.data != x:
                vals.append(head.data)
            head = head.next
        new_head = prev = None
        for v in vals:
            node = Node(v, None, prev)
            if prev:
                prev.next = node
            else:
                new_head = node
            prev = node
        return new_head
```

## Approach 1: Unlink matches in one pass
**Idea.** Join the neighbours of each match. Taught on Day 12.

**Why it works.** Each unlink keeps the remaining nodes connected in order in both directions, and the head moves forward past deleted leading nodes [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def deleteAllOccurOfX(self, head: "Node", x: int) -> "Node":
        cur = head
        while cur:
            nxt = cur.next
            if cur.data == x:
                if cur.prev:
                    cur.prev.next = cur.next
                else:
                    head = cur.next
                if cur.next:
                    cur.next.prev = cur.prev
                cur.prev = cur.next = None
            cur = nxt
        return head
```

## Interview choice
Approach 1 [Likely].
