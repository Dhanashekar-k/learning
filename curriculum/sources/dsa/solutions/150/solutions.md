# 150. Evaluate Reverse Polish Notation: solutions

[LeetCode 150](https://leetcode.com/problems/evaluate-reverse-polish-notation/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Repeatedly evaluate the first operator with the two values before it and splice the result in.

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def evalRPN(self, tokens: List[str]) -> int:
        def apply(a, b, op):
            if op == "+":
                return a + b
            if op == "-":
                return a - b
            if op == "*":
                return a * b
            q = abs(a) // abs(b)
            return q if (a >= 0) == (b > 0) else -q

        t = list(tokens)
        while len(t) > 1:
            i = next(k for k, x in enumerate(t) if x in "+-*/" and len(x) == 1)
            t[i - 2:i + 1] = [str(apply(int(t[i - 2]), int(t[i - 1]), t[i]))]
        return int(t[0])
```

## Approach 1: Stack of values
**Idea.** Push numbers; an operator pops two values and pushes the result. Taught on Day 8.

**Why it works.** Invariant: after a prefix of the tokens, the stack holds the values of the complete sub-expressions not yet used, left to right. In postfix, an operator's operands are the two most recent such values, the right operand on top [Certain]. Truncation toward zero is done with integer arithmetic (`abs` and sign), so no floating point is involved.

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def evalRPN(self, tokens: List[str]) -> int:
        st = []
        for tok in tokens:
            if tok in ("+", "-", "*", "/"):
                b = st.pop()
                a = st.pop()
                if tok == "+":
                    st.append(a + b)
                elif tok == "-":
                    st.append(a - b)
                elif tok == "*":
                    st.append(a * b)
                else:
                    q = abs(a) // abs(b)
                    st.append(q if (a >= 0) == (b > 0) else -q)
            else:
                st.append(int(tok))
        return st[0]
```

## Approach 2: Recursion from the end
**Idea.** Read tokens from the right: an operator's right operand is the expression just before it, and its left operand the expression before that. Recursion is taught on Day 15. Written with an explicit index so each token is read once.

**Why it works.** In postfix the last token is the root; the expression ending just before it is its right subtree, and the one before that its left subtree. Recursing right first consumes tokens in exactly reverse order [Certain].

**Complexity.** Time O(n), space O(depth) for the recursion, up to O(n) [Certain]. Depth can reach about n/2 for a chain of operators, so deep inputs need Python's recursion limit raised (done in the code).

```python
import sys

class Solution:
    def evalRPN(self, tokens: List[str]) -> int:
        sys.setrecursionlimit(max(10000, 2 * len(tokens) + 100))
        i = len(tokens) - 1

        def ev():
            nonlocal i
            tok = tokens[i]
            i -= 1
            if tok not in ("+", "-", "*", "/"):
                return int(tok)
            b = ev()
            a = ev()
            if tok == "+":
                return a + b
            if tok == "-":
                return a - b
            if tok == "*":
                return a * b
            q = abs(a) // abs(b)
            return q if (a >= 0) == (b > 0) else -q

        return ev()
```

## Interview choice
Approach 1 [Likely]. Say the two traps aloud: operand order for `-` and `/`, and that Python's `//` floors while the problem truncates toward zero.
