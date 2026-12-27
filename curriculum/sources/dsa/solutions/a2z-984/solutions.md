# Reverse every word in a string: solutions

[Reverse Words in a String (LeetCode 151, Striver A2Z item)](https://leetcode.com/problems/reverse-words-in-a-string/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Manual word scan, prepending.

**Complexity.** Time O(n · w), space O(n) [Certain].

```python
class Solution:
    def reverseWords(self, s: str) -> str:
        res, word = "", ""
        for c in s + " ":
            if c != " ":
                word += c
            elif word:
                res = word if not res else word + " " + res
                word = ""
        return res
```

## Approach 1: Split, reverse, join
**Idea.** Library split without arguments.

**Why it works.** split() with no argument splits on runs of whitespace and drops empty pieces, so the list holds exactly the words [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def reverseWords(self, s: str) -> str:
        return " ".join(reversed(s.split()))
```

## Approach 2: Reverse all, then reverse each word
**Idea.** On a character list: reverse everything, reverse each word back, and compact spaces (the C-style in-place method).

**Why it works.** Reversing the whole string puts words in reverse order but each word backwards; reversing each word restores it [Certain].

**Complexity.** Time O(n), space O(n) for the Python list [Certain].

```python
class Solution:
    def reverseWords(self, s: str) -> str:
        a = list(s.strip())[::-1]
        out, word = [], []
        for c in a + [" "]:
            if c != " ":
                word.append(c)
            elif word:
                out.append("".join(reversed(word)))
                word = []
        return " ".join(out)
```

## Interview choice
Approach 1 in Python; mention Approach 2 for languages with mutable strings [Likely].
