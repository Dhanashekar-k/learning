# 1415. The k-th Lexicographical String of All Happy Strings of Length n: solutions

[LeetCode 1415](https://leetcode.com/problems/the-k-th-lexicographical-string-of-all-happy-strings-of-length-n/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** All 3^n strings over `abc` in lexicographic order, filtered for happiness.

**Complexity.** Time O(n·3^n), space O(n·2^n) [Certain].

```python
from itertools import product

class Solution:
    def getHappyString(self, n: int, k: int) -> str:
        happy = ["".join(p) for p in product("abc", repeat=n) if all(p[i] != p[i + 1] for i in range(n - 1))]
        return happy[k - 1] if k <= len(happy) else ""
```

## Approach 1: Backtracking, stop at the k-th
**Idea.** Generate happy strings in lexicographic order and stop after k. Taught on Day 19.

**Why it works.** Trying letters in alphabetical order at every position yields strings in lexicographic order; each completed path is a distinct happy string [Certain].

**Complexity.** Time O(n·k), space O(n) [Certain].

```python
class Solution:
    def getHappyString(self, n: int, k: int) -> str:
        path, count = [], 0

        def go():
            nonlocal count
            if len(path) == n:
                count += 1
                return count == k
            for ch in "abc":
                if path and path[-1] == ch:
                    continue
                path.append(ch)
                if go():
                    return True
                path.pop()
            return False

        return "".join(path) if go() else ""
```

## Approach 2: Direct construction by block sizes
**Idea.** The first letter splits the strings into 3 blocks of `2^(n−1)`; every later letter has 2 choices, each a block of `2^(remaining)`. Use k − 1 in mixed radix to pick each letter.

**Why it works.** Within each block, strings are ordered by their remaining letters, and the two allowed letters at each position are taken in alphabetical order, so the blocks appear in lexicographic order [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def getHappyString(self, n: int, k: int) -> str:
        block = 1 << (n - 1)
        if k > 3 * block:
            return ""
        k -= 1
        out = ["abc"[k // block]]
        k %= block
        for i in range(n - 2, -1, -1):
            choices = [ch for ch in "abc" if ch != out[-1]]
            bit = k >> i & 1
            out.append(choices[bit])
        return "".join(out)
```

## Interview choice
Approach 1 [Likely]; Approach 2 is a strong follow-up showing you can count instead of enumerate.
