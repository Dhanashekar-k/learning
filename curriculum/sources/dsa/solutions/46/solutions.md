# 46. Permutations: solutions

[LeetCode 46](https://leetcode.com/problems/permutations/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Outputs may be in any order; the checker compares them as sets of sequences.

## Brute force
**Idea.** Enumerate every sequence of n indices (an n-digit base-n counter) and keep those with distinct indices.

**Complexity.** Time O(n·n^n), space O(n·n!) for the output [Certain].

```python
class Solution:
    def permute(self, nums: List[int]) -> List[List[int]]:
        n, out = len(nums), []
        for code in range(n ** n):
            idx = []
            for _ in range(n):
                code, d = divmod(code, n)
                idx.append(d)
            if len(set(idx)) == n:
                out.append([nums[i] for i in idx])
        return out
```

## Approach 1: Backtracking with a used array
**Idea.** Fill positions left to right with unused elements. Taught on Day 19.

**Why it works.** At depth d the path is a sequence of d distinct elements; each unused element is tried once at the next position, so every permutation is produced exactly once [Certain].

**Complexity.** Time O(n·n!), space O(n) besides the output [Certain].

```python
class Solution:
    def permute(self, nums: List[int]) -> List[List[int]]:
        out, path, used = [], [], [False] * len(nums)

        def go():
            if len(path) == len(nums):
                out.append(path[:])
                return
            for i, x in enumerate(nums):
                if not used[i]:
                    used[i] = True
                    path.append(x)
                    go()
                    path.pop()
                    used[i] = False

        go()
        return out
```

## Approach 2: Backtracking by swapping in place
**Idea.** At position i, swap each of `a[i:]` into position i, recurse on i + 1, swap back.

**Why it works.** Invariant: `a[:i]` is a fixed prefix and `a[i:]` holds exactly the unused elements; swapping each of them into position i tries each once, and swapping back restores the invariant [Certain].

**Complexity.** Time O(n·n!), space O(n) besides the output; no used array [Certain].

```python
class Solution:
    def permute(self, nums: List[int]) -> List[List[int]]:
        a, out = list(nums), []

        def go(i):
            if i == len(a):
                out.append(a[:])
                return
            for j in range(i, len(a)):
                a[i], a[j] = a[j], a[i]
                go(i + 1)
                a[i], a[j] = a[j], a[i]

        go(0)
        return out
```

## Approach 3: Next permutation, repeated
**Idea.** Sort, then repeatedly step to the next permutation in lexicographic order (find the rightmost ascent, swap with the smallest larger element to its right, reverse the suffix) until it wraps around.

**Why it works.** The next-permutation step produces the lexicographic successor; starting from the smallest ordering and stepping n! − 1 times visits every ordering once [Certain].

**Complexity.** Time O(n·n!), space O(1) besides the output; it also handles duplicates without extra work [Certain].

```python
class Solution:
    def permute(self, nums: List[int]) -> List[List[int]]:
        a = sorted(nums)
        out = [a[:]]
        while True:
            i = len(a) - 2
            while i >= 0 and a[i] >= a[i + 1]:
                i -= 1
            if i < 0:
                return out
            j = len(a) - 1
            while a[j] <= a[i]:
                j -= 1
            a[i], a[j] = a[j], a[i]
            a[i + 1:] = reversed(a[i + 1:])
            out.append(a[:])
```

## Interview choice
Approach 1 [Likely]; it extends to Permutations II (sort and skip equal unused siblings). Mention Approach 3 if asked for an iterative, constant-extra-space method.
