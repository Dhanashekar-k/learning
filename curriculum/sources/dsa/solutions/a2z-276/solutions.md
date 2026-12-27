# Different Ways to Evaluate a Boolean Expression: solutions

[Different Ways to Evaluate a Boolean Expression](https://takeuforward.org/practice/dsa/different-ways-to-evaluate-a-boolean-expression?category=mcm-dp&source=strivers-a2z-dsa-sheet) (takeUforward) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

Format assumed: operands 'T'/'F' alternating with '&', '|', '^'; count of parenthesisations giving true, modulo 10^9 + 7. The signature `evaluateExp(self, exp)` is chosen here [Unclear].

## Brute force
**Idea.** Split at every operator, recursively, without a cache.

**Complexity.** Time exponential (Catalan number of trees), space O(m) [Certain].

```python
class Solution:
    def evaluateExp(self, exp: str) -> int:
        MOD = 10 ** 9 + 7

        def go(i, j):                       # character indices of operands i..j, returns (true, false)
            if i == j:
                return (1, 0) if exp[i] == "T" else (0, 1)
            t = f = 0
            for k in range(i + 1, j, 2):
                lt, lf = go(i, k - 1)
                rt, rf = go(k + 1, j)
                total = (lt + lf) * (rt + rf)
                if exp[k] == "&":
                    tt = lt * rt
                elif exp[k] == "|":
                    tt = total - lf * rf
                else:
                    tt = lt * rf + lf * rt
                t += tt
                f += total - tt
            return t, f

        return go(0, len(exp) - 1)[0] % MOD
```

## Approach 1: Interval DP over operands with true and false counts
**Idea.** Fill T[i][j], F[i][j] for operand ranges by increasing length. Interval DP is taught on Day 43.

**Why it works.** Every full parenthesisation of operands i..j has a unique last operator k; its result is the operator applied to the results of the two sides, which are parenthesised independently. So the counts for each outcome are sums over k of products of side counts, taken from the truth table [Certain].

**Complexity.** Time O(m^3), space O(m^2), with m operands [Certain].

```python
class Solution:
    def evaluateExp(self, exp: str) -> int:
        MOD = 10 ** 9 + 7
        vals, ops = exp[0::2], exp[1::2]
        m = len(vals)
        T = [[0] * m for _ in range(m)]
        F = [[0] * m for _ in range(m)]
        for i, v in enumerate(vals):
            T[i][i], F[i][i] = (1, 0) if v == "T" else (0, 1)
        for length in range(2, m + 1):
            for i in range(m - length + 1):
                j = i + length - 1
                t = f = 0
                for k in range(i, j):                # operator ops[k] joins operands k and k + 1
                    lt, lf, rt, rf = T[i][k], F[i][k], T[k + 1][j], F[k + 1][j]
                    total = (lt + lf) * (rt + rf)
                    op = ops[k]
                    if op == "&":
                        tt = lt * rt
                    elif op == "|":
                        tt = total - lf * rf
                    else:
                        tt = lt * rf + lf * rt
                    t += tt
                    f += total - tt
                T[i][j], F[i][j] = t % MOD, f % MOD
        return T[0][m - 1]
```

## Interview choice
Approach 1 [Likely]; write the three truth-table lines first.
