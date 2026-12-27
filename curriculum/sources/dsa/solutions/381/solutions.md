# 381. Insert Delete GetRandom O(1) - Duplicates allowed: solutions

[LeetCode 381](https://leetcode.com/problems/insert-delete-getrandom-o1-duplicates-allowed/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

getRandom is checked separately: it must return a present value, and 20000 draws must match the multiplicities.

## Brute force
**Idea.** Plain list.

**Complexity.** Time O(n) insert and remove, space O(n) [Certain].

```python
import random

class RandomizedCollection:
    def __init__(self):
        self.vals = []

    def insert(self, val: int) -> bool:
        present = val in self.vals
        self.vals.append(val)
        return not present

    def remove(self, val: int) -> bool:
        if val in self.vals:
            self.vals.remove(val)
            return True
        return False

    def getRandom(self) -> int:
        return random.choice(self.vals)
```

## Approach 1: List plus value-to-index sets
**Idea.** Swap-with-last removal. Design composition is taught on Day 45.

**Why it works.** pos keeps every index of every value, so a copy is found in O(1); moving the last element into the hole keeps the list dense, and random.choice over the list weights values by their counts [Certain].

**Complexity.** Time O(1) average per operation, space O(n) [Certain].

```python
import random
from collections import defaultdict

class RandomizedCollection:
    def __init__(self):
        self.vals = []
        self.pos = defaultdict(set)

    def insert(self, val: int) -> bool:
        self.pos[val].add(len(self.vals))
        self.vals.append(val)
        return len(self.pos[val]) == 1

    def remove(self, val: int) -> bool:
        if not self.pos[val]:
            return False
        i = self.pos[val].pop()
        last = self.vals[-1]
        self.vals[i] = last
        self.pos[last].add(i)
        self.pos[last].discard(len(self.vals) - 1)
        self.vals.pop()
        return True

    def getRandom(self) -> int:
        return random.choice(self.vals)
```

## Interview choice
Approach 1 [Likely].
