# 2055. Plates Between Candles: solutions

[LeetCode 2055](https://leetcode.com/problems/plates-between-candles/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** For each query, find the outermost candles by scanning and count plates between them.

**Complexity.** Time O(n·q), space O(1) beyond the output [Certain].

```python
class Solution:
    def platesBetweenCandles(self, s: str, queries: List[List[int]]) -> List[int]:
        out = []
        for l, r in queries:
            a = l
            while a <= r and s[a] != "|":
                a += 1
            b = r
            while b >= l and s[b] != "|":
                b -= 1
            out.append(s.count("*", a, b) if a < b else 0)
        return out
```

## Approach 1: Prefix plates plus nearest-candle arrays
**Idea.** Precompute, per position, the nearest candle on each side and the number of plates so far; answer each query in O(1). Prefix sums are taught on Day 6.

**Why it works.** `nxt[l]` is the leftmost candle in the range if it is at most r, and `prv[r]` the rightmost if it is at least l. When `nxt[l] < prv[r]` both are inside, and the plates strictly between them are `pre[prv[r]] − pre[nxt[l]]` (the left end is a candle, so it adds nothing). Otherwise the range holds at most one candle [Certain].

**Complexity.** Time O(n + q), space O(n) [Certain].

```python
class Solution:
    def platesBetweenCandles(self, s: str, queries: List[List[int]]) -> List[int]:
        n = len(s)
        pre = [0] * (n + 1)
        for i, c in enumerate(s):
            pre[i + 1] = pre[i] + (c == "*")
        prv, last = [0] * n, -1
        for i, c in enumerate(s):
            if c == "|":
                last = i
            prv[i] = last
        nxt, last = [0] * n, n
        for i in range(n - 1, -1, -1):
            if s[i] == "|":
                last = i
            nxt[i] = last
        out = []
        for l, r in queries:
            a, b = nxt[l], prv[r]
            out.append(pre[b] - pre[a] if a < b else 0)
        return out
```

## Approach 2: Candle positions with binary search
**Idea.** Store the candle indices; per query, binary-search the first candle at or after l and the last at or before r. Plates between candles at list positions i < j number `(pos[j] − pos[i]) − (j − i)`. Binary search is taught on Day 10.

**Why it works.** Between the two candles there are `pos[j] − pos[i] − 1` characters, of which `j − i − 1` are candles; the rest are plates [Certain].

**Complexity.** Time O(n + q log n), space O(number of candles) [Certain]. Less memory than three length-n arrays.

```python
from bisect import bisect_left, bisect_right

class Solution:
    def platesBetweenCandles(self, s: str, queries: List[List[int]]) -> List[int]:
        pos = [i for i, c in enumerate(s) if c == "|"]
        out = []
        for l, r in queries:
            i = bisect_left(pos, l)
            j = bisect_right(pos, r) - 1
            out.append(pos[j] - pos[i] - (j - i) if i < j else 0)
        return out
```

## Interview choice
Approach 1 [Likely] for O(1) per query; Approach 2 is quicker to write and equally acceptable at these sizes.
