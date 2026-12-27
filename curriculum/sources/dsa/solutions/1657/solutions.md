# 1657. Determine if Two Strings Are Close: solutions

[LeetCode 1657](https://leetcode.com/problems/determine-if-two-strings-are-close/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Breadth-first search over everything reachable from `word1`. Because operation 1 allows any rearrangement, a state can be stored as its sorted string; operation 2 exchanges two letters that both occur.

**Complexity.** Time and space exponential in the length (the number of reachable letter-count arrangements); only for tiny inputs [Certain]. Its value is as a test oracle for the invariant.

```python
from collections import deque

class Solution:
    def closeStrings(self, word1: str, word2: str) -> bool:
        if len(word1) != len(word2):
            return False
        start, goal = "".join(sorted(word1)), "".join(sorted(word2))
        seen = {start}
        q = deque([start])
        while q:
            s = q.popleft()
            if s == goal:
                return True
            letters = sorted(set(s))
            for i in range(len(letters)):
                for j in range(i + 1, len(letters)):
                    a, b = letters[i], letters[j]
                    t = "".join(sorted(b if c == a else a if c == b else c for c in s))
                    if t not in seen:
                        seen.add(t)
                        q.append(t)
        return False
```

## Approach 1: Letter sets and sorted counts
**Idea.** Count both words; compare the sets of letters and the sorted lists of counts. Counting is taught on Day 3.

**Why it works.** Both properties are invariant: operation 1 changes neither; operation 2 swaps the counts of two present letters, which keeps the letter set and the multiset of counts. They are also sufficient: if the multisets of counts match on the same letter set, a sequence of letter exchanges (operation 2) gives each letter of `word1` the count it has in `word2`, and then operation 1 arranges positions [Certain].

**Complexity.** Time O(n + m + 26 log 26), space O(26) [Certain].

```python
from collections import Counter

class Solution:
    def closeStrings(self, word1: str, word2: str) -> bool:
        if len(word1) != len(word2):
            return False
        c1, c2 = Counter(word1), Counter(word2)
        return c1.keys() == c2.keys() and sorted(c1.values()) == sorted(c2.values())
```

## Approach 2: Fixed 26-slot arrays
**Idea.** The same test with two count arrays: compare which slots are non-zero, then compare the sorted arrays.

**Why it works.** Same invariant as Approach 1; zeros sort to the front of both arrays, so the sorted comparison also works on full 26-slot arrays [Certain].

**Complexity.** Time O(n + m), space O(1) [Certain].

```python
class Solution:
    def closeStrings(self, word1: str, word2: str) -> bool:
        if len(word1) != len(word2):
            return False
        a, b = [0] * 26, [0] * 26
        for c in word1:
            a[ord(c) - 97] += 1
        for c in word2:
            b[ord(c) - 97] += 1
        if any((x == 0) != (y == 0) for x, y in zip(a, b)):
            return False
        return sorted(a) == sorted(b)
```

## Interview choice
Approach 1 [Likely]. The interviewer wants the invariant argument in both directions: why the two properties never change (necessary) and why they are enough (sufficient). Say both, then write three lines.
