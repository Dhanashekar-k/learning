# 1010. Pairs of Songs With Total Durations Divisible by 60: solutions

[LeetCode 1010](https://leetcode.com/problems/pairs-of-songs-with-total-durations-divisible-by-60/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every pair.

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def numPairsDivisibleBy60(self, time: List[int]) -> int:
        n = len(time)
        return sum(1 for i in range(n) for j in range(i + 1, n) if (time[i] + time[j]) % 60 == 0)
```

## Approach 1: Count remainders
**Idea.** Pair each song with earlier songs of the complementary remainder.

**Why it works.** (a + b) % 60 == 0 exactly when b % 60 == (60 − a % 60) % 60; adding the count before incrementing counts each pair once, at its later song [Certain].

**Complexity.** Time O(n), space O(1) (60 counters) [Certain].

```python
class Solution:
    def numPairsDivisibleBy60(self, time: List[int]) -> int:
        cnt = [0] * 60
        total = 0
        for t in time:
            r = t % 60
            total += cnt[(60 - r) % 60]
            cnt[r] += 1
        return total
```

## Interview choice
Approach 1 [Likely]; mention the remainder-0 and remainder-30 cases.
