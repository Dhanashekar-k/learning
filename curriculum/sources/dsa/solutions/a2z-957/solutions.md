# Celebrity Problem: solutions

[Find the Celebrity (LeetCode 277, Striver A2Z item)](https://leetcode.com/problems/find-the-celebrity/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

The checker defines `knows(a, b)` as `M[a][b] == 1` for each test matrix and calls `findCelebrity(n)`.

## Brute force
**Idea.** Check every candidate against everyone.

**Complexity.** Time O(n^2) knows calls, space O(1) [Certain].

```python
class Solution:
    def findCelebrity(self, n: int) -> int:
        for c in range(n):
            if all(i == c or (knows(i, c) and not knows(c, i)) for i in range(n)):
                return c
        return -1
```

## Approach 1: Elimination, then verification
**Idea.** One pass picks the only possible candidate.

**Why it works.** If knows(c, i), c knows someone and is not a celebrity; otherwise i is not known by c and is not a celebrity. After the pass every other person has been eliminated, so only c can be the celebrity, which the verification decides [Certain].

**Complexity.** Time O(n) knows calls (at most 3n), space O(1) [Certain].

```python
class Solution:
    def findCelebrity(self, n: int) -> int:
        c = 0
        for i in range(1, n):
            if knows(c, i):
                c = i
        for i in range(n):
            if i != c and (knows(c, i) or not knows(i, c)):
                return -1
        return c
```

## Interview choice
Approach 1 [Likely].
