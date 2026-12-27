# 17. Letter Combinations of a Phone Number: solutions

[LeetCode 17](https://leetcode.com/problems/letter-combinations-of-a-phone-number/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Outputs may be in any order; the checker compares them sorted.

## Brute force
**Idea.** Count through all combinations as a mixed-radix number and decode each.

**Complexity.** Time O(L·4^L), space O(L·4^L) [Certain].

```python
class Solution:
    def letterCombinations(self, digits: str) -> List[str]:
        keys = {"2": "abc", "3": "def", "4": "ghi", "5": "jkl", "6": "mno", "7": "pqrs", "8": "tuv", "9": "wxyz"}
        if not digits:
            return []
        sizes = [len(keys[d]) for d in digits]
        total = 1
        for s in sizes:
            total *= s
        out = []
        for code in range(total):
            letters = []
            for d, s in zip(reversed(digits), reversed(sizes)):
                code, r = divmod(code, s)
                letters.append(keys[d][r])
            out.append("".join(reversed(letters)))
        return out
```

## Approach 1: Backtracking over digits
**Idea.** Pick a letter for each digit, depth first. Taught on Day 19.

**Why it works.** Each root-to-leaf path picks one letter per digit, and every such pick is a distinct path [Certain].

**Complexity.** Time O(L·4^L), space O(L) besides the output [Certain].

```python
class Solution:
    def letterCombinations(self, digits: str) -> List[str]:
        keys = {"2": "abc", "3": "def", "4": "ghi", "5": "jkl", "6": "mno", "7": "pqrs", "8": "tuv", "9": "wxyz"}
        if not digits:
            return []
        out, path = [], []

        def go(i):
            if i == len(digits):
                out.append("".join(path))
                return
            for ch in keys[digits[i]]:
                path.append(ch)
                go(i + 1)
                path.pop()

        go(0)
        return out
```

## Approach 2: Iterative extension
**Idea.** Start with `[""]` and, digit by digit, append every letter to every partial string.

**Why it works.** After i digits the list holds exactly the combinations of the first i digits [Certain].

**Complexity.** Time O(L·4^L), space O(L·4^L) [Certain].

```python
class Solution:
    def letterCombinations(self, digits: str) -> List[str]:
        keys = {"2": "abc", "3": "def", "4": "ghi", "5": "jkl", "6": "mno", "7": "pqrs", "8": "tuv", "9": "wxyz"}
        if not digits:
            return []
        out = [""]
        for d in digits:
            out = [p + ch for p in out for ch in keys[d]]
        return out
```

## Interview choice
Approach 1 [Likely]; it shows the backtracking pattern. Approach 2 is fine as a one-liner alternative.
