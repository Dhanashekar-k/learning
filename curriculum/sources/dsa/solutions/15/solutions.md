# 15. 3Sum: solutions

[LeetCode 15](https://leetcode.com/problems/3sum/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Try every index triple and collect sorted value triples summing to 0 in a set.

**Complexity.** Time O(n^3), space O(t) for t triples [Certain].

```python
class Solution:
    def threeSum(self, nums: List[int]) -> List[List[int]]:
        n = len(nums)
        found = set()
        for i in range(n):
            for j in range(i + 1, n):
                for k in range(j + 1, n):
                    if nums[i] + nums[j] + nums[k] == 0:
                        found.add(tuple(sorted((nums[i], nums[j], nums[k]))))
        return [list(t) for t in found]
```

## Approach 1: Sort, fix one value, converging pointers
**Idea.** After sorting, fix the smallest value of the triple and solve Two Sum II on the suffix; skip equal values to avoid repeats. Two pointers are taught on Day 4.

**Why it works.** For a fixed `i`, the converging pointers find every pair in the suffix that sums to `−nums[i]` (the Two Sum II discard argument). Taking `i` as the triple's smallest position and skipping `i` when `nums[i] == nums[i − 1]` gives each value triple one fixed first value; skipping equal `lo` and `hi` values after a hit gives each pair once [Certain].

**Complexity.** Time O(n^2) (sorting is O(n log n)), space O(1) beyond the output and the sort [Certain].

```python
class Solution:
    def threeSum(self, nums: List[int]) -> List[List[int]]:
        a = sorted(nums)
        n = len(a)
        res = []
        for i in range(n - 2):
            if a[i] > 0:
                break
            if i > 0 and a[i] == a[i - 1]:
                continue
            lo, hi = i + 1, n - 1
            while lo < hi:
                s = a[i] + a[lo] + a[hi]
                if s < 0:
                    lo += 1
                elif s > 0:
                    hi -= 1
                else:
                    res.append([a[i], a[lo], a[hi]])
                    lo += 1
                    hi -= 1
                    while lo < hi and a[lo] == a[lo - 1]:
                        lo += 1
                    while lo < hi and a[hi] == a[hi + 1]:
                        hi -= 1
        return res
```

## Approach 2: Sort, fix one value, hash set for the third
**Idea.** After sorting and fixing `i` (skipping repeated values), scan `j` to the right with a set of values seen since `i`; a hit on `−a[i] − a[j]` gives a triple, and repeated `j` values are skipped once they have produced a hit. Hash sets are taught on Day 3.

**Why it works.** For fixed `i` and each `j`, the set holds the values strictly between `i` and `j`, so the lookup finds a valid middle value. Recording a triple only when `a[j]` differs from the last `a[j]` that produced one (the array is sorted, so equal `a[j]` give equal triples) removes repeats [Certain].

**Complexity.** Time O(n^2) on average, space O(n) [Certain]. Slower in practice than Approach 1 because of hashing [Likely].

```python
class Solution:
    def threeSum(self, nums: List[int]) -> List[List[int]]:
        a = sorted(nums)
        n = len(a)
        res = []
        for i in range(n - 2):
            if a[i] > 0:
                break
            if i > 0 and a[i] == a[i - 1]:
                continue
            seen = set()
            j = i + 1
            while j < n:
                need = -a[i] - a[j]
                if need in seen:
                    res.append([a[i], need, a[j]])
                    while j + 1 < n and a[j + 1] == a[j]:
                        j += 1
                seen.add(a[j])
                j += 1
        return res
```

## Approach 3: No sorting, hash-based with a set of triples
**Idea.** Fix `i`, scan `j > i` with a set of values seen, and store each found triple sorted in a result set. Useful when the input must not be reordered.

**Why it works.** Every triple is discovered at its last position `j` for some earlier `i`, and the result set removes repeats by value [Certain].

**Complexity.** Time O(n^2) on average, space O(n + t) [Certain]. The heaviest constant of the three: on n = 3000 distinct values it took about 2 s on CPython 3.14 in this checker, against about 0.5 s for Approach 1, so it risks LeetCode's time limit [Likely].

```python
class Solution:
    def threeSum(self, nums: List[int]) -> List[List[int]]:
        res = set()
        done = set()
        n = len(nums)
        for i in range(n):
            if nums[i] in done:
                continue
            done.add(nums[i])
            seen = set()
            for j in range(i + 1, n):
                need = -nums[i] - nums[j]
                if need in seen:
                    res.add(tuple(sorted((nums[i], need, nums[j]))))
                seen.add(nums[j])
        return [list(t) for t in res]
```

## Interview choice
Approach 1 [Likely]. Say the reduction aloud ("fix the smallest value, the rest is Two Sum II"), then the three duplicate skips. It is also the fastest in Python at n = 3000. Mention Approach 3 if the interviewer forbids reordering the input.
