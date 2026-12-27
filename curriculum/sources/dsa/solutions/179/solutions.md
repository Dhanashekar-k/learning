# 179. Largest Number: solutions

[LeetCode 179](https://leetcode.com/problems/largest-number/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every permutation.

**Complexity.** Time O(n! · n L), space O(n L) [Certain].

```python
from itertools import permutations

class Solution:
    def largestNumber(self, nums: List[int]) -> str:
        best = max("".join(map(str, p)) for p in permutations(nums))
        return best.lstrip("0") or "0"
```

## Approach 1: Sort with the concatenation comparator
**Idea.** a before b when a + b > b + a. Custom sorting is taught on Day 13.

**Why it works.** The relation is transitive (it is equivalent to comparing a / (10^|a| − 1) with b / (10^|b| − 1)), so sorting is well defined; an exchange argument shows any adjacent pair out of this order can be swapped to make the number no smaller [Likely]. The checker compares it with all permutations on small inputs.

**Complexity.** Time O(n log n · L), space O(n L) [Certain].

```python
from functools import cmp_to_key

class Solution:
    def largestNumber(self, nums: List[int]) -> str:
        s = list(map(str, nums))
        s.sort(key=cmp_to_key(lambda a, b: -1 if a + b > b + a else (1 if a + b < b + a else 0)))
        res = "".join(s)
        return "0" if res[0] == "0" else res
```

## Interview choice
Approach 1 [Likely]; justify the comparator with an exchange argument.
