# 227. Basic Calculator II: solutions

[LeetCode 227](https://leetcode.com/problems/basic-calculator-ii/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Reduce * and / left to right, then + and −.

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def calculate(self, s: str) -> int:
        toks, num = [], None
        for c in s:
            if c.isdigit():
                num = (num or 0) * 10 + int(c)
            elif c in "+-*/":
                toks.append(num)
                toks.append(c)
                num = None
        toks.append(num)

        def apply(a, op, b):
            if op == "+":
                return a + b
            if op == "-":
                return a - b
            if op == "*":
                return a * b
            q = abs(a) // abs(b)
            return q if (a >= 0) == (b > 0) else -q

        for ops in ("*/", "+-"):
            i = 1
            while i < len(toks):
                if toks[i] in ops:
                    toks[i - 1:i + 2] = [apply(toks[i - 1], toks[i], toks[i + 1])]
                else:
                    i += 2
        return toks[0]
```

## Approach 1: Stack of signed terms
**Idea.** Apply * and / to the top immediately; sum at the end. Taught on Day 8.

**Why it works.** Multiplication and division bind tighter, so they only ever combine the current number with the last term; + and − separate terms, so summing the stack at the end gives the value [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def calculate(self, s: str) -> int:
        st, num, op = [], 0, "+"
        for i, c in enumerate(s):
            if c.isdigit():
                num = num * 10 + (ord(c) - 48)
            if (not c.isdigit() and c != " ") or i == len(s) - 1:
                if op == "+":
                    st.append(num)
                elif op == "-":
                    st.append(-num)
                elif op == "*":
                    st.append(st.pop() * num)
                else:
                    st.append(int(st.pop() / num))
                op, num = c, 0
        return sum(st)
```

## Approach 2: Running last term without a stack
**Idea.** Keep the total of finished terms and the current last term.

**Why it works.** Only the last term can still be changed by * or /, so the stack can be replaced by (total, last) [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def calculate(self, s: str) -> int:
        total = last = num = 0
        op = "+"
        for i, c in enumerate(s):
            if c.isdigit():
                num = num * 10 + (ord(c) - 48)
            if (not c.isdigit() and c != " ") or i == len(s) - 1:
                if op == "+":
                    total += last
                    last = num
                elif op == "-":
                    total += last
                    last = -num
                elif op == "*":
                    last *= num
                else:
                    last = int(last / num)
                op, num = c, 0
        return total + last
```

## Interview choice
Approach 1 [Likely]; Approach 2 if asked for O(1) space.
