# 380. Insert Delete GetRandom O(1): solutions

[LeetCode 380](https://leetcode.com/problems/insert-delete-getrandom-o1/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

`getRandom` is random, so the checker accepts any element present at that moment, and separately draws 20000 samples from a 6-element set (built with inserts and removals) to confirm each element appears between 13% and 20% of the time (expected 16.7%).

## Brute force
**Idea.** A plain list.

**Complexity.** Time O(n) insert and remove, O(1) getRandom; space O(n) [Certain].

```python
import random

class RandomizedSet:
    def __init__(self):
        self.vals = []

    def insert(self, val: int) -> bool:
        if val in self.vals:
            return False
        self.vals.append(val)
        return True

    def remove(self, val: int) -> bool:
        if val not in self.vals:
            return False
        self.vals.remove(val)
        return True

    def getRandom(self) -> int:
        return random.choice(self.vals)
```

## Approach 1: Array plus index map, swap with last on removal
**Idea.** The array supports uniform random picks; the map gives each value's index; removal fills the hole with the last element. Hash maps are taught on Day 3.

**Why it works.** Invariant: `arr` holds exactly the current elements and `pos[v]` is v's index in `arr`. Moving the last element into the hole and popping the end keeps both true in O(1). Uniformity follows because every element occupies exactly one array slot [Certain].

**Complexity.** Time O(1) average per operation, space O(n) [Certain].

```python
import random

class RandomizedSet:
    def __init__(self):
        self.arr, self.pos = [], {}

    def insert(self, val: int) -> bool:
        if val in self.pos:
            return False
        self.pos[val] = len(self.arr)
        self.arr.append(val)
        return True

    def remove(self, val: int) -> bool:
        i = self.pos.get(val)
        if i is None:
            return False
        last = self.arr[-1]
        self.arr[i] = last
        self.pos[last] = i
        self.arr.pop()
        del self.pos[val]
        return True

    def getRandom(self) -> int:
        return random.choice(self.arr)
```

## Interview choice
Approach 1 [Likely]. The follow-up (duplicates allowed, LeetCode 381) stores a set of indices per value.
