# Number of distinct substrings in a string: solutions

[Count of distinct substrings (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/count-of-distinct-substrings/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Set of all substrings.

**Complexity.** Time and space O(n³) [Certain].

```python
class Solution:
    def countDistinctSubstring(self, s: str) -> int:
        n = len(s)
        return len({s[i:j] for i in range(n) for j in range(i + 1, n + 1)}) + 1
```

## Approach 1: Trie of all suffixes
**Idea.** Each new trie node is a new distinct substring. Tries are taught on Day 26.

**Why it works.** A substring s[i:j] is the length-(j − i) prefix of suffix i, so it corresponds to the node reached after j − i steps; equal substrings reach the same node [Certain].

**Complexity.** Time O(n²), space O(n²) [Certain].

```python
class Solution:
    def countDistinctSubstring(self, s: str) -> int:
        nxt = {}
        nodes = 1
        for i in range(len(s)):
            cur = 0
            for ch in s[i:]:
                key = cur << 8 | ord(ch)
                child = nxt.get(key)
                if child is None:
                    nxt[key] = nodes
                    cur = nodes
                    nodes += 1
                else:
                    cur = child
        return nodes
```

## Approach 2: Suffix automaton
**Idea.** A minimal automaton of all substrings; each state covers lengths (len(link), len]. Not taught in the plan; worth knowing for advanced rounds.

**Why it works.** Every distinct non-empty substring ends in exactly one state v and has a length in (len[link[v]], len[v]], so the count is Σ (len[v] − len[link[v]]) over non-root states, plus 1 for the empty substring [Certain].

**Complexity.** Time O(n · alphabet) with dict copies, space O(n) states [Certain].

```python
class Solution:
    def countDistinctSubstring(self, s: str) -> int:
        length, link, trans = [0], [-1], [{}]
        last = 0
        for ch in s:
            cur = len(length)
            length.append(length[last] + 1)
            link.append(-1)
            trans.append({})
            p = last
            while p != -1 and ch not in trans[p]:
                trans[p][ch] = cur
                p = link[p]
            if p == -1:
                link[cur] = 0
            else:
                q = trans[p][ch]
                if length[p] + 1 == length[q]:
                    link[cur] = q
                else:
                    clone = len(length)
                    length.append(length[p] + 1)
                    link.append(link[q])
                    trans.append(dict(trans[q]))
                    while p != -1 and trans[p].get(ch) == q:
                        trans[p][ch] = clone
                        p = link[p]
                    link[q] = clone
                    link[cur] = clone
            last = cur
        return 1 + sum(length[v] - length[link[v]] for v in range(1, len(length)))
```

## Interview choice
Approach 1 [Likely]; mention that a suffix automaton or suffix array does it in near-linear time.
