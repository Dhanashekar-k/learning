# 2780. Minimum Index of a Valid Split: solutions

[LeetCode 2780](https://leetcode.com/problems/minimum-index-of-a-valid-split/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Count both halves for every split.

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
from collections import Counter

class Solution:
    def minimumIndex(self, nums: List[int]) -> int:
        def dominant(part):
            v, c = Counter(part).most_common(1)[0]
            return v if 2 * c > len(part) else None

        for i in range(len(nums) - 1):
            a, b = dominant(nums[:i + 1]), dominant(nums[i + 1:])
            if a is not None and a == b:
                return i
        return -1
```

## Approach 1: Global dominant with a running count
**Idea.** Only the global dominant can work; track its count on the left. Counting is taught on Day 3.

**Why it works.** If x is dominant in both halves, its count exceeds half of each, so it exceeds half of the whole: x is the global dominant d. The split is then valid exactly when d's counts in both halves exceed half their lengths [Certain].

**Complexity.** Time O(n), space O(n) for the counter [Certain].

```python
from collections import Counter

class Solution:
    def minimumIndex(self, nums: List[int]) -> int:
        d, total = Counter(nums).most_common(1)[0]
        n, left = len(nums), 0
        for i in range(n - 1):
            if nums[i] == d:
                left += 1
            if 2 * left > i + 1 and 2 * (total - left) > n - i - 1:
                return i
        return -1
```

## Interview choice
Approach 1 [Likely], with the one-line proof that only the global dominant can work.
