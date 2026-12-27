# 937. Reorder Data in Log Files: solutions

[LeetCode 937](https://leetcode.com/problems/reorder-data-in-log-files/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Insertion sort with a hand-written "comes before" test.

**Complexity.** Time O(n^2 · L), space O(n) [Certain].

```python
class Solution:
    def reorderLogFiles(self, logs: List[str]) -> List[str]:
        def before(x, y):
            ix, rx = x.split(" ", 1)
            iy, ry = y.split(" ", 1)
            dx, dy = rx[0].isdigit(), ry[0].isdigit()
            if dx or dy:
                return not dx and dy          # letter before digit; digit-logs never move past each other
            return (rx, ix) < (ry, iy)

        out = []
        for log in logs:
            k = len(out)
            while k > 0 and before(log, out[k - 1]):
                k -= 1
            out.insert(k, log)
        return out
```

## Approach 1: Stable sort with a composite key
**Idea.** Letter-logs get `(0, content, identifier)`, digit-logs `(1,)`. Taught on Day 13.

**Why it works.** Tuples compare element by element, so letter-logs come first and are ordered by content then identifier. All digit-logs share one key, and Python's sort is stable, so they keep their input order [Certain].

**Complexity.** Time O(n log n · L), space O(n · L) for the keys [Certain].

```python
class Solution:
    def reorderLogFiles(self, logs: List[str]) -> List[str]:
        def key(log):
            ident, rest = log.split(" ", 1)
            return (0, rest, ident) if rest[0].isalpha() else (1,)

        return sorted(logs, key=key)
```

## Approach 2: Partition, then sort only the letter-logs
**Idea.** Split into letter-logs and digit-logs in one pass; sort the letter-logs by `(content, identifier)` and append the digit-logs unchanged.

**Why it works.** The partition preserves the order of the digit-logs, and the letter-logs' order is fully determined by the key, so stability is not even needed there unless two logs are identical, in which case either order gives the same output [Certain].

**Complexity.** Time O(l log l · L + n), space O(n) [Certain]. It also works in languages whose default sort is not stable.

```python
class Solution:
    def reorderLogFiles(self, logs: List[str]) -> List[str]:
        letters, digits = [], []
        for log in logs:
            ident, rest = log.split(" ", 1)
            (digits if rest[0].isdigit() else letters).append((rest, ident, log))
        letters.sort()
        return [log for _, _, log in letters] + [log for _, _, log in digits]
```

## Interview choice
Approach 1 [Likely] in Python; mention Approach 2 if the interviewer's language lacks a stable sort.
