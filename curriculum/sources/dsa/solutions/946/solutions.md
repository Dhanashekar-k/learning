# 946. Validate Stack Sequences: solutions

[LeetCode 946](https://leetcode.com/problems/validate-stack-sequences/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Backtracking over both choices (push next, or pop when the top matches) until all values are popped.

**Complexity.** Time exponential in the worst case, space O(n) recursion depth [Certain]. Only for small inputs; the oracle.

```python
class Solution:
    def validateStackSequences(self, pushed: List[int], popped: List[int]) -> bool:
        n = len(pushed)

        def go(i, j, st):
            if j == n:
                return True
            if st and st[-1] == popped[j] and go(i, j + 1, st[:-1]):
                return True
            if i < n and go(i + 1, j, st + [pushed[i]]):
                return True
            return False

        return go(0, 0, [])
```

## Approach 1: Greedy simulation with a stack
**Idea.** Push in order; after each push, pop while the top is the next expected value. Taught on Day 8.

**Why it works.** With distinct values, the next value of `popped` must be popped while it is on top, and once it is on top nothing else can be popped first. So popping as soon as it is on top never blocks a valid sequence, and delaying it can only bury it. The simulation succeeds exactly when a valid sequence exists [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def validateStackSequences(self, pushed: List[int], popped: List[int]) -> bool:
        st = []
        j = 0
        for x in pushed:
            st.append(x)
            while st and st[-1] == popped[j]:
                st.pop()
                j += 1
        return j == len(popped)
```

## Approach 2: Simulation using pushed as the stack
**Idea.** The same greedy simulation with the stack kept in the prefix `pushed[:top]` of a copy of `pushed`. Read and write pointers are taught on Day 4.

**Why it works.** `top` never passes the read index, so the prefix can store the stack without overwriting unread values; the logic and invariant are those of Approach 1 [Certain].

**Complexity.** Time O(n), extra space O(1) beyond the copy (none if modifying the input is allowed) [Certain].

```python
class Solution:
    def validateStackSequences(self, pushed: List[int], popped: List[int]) -> bool:
        a = list(pushed)
        top = j = 0
        for x in pushed:
            a[top] = x
            top += 1
            while top and a[top - 1] == popped[j]:
                top -= 1
                j += 1
        return top == 0
```

## Interview choice
Approach 1 [Likely]. The proof sentence that matters: "with distinct values there is no choice to make, so greedy popping is exact".
