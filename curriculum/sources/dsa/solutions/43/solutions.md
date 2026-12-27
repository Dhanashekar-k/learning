# 43. Multiply Strings: solutions

[LeetCode 43](https://leetcode.com/problems/multiply-strings/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Repeated shifted additions of num1, d times per digit d of num2.

**Complexity.** Time O(m · n · 9), space O(m + n) [Certain].

```python
class Solution:
    def multiply(self, num1: str, num2: str) -> str:
        def add(x, y):
            out, carry, i, j = [], 0, len(x) - 1, len(y) - 1
            while i >= 0 or j >= 0 or carry:
                s = carry + (ord(x[i]) - 48 if i >= 0 else 0) + (ord(y[j]) - 48 if j >= 0 else 0)
                out.append(chr(s % 10 + 48))
                carry = s // 10
                i -= 1
                j -= 1
            return "".join(reversed(out))

        total = "0"
        for pos, d in enumerate(reversed(num2)):
            shifted = num1 + "0" * pos
            for _ in range(ord(d) - 48):
                total = add(total, shifted)
        return total.lstrip("0") or "0"
```

## Approach 1: Position-array schoolbook multiplication
**Idea.** Accumulate digit products at position i + j + 1, then carry once.

**Why it works.** With digits indexed from the left, digit i of num1 has place value 10^(m − 1 − i) and digit j of num2 has 10^(n − 1 − j); their product has place value 10^(m + n − 2 − i − j), which is index i + j + 1 of an (m + n)-digit array. A single carry pass turns position totals into digits [Certain].

**Complexity.** Time O(m·n), space O(m + n) [Certain].

```python
class Solution:
    def multiply(self, num1: str, num2: str) -> str:
        if num1 == "0" or num2 == "0":
            return "0"
        m, n = len(num1), len(num2)
        res = [0] * (m + n)
        a = [ord(c) - 48 for c in num1]
        b = [ord(c) - 48 for c in num2]
        for i in range(m):
            for j in range(n):
                res[i + j + 1] += a[i] * b[j]
        for k in range(m + n - 1, 0, -1):
            res[k - 1] += res[k] // 10
            res[k] %= 10
        return "".join(map(str, res)).lstrip("0")
```

## Interview choice
Approach 1 [Likely]; derive the i + j + 1 position from place values.
