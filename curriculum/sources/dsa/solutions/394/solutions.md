# 394. Decode String: solutions

[LeetCode 394](https://leetcode.com/problems/decode-string/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Repeatedly expand an innermost `k[letters]` with a regular expression until no bracket remains.

**Complexity.** Time O(output × depth) because the string is rebuilt for each expansion; space O(output) [Certain].

```python
import re

class Solution:
    def decodeString(self, s: str) -> str:
        inner = re.compile(r"(\d+)\[([a-z]*)\]")
        while "[" in s:
            s = inner.sub(lambda m: m.group(2) * int(m.group(1)), s)
        return s
```

## Approach 1: Stack of (text so far, count)
**Idea.** On `[`, save the current text and count and start a new level; on `]`, close the level. Taught on Day 8.

**Why it works.** Invariant: `cur` is the decoded text of the innermost open bracket so far, and each stack entry holds the text of its enclosing level before that bracket plus the bracket's count. Closing a bracket multiplies the finished inner text and appends it to the enclosing text, which is exactly the decoding rule [Certain].

**Complexity.** Time O(output) plus the cost of string concatenation at each close (bounded by O(output × depth) in the worst case), space O(output) [Certain].

```python
class Solution:
    def decodeString(self, s: str) -> str:
        st = []
        cur, num = "", 0
        for c in s:
            if c.isdigit():
                num = num * 10 + int(c)
            elif c == "[":
                st.append((cur, num))
                cur, num = "", 0
            elif c == "]":
                prev, k = st.pop()
                cur = prev + cur * k
            else:
                cur += c
        return cur
```

## Approach 2: Recursive descent
**Idea.** A function decodes from position i until it meets `]` or the end, returning the text and the position after it; a count followed by `[` recurses. Recursion is taught on Day 15.

**Why it works.** The grammar is "sequence of (letters | number [ sequence ])"; the function mirrors it, so each recursive call returns exactly the decoded inner sequence [Certain].

**Complexity.** Time O(output) up to concatenation costs, space O(depth) for the recursion plus the output [Certain]. Depth is at most 15 for a 30-character input, so recursion is safe.

```python
class Solution:
    def decodeString(self, s: str) -> str:
        def parse(i):
            parts = []
            while i < len(s) and s[i] != "]":
                if s[i].isdigit():
                    k = 0
                    while s[i].isdigit():
                        k = k * 10 + int(s[i])
                        i += 1
                    inner, i = parse(i + 1)       # skip "["
                    parts.append(inner * k)
                    i += 1                        # skip "]"
                else:
                    parts.append(s[i])
                    i += 1
            return "".join(parts), i

        return parse(0)[0]
```

## Interview choice
Approach 1 [Likely]: it is the stack pattern of the day. If the interviewer prefers recursion, Approach 2 maps one-to-one onto the grammar; say which state each version keeps (the stack entries are exactly the recursion's frames).
