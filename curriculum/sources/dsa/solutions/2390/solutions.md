# 2390. Removing Stars From a String: solutions

[LeetCode 2390](https://leetcode.com/problems/removing-stars-from-a-string/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Repeatedly delete the first star and the character before it.

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def removeStars(self, s: str) -> str:
        while "*" in s:
            i = s.index("*")
            s = s[:i - 1] + s[i + 1:]
        return s
```

## Approach 1: Stack of kept letters
**Idea.** Push letters; a star pops the most recent one. Taught on Day 8.

**Why it works.** Invariant: after a prefix, the stack is exactly the result of applying that prefix's stars. A star removes the closest kept letter to its left, which is the top [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def removeStars(self, s: str) -> str:
        st = []
        for c in s:
            if c == "*":
                st.pop()
            else:
                st.append(c)
        return "".join(st)
```

## Approach 2: Write pointer in a character list
**Idea.** The same stack kept in the first `w` slots of a list of characters: a letter is written at `w`, a star moves `w` back. Read and write pointers are taught on Day 4.

**Why it works.** `chars[:w]` plays the stack's role with the same invariant; `w` never passes the read position, so unread characters are never overwritten [Certain].

**Complexity.** Time O(n), space O(n) for the list (O(1) extra where strings are mutable) [Certain].

```python
class Solution:
    def removeStars(self, s: str) -> str:
        chars = list(s)
        w = 0
        for c in s:
            if c == "*":
                w -= 1
            else:
                chars[w] = c
                w += 1
        return "".join(chars[:w])
```

## Interview choice
Approach 1 [Likely]. Mention Approach 2 to show the stack is just a prefix of the array, which is what you would do in C with a mutable buffer.
