# 1206. Design Skiplist: solutions

[LeetCode 1206](https://leetcode.com/problems/design-skiplist/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Random node heights never change the answers, so the checker compares outputs exactly.

## Brute force
**Idea.** Counter of values.

**Complexity.** Time O(1) per call, space O(n) [Certain].

```python
from collections import Counter

class Skiplist:
    def __init__(self):
        self.c = Counter()

    def search(self, target: int) -> bool:
        return self.c[target] > 0

    def add(self, num: int) -> None:
        self.c[num] += 1

    def erase(self, num: int) -> bool:
        if self.c[num] > 0:
            self.c[num] -= 1
            return True
        return False
```

## Approach 1: Skiplist with random levels
**Idea.** Probabilistic express lanes. Design composition is taught on Day 45.

**Why it works.** Each level is sorted and contains a random half of the level below, so a search inspects O(1) expected nodes per level over O(log n) expected levels; update[] gives the predecessors needed to link and unlink [Certain].

**Complexity.** Time expected O(log n) per call, space expected O(n) [Certain].

```python
import random

class _Node:
    __slots__ = ("val", "nxt")

    def __init__(self, val, level):
        self.val = val
        self.nxt = [None] * level


class Skiplist:
    MAX = 16

    def __init__(self):
        self.head = _Node(-1, self.MAX)
        self.level = 1

    def _path(self, target):
        update = [self.head] * self.MAX
        cur = self.head
        for lv in range(self.level - 1, -1, -1):
            while cur.nxt[lv] and cur.nxt[lv].val < target:
                cur = cur.nxt[lv]
            update[lv] = cur
        return update

    def search(self, target: int) -> bool:
        node = self._path(target)[0].nxt[0]
        return node is not None and node.val == target

    def add(self, num: int) -> None:
        update = self._path(num)
        lv = 1
        while lv < self.MAX and random.random() < 0.5:
            lv += 1
        if lv > self.level:
            self.level = lv
        node = _Node(num, lv)
        for i in range(lv):
            node.nxt[i] = update[i].nxt[i]
            update[i].nxt[i] = node

    def erase(self, num: int) -> bool:
        update = self._path(num)
        node = update[0].nxt[0]
        if node is None or node.val != num:
            return False
        for i in range(len(node.nxt)):
            if update[i].nxt[i] is node:
                update[i].nxt[i] = node.nxt[i]
        while self.level > 1 and self.head.nxt[self.level - 1] is None:
            self.level -= 1
        return True
```

## Interview choice
Approach 1 [Likely].
