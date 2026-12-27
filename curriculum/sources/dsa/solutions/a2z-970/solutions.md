# Remove K Digits: solutions

[Remove K Digits (LeetCode 402, Striver A2Z item)](https://leetcode.com/problems/remove-k-digits/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** k rounds of best single removal.

**Complexity.** Time O(k · n^2), space O(n) [Certain].

```python
class Solution:
    def removeKdigits(self, num: str, k: int) -> str:
        for _ in range(k):
            num = min(num[:i] + num[i + 1:] for i in range(len(num)))
        return num.lstrip("0") or "0"
```

## Approach 1: Monotonic stack of kept digits
**Idea.** Pop a larger digit when a smaller one arrives. Taught on Day 9.

**Why it works.** Removing a digit d that is followed by a smaller digit makes the number smaller at the earliest changed position, and the first such descent is the best single removal; the stack applies this greedily, and when no descent remains the digits are non-decreasing, so removing from the end is best [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def removeKdigits(self, num: str, k: int) -> str:
        st = []
        for d in num:
            while k and st and st[-1] > d:
                st.pop()
                k -= 1
            st.append(d)
        if k:
            st = st[:-k]
        return "".join(st).lstrip("0") or "0"
```

## Interview choice
Approach 1 [Likely].
