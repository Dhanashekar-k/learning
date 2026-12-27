# 1146. Snapshot Array: solutions

[LeetCode 1146](https://leetcode.com/problems/snapshot-array/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** A full copy per snapshot.

**Complexity.** Time O(length) per snap and O(1) per get, space O(length · snaps) [Certain].

```python
class SnapshotArray:
    def __init__(self, length: int):
        self.cur = [0] * length
        self.snaps = []

    def set(self, index: int, val: int) -> None:
        self.cur[index] = val

    def snap(self) -> int:
        self.snaps.append(self.cur[:])
        return len(self.snaps) - 1

    def get(self, index: int, snap_id: int) -> int:
        return self.snaps[snap_id][index]
```

## Approach 1: Per-index change history with binary search
**Idea.** Record (snap id, value) only when an index changes. Binary search is taught on Day 10.

**Why it works.** Invariant: hist[i] lists, in increasing snap id, the value index i had at the end of each snapshot period in which it was set (plus the initial 0). The value at snapshot s is the last entry with id ≤ s [Certain].

**Complexity.** Time O(1) per set and snap, O(log s) per get; space O(length + sets) [Certain].

```python
from bisect import bisect_right

class SnapshotArray:
    def __init__(self, length: int):
        self.ids = [[0] for _ in range(length)]
        self.vals = [[0] for _ in range(length)]
        self.snap_id = 0

    def set(self, index: int, val: int) -> None:
        if self.ids[index][-1] == self.snap_id:
            self.vals[index][-1] = val
        else:
            self.ids[index].append(self.snap_id)
            self.vals[index].append(val)

    def snap(self) -> int:
        self.snap_id += 1
        return self.snap_id - 1

    def get(self, index: int, snap_id: int) -> int:
        i = bisect_right(self.ids[index], snap_id) - 1
        return self.vals[index][i]
```

## Interview choice
Approach 1 [Likely]; explain why only changes need storing.
