# 460. LFU Cache: solutions

[LeetCode 460](https://leetcode.com/problems/lfu-cache/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Track frequency and last use; scan for the victim.

**Complexity.** Time O(1) per get and O(capacity) per put, space O(capacity) [Certain].

```python
class LFUCache:
    def __init__(self, capacity: int):
        self.cap = capacity
        self.data = {}            # key -> [value, freq, last_used]
        self.clock = 0

    def get(self, key: int) -> int:
        if key not in self.data:
            return -1
        self.clock += 1
        e = self.data[key]
        e[1] += 1
        e[2] = self.clock
        return e[0]

    def put(self, key: int, value: int) -> None:
        self.clock += 1
        if key in self.data:
            e = self.data[key]
            e[0] = value
            e[1] += 1
            e[2] = self.clock
            return
        if len(self.data) == self.cap:
            victim = min(self.data, key=lambda k: (self.data[k][1], self.data[k][2]))
            del self.data[victim]
        self.data[key] = [value, 1, self.clock]
```

## Approach 1: Frequency groups of ordered dicts and a tracked minimum
**Idea.** Keys grouped by frequency, each group in recency order. Hash-map composition is taught on Day 45.

**Why it works.** Invariant: groups[f] holds exactly the keys with frequency f, oldest use first, and min_f is the smallest non-empty f. A use moves one key from f to f + 1 at the newest end; min_f changes only if that key emptied group min_f (then it becomes min_f + 1, which now contains the key). Inserting a new key creates frequency 1, the smallest possible. So eviction from groups[min_f]'s oldest end removes the least frequent, least recent key [Certain].

**Complexity.** Time O(1) average per call, space O(capacity) [Certain].

```python
from collections import OrderedDict, defaultdict

class LFUCache:
    def __init__(self, capacity: int):
        self.cap = capacity
        self.val = {}
        self.freq = {}
        self.groups = defaultdict(OrderedDict)
        self.min_f = 0

    def _touch(self, key):
        f = self.freq[key]
        del self.groups[f][key]
        if not self.groups[f]:
            del self.groups[f]
            if self.min_f == f:
                self.min_f = f + 1
        self.freq[key] = f + 1
        self.groups[f + 1][key] = None

    def get(self, key: int) -> int:
        if key not in self.val:
            return -1
        self._touch(key)
        return self.val[key]

    def put(self, key: int, value: int) -> None:
        if key in self.val:
            self.val[key] = value
            self._touch(key)
            return
        if len(self.val) == self.cap:
            old, _ = self.groups[self.min_f].popitem(last=False)
            if not self.groups[self.min_f]:
                del self.groups[self.min_f]
            del self.val[old]
            del self.freq[old]
        self.val[key] = value
        self.freq[key] = 1
        self.groups[1][key] = None
        self.min_f = 1
```

## Interview choice
Approach 1 [Likely]; explain the min_f update rule, which is the part people get wrong.
