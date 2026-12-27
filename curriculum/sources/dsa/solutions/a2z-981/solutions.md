# Z function: solutions

[Z function (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/z-function?category=advanced-problems-%28less-asked%29&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Compare at every start.

**Complexity.** Time O(n · m), space O(1) [Certain].

```python
class Solution:
    def search(self, text: str, pattern: str) -> List[int]:
        m = len(pattern)
        return [i for i in range(len(text) - m + 1) if text[i:i + m] == pattern]
```

## Approach 1: Z-function on pattern + separator + text
**Idea.** Linear-time matching. Taught on Day 37.

**Why it works.** The separator caps every z value at m, and z[i] = m exactly when the pattern occurs at the corresponding text position [Certain].

**Complexity.** Time O(n + m), space O(n + m) [Certain].

```python
class Solution:
    def search(self, text: str, pattern: str) -> List[int]:
        t = pattern + "\x00" + text
        n, m = len(t), len(pattern)
        z = [0] * n
        l = r = 0
        for i in range(1, n):
            if i < r:
                z[i] = min(r - i, z[i - l])
            while i + z[i] < n and t[z[i]] == t[i + z[i]]:
                z[i] += 1
            if i + z[i] > r:
                l, r = i, i + z[i]
        return [i - m - 1 for i in range(m + 1, n) if z[i] == m]
```

## Approach 2: KMP prefix function
**Idea.** Automaton over the pattern. Taught on Day 37.

**Why it works.** The prefix function gives, after each text character, the longest pattern prefix that is a suffix of the text read so far; a full-length state is a match [Certain].

**Complexity.** Time O(n + m), space O(m) [Certain].

```python
class Solution:
    def search(self, text: str, pattern: str) -> List[int]:
        m = len(pattern)
        fail = [0] * m
        k = 0
        for i in range(1, m):
            while k and pattern[i] != pattern[k]:
                k = fail[k - 1]
            if pattern[i] == pattern[k]:
                k += 1
            fail[i] = k
        out, k = [], 0
        for i, ch in enumerate(text):
            while k and ch != pattern[k]:
                k = fail[k - 1]
            if ch == pattern[k]:
                k += 1
            if k == m:
                out.append(i - m + 1)
                k = fail[k - 1]
        return out
```

## Interview choice
Either; this item asks for Approach 1 [Likely].
