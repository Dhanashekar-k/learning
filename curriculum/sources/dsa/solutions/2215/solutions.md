# 2215. Find the Difference of Two Arrays: solutions

[LeetCode 2215](https://leetcode.com/problems/find-the-difference-of-two-arrays/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** For each value, scan the other list; collect distinct values that are absent.

**Complexity.** Time O(n·m), space O(n + m) [Certain].

```python
class Solution:
    def findDifference(self, nums1: List[int], nums2: List[int]) -> List[List[int]]:
        def only(a, b):
            out = []
            for x in a:
                if all(x != y for y in b) and x not in out:
                    out.append(x)
            return out

        return [only(nums1, nums2), only(nums2, nums1)]
```

## Approach 1: Set differences
**Idea.** Convert both lists to sets and take the difference in each direction. Taught on Day 3.

**Why it works.** `s1 − s2` contains exactly the values present in `nums1` and absent from `nums2`, each once because sets hold distinct values [Certain].

**Complexity.** Time O(n + m) on average, space O(n + m) [Certain].

```python
class Solution:
    def findDifference(self, nums1: List[int], nums2: List[int]) -> List[List[int]]:
        s1, s2 = set(nums1), set(nums2)
        return [list(s1 - s2), list(s2 - s1)]
```

## Approach 2: Sort and merge
**Idea.** Sort both lists, then walk them together like a merge, skipping duplicates; a value present on only one side goes to that side's answer. Two pointers on two sequences are taught on Day 4.

**Why it works.** In sorted order, equal values meet at the two pointers at the same time; a smaller value at one pointer cannot appear later in the other list [Certain].

**Complexity.** Time O(n log n + m log m), space O(n + m) [Certain]. Returns both answers sorted, and needs no hashing.

```python
class Solution:
    def findDifference(self, nums1: List[int], nums2: List[int]) -> List[List[int]]:
        a, b = sorted(set(nums1)), sorted(set(nums2))
        i = j = 0
        only1, only2 = [], []
        while i < len(a) and j < len(b):
            if a[i] == b[j]:
                i += 1
                j += 1
            elif a[i] < b[j]:
                only1.append(a[i])
                i += 1
            else:
                only2.append(b[j])
                j += 1
        only1 += a[i:]
        only2 += b[j:]
        return [only1, only2]
```

## Approach 3: Presence arrays over the value range
**Idea.** Values lie in [-1000, 1000], so two boolean lists of 2001 slots (offset 1000) record presence; scan the range once.

**Why it works.** `in1[v + 1000]` is true exactly when v occurs in `nums1`; the answers are the values present on one side only, found in increasing order [Certain].

**Complexity.** Time O(n + m + R) with R = 2001, space O(R) [Certain].

```python
class Solution:
    def findDifference(self, nums1: List[int], nums2: List[int]) -> List[List[int]]:
        in1, in2 = [False] * 2001, [False] * 2001
        for x in nums1:
            in1[x + 1000] = True
        for x in nums2:
            in2[x + 1000] = True
        only1 = [v - 1000 for v in range(2001) if in1[v] and not in2[v]]
        only2 = [v - 1000 for v in range(2001) if in2[v] and not in1[v]]
        return [only1, only2]
```

## Interview choice
Approach 1 [Likely]: two lines, linear, and obviously correct. Mention Approach 2 if sorted output is wanted or hashing is unavailable.
