# 138. Copy List with Random Pointer: solutions

[LeetCode 138](https://leetcode.com/problems/copy-list-with-random-pointer/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

LeetCode defines `Node(x, next=None, random=None)`; the code uses it as given.

## Brute force
**Idea.** Copy nodes in order; locate each random target's index by walking, then link copies by index.

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def copyRandomList(self, head: 'Optional[Node]') -> 'Optional[Node]':
        olds = []
        cur = head
        while cur:
            olds.append(cur)
            cur = cur.next
        news = [Node(o.val) for o in olds]
        for i, o in enumerate(olds):
            if i + 1 < len(news):
                news[i].next = news[i + 1]
            if o.random is not None:
                j = next(k for k, x in enumerate(olds) if x is o.random)
                news[i].random = news[j]
        return news[0] if news else None
```

## Approach 1: Map from original node to copy
**Idea.** First create every copy in a dict keyed by the original node; then wire `next` and `random` through the dict. Hash maps are taught on Day 3, lists on Day 12.

**Why it works.** After the first pass every original node has exactly one copy. Wiring each copy's pointers to the copies of the original's targets reproduces the structure, and no copy points to an original node [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def copyRandomList(self, head: 'Optional[Node]') -> 'Optional[Node]':
        copy = {None: None}
        cur = head
        while cur:
            copy[cur] = Node(cur.val)
            cur = cur.next
        cur = head
        while cur:
            copy[cur].next = copy[cur.next]
            copy[cur].random = copy[cur.random]
            cur = cur.next
        return copy[head]
```

## Approach 2: Interleave copies, then split (O(1) extra space)
**Idea.** Insert each copy right after its original (A → A' → B → B' ...), so the copy of `x` is `x.next`; set `random` with `x.next.random = x.random.next`; finally unweave the two lists.

**Why it works.** While interleaved, the copy of any node x is x.next, which replaces the dict lookup. The split restores the original list exactly and links the copies to each other [Certain].

**Complexity.** Time O(n), extra space O(1) beyond the output [Certain].

```python
class Solution:
    def copyRandomList(self, head: 'Optional[Node]') -> 'Optional[Node]':
        if not head:
            return None
        cur = head
        while cur:
            cur.next = Node(cur.val, cur.next)
            cur = cur.next.next
        cur = head
        while cur:
            if cur.random:
                cur.next.random = cur.random.next
            cur = cur.next.next
        new_head = head.next
        cur = head
        while cur:
            cp = cur.next
            cur.next = cp.next
            cp.next = cp.next.next if cp.next else None
            cur = cur.next
        return new_head
```

## Interview choice
Approach 1 [Likely]: short and obviously correct. Expect the follow-up "without the hash map": Approach 2, and mention that it temporarily modifies the input but restores it.
