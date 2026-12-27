# Largest Odd Number in a String: solutions

[Largest Odd Number in a String (LeetCode 1903, Striver A2Z item)](https://leetcode.com/problems/largest-odd-number-in-string/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** All substrings, best odd by length then value.

**Complexity.** Time O(n^3), space O(n) [Certain].

```python
class Solution:
    def largestOddNumber(self, num: str) -> str:
        best = ""
        n = len(num)
        for i in range(n):
            for j in range(i + 1, n + 1):
                sub = num[i:j]
                if int(sub[-1]) % 2 == 1:
                    key = (len(sub.lstrip("0")), sub.lstrip("0"))
                    if key > (len(best.lstrip("0")), best.lstrip("0")):
                        best = sub
        return best.lstrip("0") if best else ""
```

## Approach 1: Last odd digit, prefix up to it
**Idea.** The best odd substring is the longest prefix that ends in an odd digit.

**Why it works.** Without leading zeros, any substring starting at index 0 is at least as long as one starting later and at least as large; extending it rightwards up to the last odd digit keeps it odd and only makes it longer [Certain].

**Complexity.** Time O(n), space O(n) for the result [Certain].

```python
class Solution:
    def largestOddNumber(self, num: str) -> str:
        for i in range(len(num) - 1, -1, -1):
            if int(num[i]) % 2 == 1:
                return num[:i + 1]
        return ""
```

## Interview choice
Approach 1 [Likely].
