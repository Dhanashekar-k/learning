# 146. LRU Cache: solutions

[LeetCode 146](https://leetcode.com/problems/lru-cache/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** A list of pairs ordered by recency; move on access.

**Complexity.** Time O(capacity) per call, space O(capacity) [Certain].

```python
class LRUCache:
    def __init__(self, capacity: int):
        self.cap = capacity
        self.items = []                       # least recent first

    def get(self, key: int) -> int:
        for i, (k, v) in enumerate(self.items):
            if k == key:
                self.items.append(self.items.pop(i))
                return v
        return -1

    def put(self, key: int, value: int) -> None:
        for i, (k, _) in enumerate(self.items):
            if k == key:
                self.items.pop(i)
                break
        self.items.append((key, value))
        if len(self.items) > self.cap:
            self.items.pop(0)
```

## Approach 1: Hash map plus doubly linked list
**Idea.** The map finds nodes; the list keeps recency order with O(1) unlink and append. Taught on Days 3 and 12.

**Why it works.** Invariant: the list holds exactly the cached keys from least to most recent, and the map points to each key's node. Each operation preserves this with a constant number of pointer changes [Certain].

**Complexity.** Time O(1) per call, space O(capacity) [Certain].

```python
class LRUCache:
    class Node:
        __slots__ = ("key", "val", "prev", "next")

        def __init__(self, key=0, val=0):
            self.key, self.val = key, val
            self.prev = self.next = None

    def __init__(self, capacity: int):
        self.cap, self.map = capacity, {}
        self.head, self.tail = self.Node(), self.Node()
        self.head.next, self.tail.prev = self.tail, self.head

    def _unlink(self, node):
        node.prev.next, node.next.prev = node.next, node.prev

    def _append(self, node):
        node.prev, node.next = self.tail.prev, self.tail
        self.tail.prev.next = node
        self.tail.prev = node

    def get(self, key: int) -> int:
        node = self.map.get(key)
        if node is None:
            return -1
        self._unlink(node)
        self._append(node)
        return node.val

    def put(self, key: int, value: int) -> None:
        node = self.map.get(key)
        if node:
            node.val = value
            self._unlink(node)
            self._append(node)
            return
        node = self.Node(key, value)
        self.map[key] = node
        self._append(node)
        if len(self.map) > self.cap:
            lru = self.head.next
            self._unlink(lru)
            del self.map[lru.key]
```

## Approach 2: OrderedDict
**Idea.** Python's `OrderedDict` is a hash map with a linked list inside; `move_to_end` and `popitem(last=False)` are O(1).

**Why it works.** Same structure as Approach 1, provided by the library [Certain].

**Complexity.** Time O(1) per call, space O(capacity) [Certain]. Fine in practice; in an interview, be ready to write Approach 1.

```python
from collections import OrderedDict

class LRUCache:
    def __init__(self, capacity: int):
        self.cap = capacity
        self.d = OrderedDict()

    def get(self, key: int) -> int:
        if key not in self.d:
            return -1
        self.d.move_to_end(key)
        return self.d[key]

    def put(self, key: int, value: int) -> None:
        if key in self.d:
            self.d.move_to_end(key)
        self.d[key] = value
        if len(self.d) > self.cap:
            self.d.popitem(last=False)
```

## Interview choice
Approach 1 [Likely]; mention Approach 2 and ask whether library use is allowed.
