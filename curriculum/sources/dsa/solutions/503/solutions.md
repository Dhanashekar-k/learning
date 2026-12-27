# 503. Next Greater Element II: solutions

[LeetCode 503](https://leetcode.com/problems/next-greater-element-ii/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Walk the circle from each index until a greater value appears.

**Complexity.** Time O(n^2), space O(1) beyond the output [Certain].

```python
class Solution:
    def nextGreaterElements(self, nums: List[int]) -> List[int]:
        n = len(nums)
        ans = [-1] * n
        for i in range(n):
            for d in range(1, n):
                if nums[(i + d) % n] > nums[i]:
                    ans[i] = nums[(i + d) % n]
                    break
        return ans
```

## Approach 1: Monotonic stack over two laps
**Idea.** Iterate 2n positions modulo n; pop and answer smaller waiting indices; push only during the first lap. Taught on Day 9.

**Why it works.** Invariant: the stack holds indices without an answer yet, with non-increasing values. Every element's circular "next" positions are covered within the next n − 1 steps, which the second lap provides; an element still on the stack after two laps has no greater value anywhere (it is a maximum) [Certain].

**Complexity.** Time O(n): at most n pushes and n pops over 2n steps. Space O(n) [Certain].

```python
class Solution:
    def nextGreaterElements(self, nums: List[int]) -> List[int]:
        n = len(nums)
        ans = [-1] * n
        st = []
        for i in range(2 * n):
            v = nums[i % n]
            while st and nums[st[-1]] < v:
                ans[st.pop()] = v
            if i < n:
                st.append(i)
        return ans
```

## Approach 2: Right to left, seeded with the array
**Idea.** Scan positions from 2n − 1 down to 0 with a stack of candidate values (decreasing from bottom to top, nearest on top): pop values not greater than the current one, read the top as the answer, push the current value.

**Why it works.** Scanning right to left, the stack holds the "visible" values to the right, each greater than everything between it and the current position. The first lap from the right (positions n..2n − 1) seeds the stack with the wrapped part, so answers for the real positions include wrapped values [Certain].

**Complexity.** Time O(n), space O(n) [Certain]. The "previous/next greater from the other side" form, useful when the answer is needed at the moment the element is visited.

```python
class Solution:
    def nextGreaterElements(self, nums: List[int]) -> List[int]:
        n = len(nums)
        ans = [-1] * n
        st = []
        for i in range(2 * n - 1, -1, -1):
            v = nums[i % n]
            while st and st[-1] <= v:
                st.pop()
            if i < n and st:
                ans[i] = st[-1]
            st.append(v)
        return ans
```

## Interview choice
Approach 1 [Likely]: the Daily Temperatures stack plus "go round twice". Say why indices (not values) go on the stack: values can repeat.
