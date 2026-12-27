# Remove duplicates from sorted DLL: solutions

[Remove duplicates from a sorted doubly linked list (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/remove-duplicates-from-a-sorted-doubly-linked-list/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

The checker verifies every prev link of the result.

## Brute force
**Idea.** Keep distinct values in order and rebuild.

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def removeDuplicates(self, head: "Node") -> "Node":
        vals = []
        while head:
            if not vals or vals[-1] != head.data:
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

## Approach 1: Skip adjacent duplicates
**Idea.** Relink past equal neighbours.

**Why it works.** Sortedness makes all copies of a value contiguous, so skipping equal successors of each kept node removes exactly the extra copies [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def removeDuplicates(self, head: "Node") -> "Node":
        cur = head
        while cur and cur.next:
            if cur.next.data == cur.data:
                dup = cur.next
                cur.next = dup.next
                if dup.next:
                    dup.next.prev = cur
                dup.prev = dup.next = None
            else:
                cur = cur.next
        return head
```

## Interview choice
Approach 1 [Likely].
