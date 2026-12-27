# 763. Partition Labels: solutions

[LeetCode 763](https://leetcode.com/problems/partition-labels/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** A cut after i is valid exactly when no letter appears on both sides; test every position independently and cut at all valid ones.

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def partitionLabels(self, s: str) -> List[int]:
        cuts = [i for i in range(len(s) - 1) if not set(s[:i + 1]) & set(s[i + 1:])]
        out, start = [], 0
        for i in cuts + [len(s) - 1]:
            out.append(i - start + 1)
            start = i + 1
        return out
```

## Approach 1: Last occurrence and a running end
**Idea.** Extend the current part to the farthest last occurrence of its letters; close it when the scan reaches that point. Greedy is taught on Day 32.

**Why it works.** A cut after i is valid exactly when every letter in s[start..i] has its last occurrence ≤ i, that is, when i equals the running maximum. Cutting at every valid point gives the most parts, and the cuts made are the same in any valid split with more parts [Certain].

**Complexity.** Time O(n), space O(1) (26 letters) [Certain].

```python
class Solution:
    def partitionLabels(self, s: str) -> List[int]:
        last = {c: i for i, c in enumerate(s)}
        out, start, end = [], 0, 0
        for i, c in enumerate(s):
            if last[c] > end:
                end = last[c]
            if i == end:
                out.append(i - start + 1)
                start = i + 1
        return out
```

## Approach 2: Merge letter intervals
**Idea.** Each letter covers [first, last]; merge overlapping intervals in order of first occurrence; the merged intervals are the parts. Interval merging is taught on Day 13.

**Why it works.** Letters whose intervals overlap must share a part, and merged intervals that do not overlap can be separated; the merged intervals are therefore the finest valid split [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def partitionLabels(self, s: str) -> List[int]:
        first, last = {}, {}
        for i, c in enumerate(s):
            first.setdefault(c, i)
            last[c] = i
        out = []
        cur_lo = cur_hi = None
        for c in sorted(first, key=first.get):
            lo, hi = first[c], last[c]
            if cur_hi is None or lo > cur_hi:
                if cur_hi is not None:
                    out.append(cur_hi - cur_lo + 1)
                cur_lo, cur_hi = lo, hi
            else:
                cur_hi = max(cur_hi, hi)
        out.append(cur_hi - cur_lo + 1)
        return out
```

## Interview choice
Approach 1 [Likely]; mention that it is interval merging in disguise.
