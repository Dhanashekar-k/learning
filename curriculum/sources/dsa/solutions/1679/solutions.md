# 1679. Max Number of K-Sum Pairs: solutions

[LeetCode 1679](https://leetcode.com/problems/max-number-of-k-sum-pairs/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Try every pairing: the first remaining element is either left unpaired or paired with any later element that completes k; recurse on the rest and keep the best. (The loop's repeated-scan version, which removes any matching pair greedily, is O(n^2) per pass and also correct, but only because of the value-class argument below; this exhaustive version assumes nothing, which makes it the safer test oracle.)

**Complexity.** Time exponential (on the order of (n − 1)·(n − 3)·... pairings), space O(n) recursion depth [Certain].

```python
class Solution:
    def maxOperations(self, nums: List[int], k: int) -> int:
        def best(a):
            if len(a) < 2:
                return 0
            first, rest = a[0], a[1:]
            res = best(rest)                          # leave the first element unpaired
            for j, y in enumerate(rest):
                if first + y == k:
                    res = max(res, 1 + best(rest[:j] + rest[j + 1:]))
            return res

        return best(list(nums))
```

## Approach 1: One pass with a map of unpaired counts
**Idea.** Each new number pairs with an unpaired partner if one exists, otherwise waits in the map. Complement lookup is taught on Day 3.

**Why it works.** Invariant: the map counts the numbers seen so far that are still unpaired. Within each class {x, k − x}, this pairs greedily and leaves only copies of one side unpaired, so it forms min(count(x), count(k − x)) pairs (or ⌊count(x)/2⌋ when 2x = k), which is the maximum possible [Certain].

**Complexity.** Time O(n) on average, space O(n) [Certain].

```python
class Solution:
    def maxOperations(self, nums: List[int], k: int) -> int:
        unpaired = {}
        ops = 0
        for x in nums:
            y = k - x
            if unpaired.get(y, 0) > 0:
                unpaired[y] -= 1
                ops += 1
            else:
                unpaired[x] = unpaired.get(x, 0) + 1
        return ops
```

## Approach 2: Count first, then add up per value class
**Idea.** Count all values; for each x < k − x add `min(cnt[x], cnt[k − x])`, and for x = k − x add `cnt[x] // 2`.

**Why it works.** Classes {x, k − x} are disjoint and pairs never cross classes, so the maximum is the sum of each class's maximum, which is the formula above [Certain].

**Complexity.** Time O(n) on average, space O(n) [Certain].

```python
from collections import Counter

class Solution:
    def maxOperations(self, nums: List[int], k: int) -> int:
        cnt = Counter(nums)
        ops = 0
        for x, c in cnt.items():
            y = k - x
            if x < y:
                ops += min(c, cnt.get(y, 0))
            elif x == y:
                ops += c // 2
        return ops
```

## Approach 3: Sort, then converging pointers
**Idea.** Sort; if the end pair sums to k, use both; if smaller, move left up; if larger, move right down. Two pointers are taught on Day 4.

**Why it works.** The Two Sum II discard argument: a too-small sum means the left element pairs with nothing remaining, a too-large sum means the same for the right element; using a matching end pair never blocks a better pairing because both elements belong to the same value class [Certain].

**Complexity.** Time O(n log n), space O(n) for the sorted copy [Certain].

```python
class Solution:
    def maxOperations(self, nums: List[int], k: int) -> int:
        a = sorted(nums)
        lo, hi = 0, len(a) - 1
        ops = 0
        while lo < hi:
            s = a[lo] + a[hi]
            if s == k:
                ops += 1
                lo += 1
                hi -= 1
            elif s < k:
                lo += 1
            else:
                hi -= 1
        return ops
```

## Interview choice
Approach 1 [Likely]: linear and the same shape as Two Sum. Mention Approach 3 when memory is tight, and justify greedy pairing with the value-class argument; that justification is what a cold problem tests.
