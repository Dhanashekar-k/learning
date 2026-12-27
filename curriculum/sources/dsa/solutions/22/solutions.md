# 22. Generate Parentheses: solutions

[LeetCode 22](https://leetcode.com/problems/generate-parentheses/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Outputs may be in any order; the checker compares them sorted.

## Brute force
**Idea.** Every string of 2n brackets, filtered by a balance check.

**Complexity.** Time O(n·4^n), space O(n·Catalan(n)) [Certain].

```python
class Solution:
    def generateParenthesis(self, n: int) -> List[str]:
        out = []
        for mask in range(1 << (2 * n)):
            s = "".join("(" if mask >> i & 1 else ")" for i in range(2 * n))
            bal = 0
            for c in s:
                bal += 1 if c == "(" else -1
                if bal < 0:
                    break
            if bal == 0:
                out.append(s)
        return out
```

## Approach 1: Backtracking with open and close counts
**Idea.** Add `(` while fewer than n are open; add `)` while it has a partner. Taught on Day 19.

**Why it works.** A prefix can be extended to a balanced string of length 2n exactly when `close ≤ open ≤ n`; the two rules keep that condition and allow every character that keeps it, so the leaves are exactly the balanced strings [Certain].

**Complexity.** Time O(n·Catalan(n)) (every node of the tree has a balanced completion), space O(n) besides the output [Certain].

```python
class Solution:
    def generateParenthesis(self, n: int) -> List[str]:
        out, path = [], []

        def go(op, cl):
            if len(path) == 2 * n:
                out.append("".join(path))
                return
            if op < n:
                path.append("(")
                go(op + 1, cl)
                path.pop()
            if cl < op:
                path.append(")")
                go(op, cl + 1)
                path.pop()

        go(0, 0)
        return out
```

## Approach 2: Build from smaller answers by the first matched pair
**Idea.** Every balanced string is uniquely `"(" + A + ")" + B` where A has k pairs and B has n − 1 − k pairs. Compute answers for 0..n pairs in increasing order. DP is taught from Day 29.

**Why it works.** The `)` matching the first `(` splits the string into the inside A and the rest B, both balanced; the split is unique, so each string is built once [Certain].

**Complexity.** Time O(n·Catalan(n)) up to constant factors, space for all smaller answers [Certain].

```python
class Solution:
    def generateParenthesis(self, n: int) -> List[str]:
        ans = [[""]]
        for m in range(1, n + 1):
            ans.append(["(" + a + ")" + b for k in range(m) for a in ans[k] for b in ans[m - 1 - k]])
        return ans[n]
```

## Interview choice
Approach 1 [Likely]. State the condition `close ≤ open ≤ n` before coding.
