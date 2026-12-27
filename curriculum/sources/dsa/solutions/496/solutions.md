# 496. Next Greater Element I: solutions

[LeetCode 496](https://leetcode.com/problems/next-greater-element-i/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Locate each query in `nums2` and scan to its right.

**Complexity.** Time O(n·m), space O(1) beyond the output [Certain].

```python
class Solution:
    def nextGreaterElement(self, nums1: List[int], nums2: List[int]) -> List[int]:
        res = []
        for x in nums1:
            j = nums2.index(x)
            res.append(next((y for y in nums2[j + 1:] if y > x), -1))
        return res
```

## Approach 1: Monotonic stack over nums2, then a map
**Idea.** One pass over `nums2` computes every element's next greater value; queries read a dict. Taught on Day 9.

**Why it works.** Invariant: the stack holds the values of `nums2` seen so far that have no greater value yet, in decreasing order. When `v` arrives, it is the first greater value for exactly the smaller values on top. Distinct values make the dict keys unique [Certain].

**Complexity.** Time O(n + m), space O(m) [Certain].

```python
class Solution:
    def nextGreaterElement(self, nums1: List[int], nums2: List[int]) -> List[int]:
        nxt = {}
        st = []
        for v in nums2:
            while st and st[-1] < v:
                nxt[st.pop()] = v
            st.append(v)
        return [nxt.get(x, -1) for x in nums1]
```

## Interview choice
Approach 1 [Likely]. Say that it reuses the Daily Temperatures stack and that the distinctness guarantee is what allows the value-keyed dict.
