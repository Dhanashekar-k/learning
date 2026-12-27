# 271. Encode and Decode Strings: solutions

[LeetCode 271](https://leetcode.com/problems/encode-and-decode-strings/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

The checker tests every approach by round trips: `decode(encode(strs))` must give back `strs`.

## Brute force
**Idea.** Escape backslashes and commas inside each string, join with unescaped commas, and decode by scanning characters.

**Complexity.** Time O(total length), space O(total length) [Certain]. Correct, but the escaping rules are the fragile part. The list is never empty (at least one string), so an empty encoding always means `[""]`.

```python
class Codec:
    def encode(self, strs: List[str]) -> str:
        return ",".join(w.replace("\\", "\\\\").replace(",", "\\,") for w in strs)

    def decode(self, s: str) -> List[str]:
        out, cur, i = [], [], 0
        while i < len(s):
            c = s[i]
            if c == "\\":
                cur.append(s[i + 1])
                i += 2
                continue
            if c == ",":
                out.append("".join(cur))
                cur = []
            else:
                cur.append(c)
            i += 1
        out.append("".join(cur))
        return out
```

## Approach 1: Length header plus separator
**Idea.** Prefix each string with its length and a `#`; decode by reading the length, then exactly that many characters.

**Why it works.** Invariant: decoding always resumes at the start of a header. The header's digits cannot contain `#`, so the first `#` after `i` ends it; the next L characters are the string, whatever they contain, and the next header starts right after them [Certain].

**Complexity.** Time O(total length), space O(total length) [Certain].

```python
class Codec:
    def encode(self, strs: List[str]) -> str:
        return "".join(f"{len(w)}#{w}" for w in strs)

    def decode(self, s: str) -> List[str]:
        out, i = [], 0
        while i < len(s):
            j = s.index("#", i)
            n = int(s[i:j])
            out.append(s[j + 1 : j + 1 + n])
            i = j + 1 + n
        return out
```

## Approach 2: Fixed-width length header
**Idea.** Write each length as exactly four digits (lengths are at most 200), with no separator at all; decode by reading four characters, then the string.

**Why it works.** A fixed width means the decoder always knows where each header ends, so no separator is needed and nothing in the data can confuse it [Certain].

**Complexity.** Time O(total length), space O(total length) [Certain]. This is how binary protocols frame messages (length-prefixed fields); the width must cover the maximum length, which is the trade-off.

```python
class Codec:
    def encode(self, strs: List[str]) -> str:
        return "".join(f"{len(w):04d}{w}" for w in strs)

    def decode(self, s: str) -> List[str]:
        out, i = [], 0
        while i < len(s):
            n = int(s[i:i + 4])
            out.append(s[i + 4 : i + 4 + n])
            i += 4 + n
        return out
```

## Interview choice
Approach 1 [Likely]: short, works for any length, and the invariant ("the length tells me where the string ends, so its contents never matter") answers the inevitable "what if a string contains `#`?". Mention Approach 2 as the framing used in real protocols, and the escaping brute force as the approach to avoid.
