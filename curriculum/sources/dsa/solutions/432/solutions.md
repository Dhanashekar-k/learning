# 432. All O`one Data Structure: solutions

[LeetCode 432](https://leetcode.com/problems/all-oone-data-structure/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

When several keys tie, any of them is accepted; the checker validates answers against the current counts.

## Brute force
**Idea.** A dict of counts, scanned for queries.

**Complexity.** Time O(1) per inc or dec and O(n) per query, space O(n) [Certain].

```python
class AllOne:
    def __init__(self):
        self.cnt = {}

    def inc(self, key: str) -> None:
        self.cnt[key] = self.cnt.get(key, 0) + 1

    def dec(self, key: str) -> None:
        self.cnt[key] -= 1
        if self.cnt[key] == 0:
            del self.cnt[key]

    def getMaxKey(self) -> str:
        return max(self.cnt, key=self.cnt.get) if self.cnt else ""

    def getMinKey(self) -> str:
        return min(self.cnt, key=self.cnt.get) if self.cnt else ""
```

## Approach 1: Doubly linked list of count buckets
**Idea.** Buckets of keys with equal counts, linked in increasing count. Linked lists are taught on Day 12, structure composition on Day 45.

**Why it works.** Invariant: the list holds one non-empty bucket per distinct count, in strictly increasing order, and where[key] is the bucket holding key. inc moves a key to the bucket with count + 1, which is either the next bucket or a new one inserted right after; dec symmetrically. Both keep the order without scanning, so the ends give min and max [Certain].

**Complexity.** Time O(1) average per call, space O(n) [Certain].

```python
class _Bucket:
    __slots__ = ("count", "keys", "prev", "next")

    def __init__(self, count):
        self.count = count
        self.keys = set()
        self.prev = self.next = None


class AllOne:
    def __init__(self):
        self.head = _Bucket(0)
        self.tail = _Bucket(float("inf"))
        self.head.next, self.tail.prev = self.tail, self.head
        self.where = {}

    def _insert_after(self, node, count):
        b = _Bucket(count)
        b.prev, b.next = node, node.next
        node.next.prev = b
        node.next = b
        return b

    def _remove(self, b):
        b.prev.next, b.next.prev = b.next, b.prev

    def inc(self, key: str) -> None:
        cur = self.where.get(key, self.head)
        nxt = cur.next
        if nxt.count != cur.count + 1:
            nxt = self._insert_after(cur, cur.count + 1)
        nxt.keys.add(key)
        self.where[key] = nxt
        if cur is not self.head:
            cur.keys.discard(key)
            if not cur.keys:
                self._remove(cur)

    def dec(self, key: str) -> None:
        cur = self.where[key]
        if cur.count == 1:
            del self.where[key]
        else:
            prv = cur.prev
            if prv.count != cur.count - 1:
                prv = self._insert_after(cur.prev, cur.count - 1)
            prv.keys.add(key)
            self.where[key] = prv
        cur.keys.discard(key)
        if not cur.keys:
            self._remove(cur)

    def getMaxKey(self) -> str:
        return next(iter(self.tail.prev.keys)) if self.tail.prev is not self.head else ""

    def getMinKey(self) -> str:
        return next(iter(self.head.next.keys)) if self.head.next is not self.tail else ""
```

## Interview choice
Approach 1 [Likely]; draw the bucket list before coding.
