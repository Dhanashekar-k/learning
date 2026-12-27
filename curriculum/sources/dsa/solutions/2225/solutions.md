# 2225. Find Players With Zero or One Losses: solutions

[LeetCode 2225](https://leetcode.com/problems/find-players-with-zero-or-one-losses/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** For each player, count losses by scanning every match.

**Complexity.** Time O(p·m + p log p), space O(p) [Certain].

```python
class Solution:
    def findWinners(self, matches: List[List[int]]) -> List[List[int]]:
        players = sorted({p for m in matches for p in m})
        zero, one = [], []
        for p in players:
            lost = sum(1 for _, l in matches if l == p)
            if lost == 0:
                zero.append(p)
            elif lost == 1:
                one.append(p)
        return [zero, one]
```

## Approach 1: Hash map of loss counts
**Idea.** One pass: register every winner with 0 losses and add one for every loser; then filter and sort. Counting is taught on Day 3.

**Why it works.** Invariant: after processing a prefix of the matches, `losses` has a key for every player in that prefix, and its value is that player's losses in the prefix. After all matches the two filters select exactly the required players [Certain].

**Complexity.** Time O(m + p log p), space O(p) [Certain].

```python
class Solution:
    def findWinners(self, matches: List[List[int]]) -> List[List[int]]:
        losses = {}
        for w, l in matches:
            losses.setdefault(w, 0)
            losses[l] = losses.get(l, 0) + 1
        zero = sorted(p for p, c in losses.items() if c == 0)
        one = sorted(p for p, c in losses.items() if c == 1)
        return [zero, one]
```

## Approach 2: Counting array over player ids
**Idea.** Ids are at most 10^5, so use a list indexed by id: −1 for "never played", otherwise the loss count. Walking ids in increasing order produces both lists already sorted.

**Why it works.** Same invariant as Approach 1, with a list instead of a dict; scanning ids upward replaces sorting [Certain].

**Complexity.** Time O(m + U) with U = 10^5, space O(U) [Certain]. No sorting step; it relies on the stated id bound.

```python
class Solution:
    def findWinners(self, matches: List[List[int]]) -> List[List[int]]:
        U = max(max(w, l) for w, l in matches)
        lost = [-1] * (U + 1)
        for w, l in matches:
            if lost[w] == -1:
                lost[w] = 0
            lost[l] = 1 if lost[l] == -1 else lost[l] + 1
        zero = [p for p in range(1, U + 1) if lost[p] == 0]
        one = [p for p in range(1, U + 1) if lost[p] == 1]
        return [zero, one]
```

## Interview choice
Approach 1 [Likely]: general, short, and the one trap (undefeated players) is visible in the `setdefault` line. Mention Approach 2 when the id range is small and you want to skip sorting.
