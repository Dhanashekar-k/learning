# 78. Subsets: solutions

[LeetCode 78](https://leetcode.com/problems/subsets/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Outputs may be in any order; the checker compares them as collections of sets.

## Brute force
**Idea.** Every number from 0 to 2^n − 1 is a subset written in binary.

**Complexity.** Time O(n·2^n), space O(n·2^n) for the output [Certain].

```python
class Solution:
    def subsets(self, nums: List[int]) -> List[List[int]]:
        n = len(nums)
        return [[nums[i] for i in range(n) if mask >> i & 1] for mask in range(1 << n)]
```

## Approach 1: Backtracking, take or skip each element
**Idea.** A binary decision tree over the elements; each leaf is a subset. Taught on Day 19.

**Why it works.** Each root-to-leaf path makes one choice per element, so every subset corresponds to exactly one leaf [Certain].

**Complexity.** Time O(n·2^n), space O(n) besides the output [Certain].

```python
class Solution:
    def subsets(self, nums: List[int]) -> List[List[int]]:
        out, path = [], []

        def go(i):
            if i == len(nums):
                out.append(path[:])
                return
            path.append(nums[i])
            go(i + 1)
            path.pop()
            go(i + 1)

        go(0)
        return out
```

## Approach 2: Iterative doubling
**Idea.** Start with `[[]]`; for each element, add a copy of every existing subset with the element appended.

**Why it works.** Invariant: after processing the first i elements, the list holds exactly the 2^i subsets of them; each subset of i + 1 elements either lacks the new element (already present) or has it (one of the new copies) [Certain].

**Complexity.** Time O(n·2^n), space O(n·2^n) [Certain].

```python
class Solution:
    def subsets(self, nums: List[int]) -> List[List[int]]:
        out = [[]]
        for x in nums:
            out += [s + [x] for s in out]
        return out
```

## Interview choice
Approach 1 [Likely]: it is the template that Subsets II, Combination Sum and Permutations modify.
