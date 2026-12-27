# Power Set: solutions

[Power Set (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/power-set?category=implementation-problems&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

Subsets and their order may vary; the checker compares sorted subsets.

## Brute force
**Idea.** Bitmask enumeration.

**Complexity.** Time O(n · 2^n), space O(n · 2^n) [Certain].

```python
class Solution:
    def powerSet(self, nums: List[int]) -> List[List[int]]:
        n = len(nums)
        return [[nums[i] for i in range(n) if mask >> i & 1] for mask in range(1 << n)]
```

## Approach 1: Take-or-skip recursion
**Idea.** Binary decision per element. Recursion is taught on Day 15.

**Why it works.** Each root-to-leaf path in the decision tree fixes the membership of every element, so the 2^n leaves correspond one-to-one to subsets [Certain].

**Complexity.** Time O(n · 2^n), space O(n) recursion plus the output [Certain].

```python
class Solution:
    def powerSet(self, nums: List[int]) -> List[List[int]]:
        out, cur = [], []

        def go(i):
            if i == len(nums):
                out.append(cur[:])
                return
            go(i + 1)
            cur.append(nums[i])
            go(i + 1)
            cur.pop()

        go(0)
        return out
```

## Interview choice
Approach 1 [Likely]; mention the bitmask version.
