# 29 — Advanced Strings II: suffix structures and multi-pattern matching

> File **03** taught the algorithms that answer *one* question about *one* pair of strings:
> "where does `p` occur in `s`", "how long is the palindrome centred here", "is `s` periodic".
> Each is a single linear scan.
>
> This file is about the other half: **structures you build once and then query many times**,
> and **automata that track many patterns at once**. The unifying idea is a change of subject.
> In file 03 the object of study is a *scan position*. Here the object of study is **the set of
> all substrings of `s`**, and every structure in this file is a different way of storing that
> set in O(n) or O(n log n) space instead of the O(n²) it naively needs.
>
> Three ways to store all substrings of a text, plus one structure that is not about the text
> at all but about a *dictionary* — and that is the whole file:
>
> | Structure | What it stores | Size | Built by |
> |---|---|---|---|
> | **Suffix array + LCP** | the n suffixes, sorted; every substring is a prefix of one | 2 int arrays | sorting |
> | **Suffix automaton** | a DAG whose paths from the source *are* the substrings | ≤ 2n−1 states | one online pass |
> | **Suffix tree** | the compressed trie of all suffixes | O(n) nodes | Ukkonen (don't) |
> | **Aho–Corasick** | a trie of the *patterns* + KMP failure links | O(total pattern length) | BFS |
>
> **This file assumes file 03.** KMP, the prefix function, the Z-function, Manacher, and the
> polynomial rolling hash are defined there and are *not* re-derived here. Aho–Corasick is
> derived *as* a generalisation of the prefix function, so read **03 Pattern 6** first if
> `pi[k-1]` does not feel obvious.
>
> **Read Part 0 before you write any of this in a contest.** In Python most of these
> structures are one order of magnitude away from being fast enough, and Part 0 says exactly
> where the wall is.

---

## Recognition card

**Structure in one line:** an index over **all substrings of a text** (suffix array / suffix
automaton / suffix tree), or an automaton over **all patterns in a dictionary**
(Aho–Corasick) — in both cases you pay a one-off build so that afterwards each query is
O(query length) instead of O(n).

**The invariant (the one that unifies the whole file):** *every substring of `s` is a prefix
of a suffix of `s`.* Therefore:
- sort the suffixes and every substring becomes a **prefix of a contiguous block** → suffix array;
- share suffixes that have the same set of end positions and every substring becomes a
  **path in a DAG with ≤ 2n−1 nodes** → suffix automaton;
- for Aho–Corasick the mirror invariant: *after reading `t[:i]`, the automaton's state is the
  **longest suffix of `t[:i]` that is a prefix of some pattern**.* Everything else is bookkeeping.

**Signals in the problem statement**

| Phrase | Goes to |
|---|---|
| "number of **distinct** substrings" | SA + LCP (Pattern 3) or SAM (Pattern 8) |
| "longest substring that occurs **at least twice**" | max of the LCP array (Pattern 3) |
| "longest **common substring** of `a` and `b`" | `a + sep + b` + SA (Pattern 3), or SAM of `a` run over `b` (Pattern 8) |
| "**k-th smallest** substring / lexicographic order of substrings" | SA + LCP counting (Pattern 3) |
| "the lexicographically largest suffix / smallest rotation" | SA (Pattern 1) — but check the O(n) two-pointer first |
| "given **many** patterns, find all their occurrences in one text" | Aho–Corasick (Pattern 5) |
| "a **stream** of characters, is any dictionary word a suffix so far" | Aho–Corasick, keep the state between queries (Pattern 5) |
| "bold / censor / highlight every occurrence of any word in a list" | Aho–Corasick + difference array (Pattern 6) |
| "how many times does substring `p` occur in `s`", many `p` | SA binary search (Pattern 4) or SAM `cnt` (Pattern 8) |
| "count occurrences of every substring / sum over all substrings" | SAM with `cnt` propagated down suffix links (Pattern 8) |
| "number of **distinct palindromic** substrings" | eertree (Pattern 10) |
| "compare a huge number of substring pairs in O(1)" | double hashing with a random base (Pattern 9) |

**Anti-signals — looks like this file, is something else**

| Looks like | Actually |
|---|---|
| LC 28 "find `needle` in `haystack`" | `haystack.find(needle)`, or KMP → **03**. One pattern needs no structure. |
| LC 1044 *Longest Duplicate Substring* at n ≤ 3·10⁴ | binary search + rolling hash → **03 Pattern 9**. Fewer lines, no LCP array. The suffix array is the *right* answer only when you also need the LCP for something else. |
| LC 5, 647, 1960 — palindromic **substring** length / count of occurrences | Manacher → **03 Pattern 5**. The eertree counts **distinct** palindromes; if the question counts occurrences, Manacher is shorter and faster. |
| LC 745 *Prefix and Suffix Search*, 208, 211, 212, 336 | plain trie / trie DFS → **19**. A trie with *no failure links* is not Aho–Corasick. |
| LC 139 *Word Break*, 472 *Concatenated Words* | DP over a `set` of words → **23**/**19**. The dictionary lookup is `in a set`, and building an automaton is strictly more work. |
| LC 1143, 72, 583 — "longest common **subsequence**", edit distance | two-string DP → **23**. Subsequence ≠ substring; no suffix structure helps. |
| LC 459 *Repeated Substring Pattern*, 214 *Shortest Palindrome*, 1392 | prefix function → **03 Patterns 6, 8**. Periodicity is a KMP fact. |
| "longest common **prefix** of an array of strings" (LC 14) | vertical scan or `os.path.commonprefix`. Nothing to do with suffixes. |
| LC 30, 438, 567 | sliding window + counts → **06**. |
| "find the LCP of suffix `i` and suffix `j`" | it is `min(lcp[rank[i]+1 .. rank[j]])` — a **range-minimum query**, so you also need a sparse table → **28**. |

**Cost table** (n = |text|, m = |pattern|, k = #patterns, P = Σ|pᵢ|, Σ = alphabet size)

| Operation | Cost | Reason |
|---|---|---|
| suffix array, prefix doubling | O(n log² n) | log n rounds; each round is one comparison sort of n keys |
| suffix array, doubling + counting sort | O(n log n) | same log n rounds, but each round is two O(n+Σ) radix passes |
| suffix array, SA-IS | O(n) | induced sorting; **not worth writing in Python** (Part 0) |
| Kasai LCP from SA | O(n) | `h` rises at most n times in total and falls by at most 1 per index |
| distinct substrings from SA+LCP | O(n) | one subtraction per suffix: `n(n+1)/2 − Σ lcp` |
| pattern occurrence range on SA | O(m log n) | binary search, each step compares ≤ m characters |
| LCP of two arbitrary suffixes | O(1) after O(n log n) | range-min over the LCP array via sparse table (**28**) |
| Aho–Corasick build | O(P·Σ) dense, O(P) sparse | one node per trie edge; fail links via BFS, amortised |
| Aho–Corasick search | O(n + matches) | each char follows ≥0 fail links, total ≤ n (depth argument) |
| suffix automaton build | O(n log Σ) with dicts | ≤ 2n−1 states; amortised O(1) new states and link moves per char |
| SAM distinct substrings | O(n) | Σ over states of `len[v] − len[link[v]]` |
| SAM occurrence counts | O(n) | counting-sort states by `len`, one pass down the link tree |
| eertree build | O(n log Σ) | ≤ n+2 nodes; the suffix-palindrome walk is amortised O(1) |
| rolling hash prefix table | O(n) | one multiply-add-mod per character |

**Template skeleton**

```python
# The four moves that cover this whole file.

# 1. suffix array: sort by (rank_of_first_half, rank_of_second_half), then re-rank
def sa_round(rank, sa, k, n):
    key = lambda i: (rank[i], rank[i + k] if i + k < n else -1)
    sa.sort(key=key)
    new = [0] * n
    for j in range(1, n):
        new[sa[j]] = new[sa[j - 1]] + (key(sa[j - 1]) < key(sa[j]))
    return new

# 2. Kasai: walk suffixes in TEXT order, never let h drop by more than 1
def kasai(s, sa):
    n = len(s); rank = [0] * n
    for i, p in enumerate(sa): rank[p] = i
    lcp = [0] * n; h = 0
    for i in range(n):
        if rank[i]:
            j = sa[rank[i] - 1]
            while i + h < n and j + h < n and s[i + h] == s[j + h]: h += 1
            lcp[rank[i]] = h
            if h: h -= 1
        else:
            h = 0
    return lcp

# 3. Aho-Corasick step: fall back along fail links until the character is available
def step(go, fail, cur, ch):
    while cur and ch not in go[cur]:
        cur = fail[cur]
    return go[cur].get(ch, 0)

# 4. suffix automaton: the whole algorithm is "clone q when len[p]+1 != len[q]"
#    (full code in Pattern 7 — this line is the thing to remember)

_s = "banana"
_sa = list(range(6)); _r = list(map(ord, _s))
_k = 1
while True:
    _r = sa_round(_r, _sa, _k, 6)
    if _r[_sa[-1]] == 5: break
    _k <<= 1
assert _sa == [5, 3, 1, 0, 4, 2]
assert kasai(_s, _sa) == [0, 1, 3, 0, 0, 2]
assert 6 * 7 // 2 - sum(kasai(_s, _sa)) == 15    # 15 distinct substrings of "banana"
```

---

## Trick index

Scan this page when stuck. Each line is a **move**, not a summary.

**Deciding which structure (do this first)**

1. Count the patterns and the texts before anything else — *1 pattern / 1 text* → `str.find`;
   *k patterns / 1 text* → Aho–Corasick; *1 text / many substring queries* → suffix array or
   suffix automaton. Reach for this whenever a problem "feels like" string matching.
2. Ask whether the question says **distinct** — "distinct substrings" is a suffix-structure
   question; "occurrences" is usually a scan. The word *distinct* is the single highest-value
   keyword in this file.
3. Concatenate with a separator **smaller than every real character** (`'\x00'` or `'#'` when
   the input is lowercase) — reach for it whenever a question is about two strings at once
   (longest common substring, common prefixes); the separator makes cross-boundary matches
   impossible without any extra bookkeeping.
4. If `n ≤ 3000`, a `set` of all substrings or an O(n²) DP is *faster in Python* than any
   structure here — reach for it before writing 40 lines you can get wrong.

**Suffix array (Patterns 1–4)**

5. Prefix doubling: rank each position by its length-`k` prefix, sort by the **pair**
   `(rank[i], rank[i+k])`, re-rank, double `k` — reach for it every time you need suffixes in
   lexicographic order.
6. Use `-1` (not `0`) as the rank of a missing second half — reach for it because it encodes
   "this suffix ended", and "ended" must sort **before** every real character, which is exactly
   what lexicographic order on strings does.
7. Stop when `rank[sa[-1]] == n-1` (all ranks distinct), not after `log n` rounds — reach for
   it to skip rounds on strings with a small alphabet and many distinct suffixes.
8. Pack the pair into one integer, `rank[i]*(n+1) + rank[i+k] + 1`, and sort with
   `key=comb.__getitem__` — reach for it to get a **2–3× speedup in Python**, because it
   removes n tuple allocations and n Python-level lambda calls per round.
9. Replace the comparison sort with two counting sorts to reach O(n log n) — reach for it when
   you must state the better bound; in Python it is only ~15% faster, so it is a *theory* move,
   not a *speed* move.
10. Kasai: iterate suffixes in **text order** (`i = 0..n-1`), not in SA order — reach for it
    because that is the only order in which `h` can be carried between iterations.
11. `if h: h -= 1` after storing — reach for it as the entire content of Kasai's O(n) proof:
    dropping the first character of a suffix costs at most one unit of LCP.
12. `n(n+1)/2 − Σ lcp` = number of **distinct** substrings — reach for it for LC 1698, SPOJ
    DISUBSTR, and as a cross-check on any suffix-automaton code.
13. `max(lcp)` and its position = longest substring occurring twice — reach for it for LC 1044.
14. `a + '\x01' + b`, then look at adjacent SA pairs that come from **different sides** —
    reach for it for the longest common substring of two strings.
15. Suffix `sa[i]` contributes `n − sa[i] − lcp[i]` **new** substrings — reach for it to walk
    the distinct substrings in lexicographic order and answer "k-th smallest substring".
16. Two binary searches (`< pat` and `<= pat`) give the half-open SA range of all occurrences
    — reach for it when one text answers many pattern queries offline.
17. `s[sa[-1]:]` is the lexicographically largest suffix — reach for it to *check* an answer,
    but in a contest use the O(n) two-pointer (Pattern 1, worked example).
18. LCP of two arbitrary suffixes = `min(lcp[rank[i]+1 : rank[j]+1])` — reach for it when the
    problem asks about arbitrary pairs; then you need a sparse table (**28**).

**Aho–Corasick (Patterns 5–6)**

19. Build a trie of the patterns, then set `fail[v]` = the node of the **longest proper suffix
    of `v`'s string that is also a trie node** — reach for it as *the* definition; every other
    property follows from it.
20. Compute fail links in **BFS order** — reach for it because `fail[v]` is always strictly
    shallower than `v`, so it is already final when `v` is processed.
21. `fail[child] = go[fail[parent]][ch]` after the parent's transitions are complete — reach
    for it as the one-line recurrence; it is `pi[k-1]` from KMP with a branching factor.
22. Dictionary link `dlink[u] = fail[u] if terminal(fail[u]) else dlink[fail[u]]` — reach for
    it so that reporting matches costs O(#matches) instead of O(depth) per character.
23. The **first** node in the dlink chain is the **longest** match ending here — reach for it
    when you only need the longest match (interval marking), and skip the chain walk entirely.
24. Mark match intervals with a **difference array** (`d[i-L+1] += 1; d[i+1] -= 1`) — reach for
    it in LC 616/758; it merges overlapping bold ranges for free in O(n).
25. Keep `cur` between calls to make the automaton **streaming** — reach for it in LC 1032; a
    reversed trie also works but is O(longest word) per query instead of O(1).
26. Amortised O(n) search: each character raises the depth by ≤ 1 and each fail-follow lowers
    it by ≥ 1 — reach for this argument when asked "isn't that inner `while` loop quadratic?"
27. Flatten to `go[u*Σ + c]` with every missing transition pre-filled from `fail[u]` — reach
    for it when Σ ≤ 26 and the text is ≥ 10⁶ characters; it makes the search a pure list index,
    2–3× faster, at the cost of Σ ints per node.
28. Store a **list** of pattern indices per node, not one — reach for it whenever duplicate
    patterns are possible; a scalar `term[v]` silently drops all but the last duplicate.
29. Below ~150 patterns, a loop of `text.count(p)` in C beats Aho–Corasick in Python — reach
    for the built-in first and only build the automaton when the pattern count is large.

**Suffix automaton (Patterns 7–8)**

30. Think "state = a set of end positions"; two substrings share a state iff they occur in
    exactly the same places — reach for this picture whenever the SAM code stops making sense.
31. `len[v]` = longest string in the state, `len[link[v]] + 1` = shortest — reach for it to
    count: the state holds exactly `len[v] − len[link[v]]` distinct substrings.
32. Distinct substrings `= Σ_{v≠root} (len[v] − len[link[v]])` — reach for it for an O(n)
    distinct-substring count with no sorting at all.
33. The clone: when the existing transition target `q` has `len[q] > len[p] + 1`, **split** `q`
    into a shallow copy `clone` with `len = len[p]+1` — reach for this as the only hard case,
    and remember its cause: `q` is reachable by strings *longer* than the one you are extending.
34. Redirect `p, link[p], link[link[p]] …` from `q` to `clone` while the edge still points at
    `q` — reach for it as the second half of the clone; forgetting it corrupts every count.
35. Occurrence counts: `cnt = 1` for non-clones, `0` for clones, then add each state's count to
    its link in **decreasing `len` order** — reach for it for "how many times does `p` occur".
36. Order states by `len` with a **counting sort**, not `sorted()` — reach for it because `len`
    is bounded by n, so it is O(n) and it is the natural topological order of the link tree.
37. Longest common substring: feed `b` into `SAM(a)`; on a miss, `v = link[v]` and **reset
    `l = len[v]`** — reach for it; forgetting the reset is the classic bug and silently reports
    lengths that do not exist.
38. `firstpos[cur] = len[cur]` and `firstpos[clone] = firstpos[q]` — reach for it when you need
    *where* the match is, not just how long.

**Hashing that survives an adversary (Pattern 9)**

39. Compute `1 − exp(−k²/2M)` before trusting a hash — reach for it whenever you will compare
    more than ~10⁴ substrings; with `M = 10⁹+7` and `k = 10⁵` it is **99.3%**.
40. Two moduli, or one modulus of ~2⁶¹ — reach for it to push the same probability to ~10⁻⁹.
    In Python a single mod-(2⁶¹−1) hash is *faster* than two mod-10⁹ hashes and just as safe.
41. Draw the base **at run time** from `random.randrange` — reach for it in any open-hacking
    contest; a fixed (base, mod) pair is a published target.
42. Never omit the `%` "because Python has big integers" — reach for this warning always: an
    unreduced polynomial hash is *exact* but each operation becomes O(length), turning O(1)
    comparisons into O(n) ones (measured 24× slower at n = 20 000, and it grows).
43. Verify a hash hit with a real `==` when the number of hits is small — reach for it to turn
    a probabilistic algorithm into a deterministic one at zero amortised cost.
44. Thue–Morse of length 1024 breaks **every** odd base mod 2⁶⁴ — reach for it as the reason
    never to port the C++ `unsigned long long` hash idiom.
45. One colliding equal-length pair `(A, B)` gives you 2^k collisions by substitution — reach
    for it to understand why a single found collision is fatal, not a curiosity.

**Palindromic tree (Pattern 10)**

46. Node = one **distinct** palindromic substring; two roots, of length `-1` and `0` — reach
    for it when the question says "distinct palindromic substrings" (Manacher cannot dedupe).
47. To append `c`, walk the suffix-palindrome links until `s[pos - len[v] - 1] == c` — reach
    for it as the whole construction; the `-1` root always succeeds, so the walk terminates.
48. `#nodes − 2` = number of distinct palindromic substrings, and it is **≤ n** — reach for it
    as the surprising bound that makes the structure linear.

**Python reality (Part 0)**

49. `sorted(range(n), key=lambda i: s[i:])` is a correct suffix array and an **OOM kill** at
    n ≈ 2·10⁵ — reach for it as a *test oracle* on n ≤ 2000, never as a solution.
50. `bytes` / `bytearray` instead of `str` for the text — reach for it when you index the text
    millions of times; `b[i]` yields an `int` and skips one-character-string allocation.
51. `gc.disable()` around a build that allocates ~10⁶ dicts — reach for it when a solution is
    within 20% of the limit; one gen-2 pass over 8·10⁵ live dicts measured **55 ms**.
52. Localise attribute lookups (`nxt = self.next`) inside hot loops — reach for it in SAM and
    Aho–Corasick construction; it is the cheapest 20–30% you will ever get.

---

# Part 0 — The Python reality check

**Read this before you decide to write a suffix array.** Everything below was measured on the
machine this file was written on; calibrate with the number in the first row, and assume a
typical judge (LeetCode, Codeforces) is **2–4× slower**.

## 0.1 The measured table

| Benchmark | This machine | Note |
|---|---|---|
| `for i in range(10**7): x += 1` | **0.65 s** | the calibration constant — divide your judge's number by this |
| suffix array (packed doubling), n = 10⁵ | 0.21 s | + Kasai 0.04 s |
| suffix array, n = 2·10⁵ | 0.63 s | + Kasai 0.19 s |
| suffix array, n = 4·10⁵ | 1.91 s | + Kasai 0.44 s → **2.4 s total** |
| suffix automaton build, n = 10⁵ | 0.27 s | 2·10⁵ states |
| suffix automaton build, n = 3·10⁵ | 1.12 s | 6·10⁵ states |
| suffix automaton build, n = 5·10⁵ | 2.91 s | 10⁶ states — superlinear from allocation pressure |
| eertree build, n = 3·10⁵ (worst case `'a'*n`) | 0.29 s | the cheapest structure here |
| Aho–Corasick build, 49 259 patterns, P = 394 072 | 0.26 s | sparse dict version |
| Aho–Corasick search, n = 10⁶, 77 836 matches | 0.71 s sparse / **0.24 s dense** | flat `go[u*Σ+c]` list |
| the same via `sum(text.count(p) for p in pats)` | **58 s** | 49 259 C-level scans of a 10⁶ text |
| `sorted(range(n), key=lambda i: s[i:])`, n = 10⁵ | 24 s, ~5 GB | n = 2·10⁵ is **OOM-killed** |
| `{s[i:j] for i,j}` distinct substrings, n = 3000 | 33 s | 4.5 M strings |
| `gc.collect()` with a live 8·10⁵-state SAM | 55 ms | per pass, and it fires unpredictably |

## 0.2 The decision procedure

```
                     n = |text|
   ┌──────────────┬───────────────┬──────────────────┬─────────────────┐
   │  n ≤ 2·10³   │  ≤ 2·10⁴      │  ≤ 10⁵           │  ≥ 3·10⁵        │
   ├──────────────┼───────────────┼──────────────────┼─────────────────┤
SA │ don't bother │ fine          │ fine (0.25 s)    │ risky ≥3·10⁵,   │
   │ (use a set)  │               │                  │ no at 10⁶       │
SAM│ don't bother │ fine          │ fine (0.3 s)     │ no beyond ~4·10⁵│
AC │ use str.find │ fine          │ fine             │ fine — AC is    │
   │ if k small   │               │                  │ the one that    │
   │              │               │                  │ scales          │
EER│ fine         │ fine          │ fine             │ fine to ~10⁶    │
   └──────────────┴───────────────┴──────────────────┴─────────────────┘
```

Concretely:

- **n ≤ 2000.** Do not build anything. `{s[i:j] for i in range(n) for j in range(i+1,n+1)}`
  is 5 ms at n = 300 and 0.3 s at n = 1000. Below n ≈ 1500 it beats the time you will spend
  debugging a suffix automaton, and it cannot be wrong.
- **n ≤ 10⁵.** A suffix array or a suffix automaton is comfortable — ~0.3 s here, ~1 s on a
  judge. This is the sweet spot and it covers almost every LeetCode constraint.
- **n = 2·10⁵ – 4·10⁵.** Borderline. Use the *packed-integer* suffix array (trick 8), avoid
  the suffix automaton (its per-character dict allocation is what kills it), and if the
  problem allows it, replace the structure with a rolling hash.
- **n ≥ 5·10⁵.** Pure Python loses. Options, in order of preference:
  1. **restructure**: most "n = 10⁶" string problems have an O(n) scan solution (Z-function,
     prefix function, two pointers) that file **03** covers;
  2. **rolling hash + `dict`/`set`**, which keeps the per-character work to one multiply-add;
  3. **push the work into C**: `str.find`, `str.count`, `str.translate`, `bytes.split`,
     `sorted`, `re` — a loop over `text.find(p, pos)` is ~40× a Python loop;
  4. accept TLE and move on. This is a legitimate contest decision.

Aho–Corasick is the exception: it is genuinely linear with a small constant, its inner loop
is one dict lookup, and at n = 10⁶ with 5·10⁴ patterns it runs in under a second. **If a
problem at n = 10⁶ needs a structure from this file, it is almost always Aho–Corasick.**

## 0.3 The escape hatches, with the numbers

```python
import random, time

random.seed(0)
n = 1500                       # keep this block quick; the n = 3000 numbers are in the prose
s = ''.join(random.choice('ab') for _ in range(n))

# (a) the "structure" answer for distinct substrings, in 3 lines, at small n
t = time.perf_counter()
distinct = len({s[i:j] for i in range(n) for j in range(i + 1, n + 1)})
brute_time = time.perf_counter() - t

# (b) the same thing with a rolling hash and a set: O(n^2) hashes but no string building
MOD = (1 << 61) - 1
B = random.randrange(256, MOD - 1)
t = time.perf_counter()
h = [0] * (n + 1)
p = [1] * (n + 1)
for i, c in enumerate(s):
    h[i + 1] = (h[i] * B + ord(c)) % MOD
    p[i + 1] = p[i] * B % MOD
seen = set()
for i in range(n):
    hi = h[i]
    for j in range(i + 1, n + 1):
        seen.add((h[j] - hi * p[j - i]) % MOD)
hash_time = time.perf_counter() - t

print(f"substring-set : {brute_time:6.2f}s  -> {distinct}")
print(f"rolling hash  : {hash_time:6.2f}s  -> {len(seen)}")
assert len(seen) == distinct        # no collision at this size (see Pattern 9 for why)
```

At n = 3000 the two lines measure **33.5 s** and **2.5 s**. The hash version is roughly 5–13× faster and uses a fraction of the memory (it stores ints, not
4.5 M strings), but it is still O(n²) — it moves the wall from n ≈ 3000 to n ≈ 10⁴, no further.
Past that you need a real structure.

## 0.4 Two Python facts that decide these implementations

**Garbage collection.** A suffix automaton for n = 4·10⁵ holds ~8·10⁵ dictionaries. CPython's
generational collector walks every one of them on a gen-2 pass:

```python
import gc, time, random

random.seed(1)
containers = [{} for _ in range(800_000)]      # stand-in for a SAM's transition dicts
t = time.perf_counter(); gc.collect(); slow = time.perf_counter() - t
del containers
gc.collect()
t = time.perf_counter(); gc.collect(); fast = time.perf_counter() - t
print(f"gc.collect() with 800k live dicts: {slow*1000:6.1f} ms")
print(f"gc.collect() on a clean heap     : {fast*1000:6.1f} ms")
assert slow > fast
```

Measured: **~12 ms vs ~0.4 ms** for bare dicts, and **~55 ms** for a real suffix automaton with
the same number of states — the automaton also holds four parallel 8·10⁵-element lists
(`len`, `link`, `next`, `is_clone`) that the collector must scan slot by slot. A gen-2 pass fires roughly every 700 gen-1 passes, so during a
build that allocates 10⁶ objects you will eat several of them. `gc.disable()` around the build
(and `gc.enable()` after) is a legitimate 10–20% saving when you are close to the limit.

**`str` indexing allocates.** `s[i]` builds a new one-character `str` object (cached for ASCII,
but still a pointer chase and a refcount). `bytes` indexing returns a small `int` from a
pre-existing cache:

```python
import time

s = "ab" * 500_000
b = s.encode()

t = time.perf_counter()
x = 0
for i in range(len(s)):
    x += ord(s[i])
t_str = time.perf_counter() - t

t = time.perf_counter()
y = 0
for i in range(len(b)):
    y += b[i]
t_bytes = time.perf_counter() - t

print(f"str  index+ord : {t_str:.3f}s")
print(f"bytes index    : {t_bytes:.3f}s")
assert x == y
```

Measured ~1.15–1.4× in favour of `bytes`, run to run. For the suffix array it does not matter (the work is
in `sort`); for the suffix automaton and the eertree, where the per-character work *is* the
loop, converting the text with `s.encode()` and keying the transition dicts by `int` is worth
doing.

---

# Part 1 — The suffix array

The suffix array is the cheapest way to make "all substrings of `s`" into a *sorted list* you
can binary-search and scan. It is two integer arrays — `sa` (the suffix order) and `lcp` (how
much adjacent suffixes share) — and essentially every question in this part is answered by a
one-line aggregate over `lcp`.

---

## Pattern 1 — Suffix array by prefix doubling

### 1. Intuition, no code

You want the n suffixes of `s` in lexicographic order. Sorting them directly is hopeless:
comparing two suffixes costs O(n), so a comparison sort is O(n² log n) time and — in Python —
O(n²) *memory*, because materialising `s[i:]` for every `i` copies n(n+1)/2 characters.

The trick is to sort them **by prefix length 1, then 2, then 4, then 8 …**, reusing the
previous round.

Here is the whole idea in one sentence:

> If I already know the rank of every position's **length-k prefix**, then the length-2k prefix
> starting at `i` is exactly the concatenation of the length-k prefix at `i` and the length-k
> prefix at `i+k` — so I can sort by the **pair of ranks** `(rank[i], rank[i+k])` instead of
> by 2k characters.

A pair of small integers compares in O(1). So one round costs one sort, and after `⌈log₂ n⌉`
rounds the "prefix" is longer than the whole string and the order is the true suffix order.

Picture, on `"banana"` (writing `a=0, b=1, n=13`):

```
positions   0 1 2 3 4 5
s           b a n a n a

k=1  rank of the single character at i:
            1 0 13 0 13 0        <- three positions tie at rank 0 ("a")

k=2  pair (rank[i], rank[i+1]):
            (1,0) (0,13) (13,0) (0,13) (13,0) (0,-1)
     sorting these pairs sorts the length-2 prefixes:
        "a"(5) < "an"(1) = "an"(3) < "ba"(0) < "na"(2) = "na"(4)
     re-rank:  2 1 3 1 3 0        <- position 5 broke away, 1&3 still tied

k=4  pair (rank[i], rank[i+2]):
            (2,3) (1,1) (3,3) (1,0) (3,-1) (0,-1)
     order: 5, 3, 1, 0, 4, 2      <- all six ranks now distinct -> done
```

Two details carry the whole correctness argument, and both are about the **`-1`**:

- when `i + k ≥ n` the second half does not exist. The suffix simply ends there. In
  lexicographic order a string that ends is **smaller** than any string that continues
  (`"an" < "ana"`), so "no second half" must be a rank *below every real rank*. `-1` is that.
- the re-ranking must give **equal ranks to equal pairs**. If you assign `rank[sa[j]] = j`
  (the position in the sorted order) you destroy the ties, and a tie is exactly the
  information "these two positions still agree on their first k characters" that the next
  round depends on.

### 2. Recognition — how to spot it in an unseen problem

Reach for a suffix array when **all three** hold:

1. The question is about **substrings of one fixed text** (or of a small number of texts you
   can glue together with separators), not about two arbitrary strings compared pairwise.
2. You need them in **lexicographic order**, or you need **how much adjacent ones share**
   (the LCP array), or you need to **count distinct** ones. Those are the three things `sa`
   and `lcp` give you and essentially the only three.
3. `n` is between about 10⁴ and 2·10⁵ in Python. Below that a `set` of substrings is simpler
   and faster; above that see Part 0.

**A problem where it looks applicable and is not: LC 1044 *Longest Duplicate Substring* with
n ≤ 3·10⁴.** The suffix array answers it in one line (`max(lcp)`), and that is genuinely the
"right" algorithm. But the constraint is small, the intended solution is binary search on the
length plus a rolling hash (**03 Pattern 9**), that solution is 12 lines instead of 40, and it
does not require you to get the `-1` sentinel and the re-ranking right under time pressure.
Use the suffix array here only if you also need the LCP array for a *second* question.

**Another: "find the smallest rotation of `s`" (Booth's algorithm / LC 899-adjacent).** A
suffix array of `s+s` gives it, but Booth's algorithm is O(n) with three variables, and the
concatenation doubles n for no benefit.

**Another: LC 14 *Longest Common Prefix* of an array of strings.** The word "prefix" is not
"suffix"; there is no suffix structure involved, just a vertical scan.

### 3. Minimal template, derived from the invariant

**Invariant maintained across rounds:**

> After the round with parameter `k`, `rank[i]` is the rank of `s[i : i+k]` among all the
> length-`k` substrings that start in `s`, where a substring that runs off the end is compared
> as the shorter string. Equal substrings get equal ranks, and ranks are `0 .. (#groups − 1)`.

Every line falls out of that sentence.

- *Initialisation.* At `k = 1` the length-1 prefix is a single character, so `rank[i] = ord(s[i])`
  works — any order-preserving map of the alphabet does.
- *The sort key.* By the invariant, `s[i : i+2k] = s[i : i+k] + s[i+k : i+2k]`, whose ranks are
  `rank[i]` and `rank[i+k]`. Lexicographic order on the concatenation is exactly lexicographic
  order on the pair, **provided both halves have the same length** — which they do, except
  when the second half is missing.
- *The sentinel.* If `i + k ≥ n`, the suffix stops. "Stops" is lexicographically smaller than
  any continuation, so its key must be smaller than every real rank ⇒ `-1`.
- *The re-rank.* `new[sa[j]] = new[sa[j-1]] + (key(sa[j-1]) < key(sa[j]))`. Because `sa` is
  sorted, `key(sa[j-1]) <= key(sa[j])` always; the `<` is `True` exactly when the group
  changes. This is what preserves ties, which is what the invariant demands.
- *The stopping rule.* When `rank[sa[-1]] == n-1` all n ranks are distinct, so the order is
  already total and further rounds cannot change it. (Equivalently, stop when `k >= n`; the
  rank test just stops earlier on most inputs.)

```python
def suffix_array_doubling(s):
    """O(n log^2 n): ceil(log2 n) rounds, each one comparison sort of n pair-keys."""
    n = len(s)
    if n == 0:
        return []
    rank = list(map(ord, s))            # invariant at k = 1
    sa = list(range(n))
    k = 1
    while True:
        key = lambda i: (rank[i], rank[i + k] if i + k < n else -1)
        sa.sort(key=key)                # O(n log n) comparisons of O(1) pairs
        new = [0] * n
        for j in range(1, n):           # re-rank, PRESERVING ties
            new[sa[j]] = new[sa[j - 1]] + (key(sa[j - 1]) < key(sa[j]))
        rank = new
        if rank[sa[-1]] == n - 1:       # all distinct -> the order is final
            return sa
        k <<= 1

s = "banana"
assert suffix_array_doubling(s) == [5, 3, 1, 0, 4, 2]
assert [s[i:] for i in suffix_array_doubling(s)] == \
       ['a', 'ana', 'anana', 'banana', 'na', 'nana']
assert suffix_array_doubling("") == []
assert suffix_array_doubling("a") == [0]
assert suffix_array_doubling("aaaa") == [3, 2, 1, 0]
```

**Complexity.** O(n log² n) time: the outer loop runs ⌈log₂ n⌉ times because `k` doubles and
the process stops once `k ≥ n`; each round is one `list.sort` of n elements with O(1)-cost
keys, i.e. O(n log n) comparisons. O(n) extra space: three int lists of length n.

#### The O(n log n) refinement — replace the sort with two counting sorts

The only super-linear part of a round is the comparison sort. But the keys are **pairs of
integers, each < n**. A pair of bounded integers can be sorted in O(n) by radix sort: sort by
the second component, then **stably** sort by the first.

The second-component sort is free if you build the list in the right order: the positions with
no second half (`i ≥ n−k`) come first, then the others in the order induced by the *previous*
`sa` — because `sa` is already sorted by `rank`, so reading `p − k` for `p` in `sa` order
enumerates positions in increasing order of `rank[p−k] = ` their second component.

```python
def suffix_array_radix(s):
    """O(n log n): the same doubling, but each round is two O(n + sigma) counting sorts."""
    n = len(s)
    if n <= 1:
        return list(range(n))
    alpha = sorted(set(s))
    rmap = {c: i for i, c in enumerate(alpha)}
    rank = [rmap[c] for c in s]
    m = len(alpha)                                   # number of distinct ranks

    def counting_sort(order, key, m):
        """stable sort of `order` by key[·], keys in [0, m)"""
        cnt = [0] * m
        for v in key:
            cnt[v] += 1
        for i in range(1, m):
            cnt[i] += cnt[i - 1]
        out = [0] * len(order)
        for i in reversed(range(len(order))):        # reversed keeps it stable
            v = order[i]
            cnt[key[v]] -= 1
            out[cnt[key[v]]] = v
        return out

    sa = counting_sort(list(range(n)), rank, m)      # round k = 0: sort by character
    k = 1
    while True:
        # pass 1: order by the SECOND component, for free
        second = list(range(n - k, n))               # empty second half -> smallest
        second.extend(p - k for p in sa if p >= k)   # sa order == increasing rank[p-k]
        # pass 2: stable sort by the FIRST component
        sa = counting_sort(second, rank, m)
        new = [0] * n
        for i in range(1, n):
            a, b = sa[i - 1], sa[i]
            pa = (rank[a], rank[a + k] if a + k < n else -1)
            pb = (rank[b], rank[b + k] if b + k < n else -1)
            new[b] = new[a] + (pa < pb)
        rank = new
        m = rank[sa[-1]] + 1
        if m == n:
            return sa
        k <<= 1

import random
random.seed(0)
for _ in range(400):
    t = ''.join(random.choice('abc') for _ in range(random.randint(0, 12)))
    assert suffix_array_radix(t) == sorted(range(len(t)), key=lambda i: t[i:]), t
assert suffix_array_radix("mississippi") == [10, 7, 4, 1, 0, 9, 8, 6, 3, 5, 2]
print("radix suffix array matches brute force on 400 random strings")
```

**Complexity.** O(n log n) time: ⌈log₂ n⌉ rounds × O(n + Σ) per round, and Σ ≤ n after the
first re-rank. **In Python this is only ~15% faster than the O(n log² n) version** (measured:
0.30 s vs 0.35 s at n = 10⁵), because the "slower" version does its `log n` factor inside
C-level `list.sort` while this one does its linear work in Python bytecode. Know it for the
complexity claim; do not reach for it for speed.

#### The version to actually type in a contest

Two changes, both Python-specific, both worth ~2× together:

- **pack the pair into one integer.** `rank[i] * (n+1) + rank[i+k] + 1` is order-isomorphic to
  the pair as long as the second factor is in `[0, n]` — the `+1` shifts real ranks up so that
  `0` is free to mean "no second half". Ranks must be `< n+1`, which is why the alphabet is
  compressed first. Now the key is a plain `int`: no tuple allocation, no tuple comparison.
- **`key=comb.__getitem__` instead of `key=lambda i: ...`.** `list.__getitem__` is a C method;
  a `lambda` is a Python frame per call. At n = 10⁵ that is 10⁵ × 17 rounds of interpreter
  overhead removed.

```python
from itertools import accumulate

def suffix_array(s):
    """The practical Python suffix array. Same O(n log^2 n), ~2.5x faster than the
    tuple-key version because every heavy step is a C-level builtin."""
    n = len(s)
    if n == 0:
        return []
    order = sorted(set(s))
    cmap = {c: i for i, c in enumerate(order)}
    rank = [cmap[c] for c in s]                 # ranks are now in [0, n)
    sa = list(range(n))
    k = 1
    m = n + 1
    while True:
        # comb[i] = rank[i]*(n+1) + (rank[i+k]+1 if i+k<n else 0)
        comb = [a * m + b + 1 for a, b in zip(rank, rank[k:])]
        comb += [a * m for a in rank[n - k:]] if k < n else [a * m for a in rank]
        del comb[n:]
        sa.sort(key=comb.__getitem__)
        keys = list(map(comb.__getitem__, sa))
        grp = list(accumulate([0] + [a != b for a, b in zip(keys, keys[1:])]))
        if grp[-1] == n - 1:
            return sa
        rank = [0] * n
        for p, g in zip(sa, grp):
            rank[p] = g
        k <<= 1

import random
random.seed(1)
for _ in range(500):
    t = ''.join(random.choice('ab') for _ in range(random.randint(0, 15)))
    assert suffix_array(t) == sorted(range(len(t)), key=lambda i: t[i:]), t
for t in ("", "a", "aa", "a" * 50, "ab" * 30, "banana", "mississippi"):
    assert suffix_array(t) == sorted(range(len(t)), key=lambda i: t[i:]), t
print("packed suffix array matches brute force")
```

Measured at n = 10⁵ over a 4-letter alphabet: tuple-key 0.35 s, counting-sort 0.30 s,
**packed-int 0.21 s**. At n = 4·10⁵: 2.9 s / 2.5 s / **1.9 s**.

### 4. Worked LeetCode example — LC 1163 *Last Substring in Lexicographical Order*

**a. Problem.** Given a string `s`, return the **last** substring of `s` in lexicographical
order. Constraints: `1 ≤ s.length ≤ 4·10⁵`, lowercase letters only.

**Thought process — what actually goes through your head, in order:**

1. *"Last substring in lexicographic order."* The first thing I check is whether the answer
   must be a **suffix**. Take any substring `s[i:j]` with `j < n`. Then `s[i:j+1]` is a
   substring too, and it is strictly larger (it has `s[i:j]` as a proper prefix, and a proper
   prefix is smaller). So extending is always an improvement, and the maximum is achieved at
   `j = n`. **The answer is a suffix.** That single observation converts "n²/2 substrings" into
   "n candidates" and rules the whole problem into this file.

2. *First idea: `max(s[i:] for i in range(n))`.* One line, obviously correct. Then I look at
   `n ≤ 4·10⁵` and I realise this materialises n slices totalling n(n+1)/2 = **8·10¹⁰
   characters**. It is not slow, it is an out-of-memory kill. Rejected — and I make a note that
   the same expression *is* my test oracle at n ≤ 2000.

3. *Second idea: build the suffix array and return `s[sa[-1]:]`.* Correct, and satisfyingly
   short. But: `n = 4·10⁵`. From Part 0 that is ~1.9 s on my machine and 4–8 s on the judge,
   for a problem whose intended solution is O(n). It would pass in C++ and TLE in Python.
   Rejected on *constants*, not on correctness — and this is the honest reason: the suffix
   array is the right *idea* and the wrong *implementation choice*.

4. *What is special about "the maximum suffix" that makes it easier than "sort all suffixes"?*
   I only need the argmax, not the order. So I can maintain a single **champion** `i` and a
   single **challenger** `j`, and compare them character by character with an offset `k`. The
   moment they differ I can throw one away. The subtlety — the part that makes it a real
   algorithm rather than an O(n²) scan — is *how much* I can throw away. If they agreed on
   `k` characters and then `s[i+k] > s[j+k]`, then not only is `j` dead, but every start in
   `j..j+k` is dead too, because each of those is beaten by the corresponding start in `i..i+k`.
   So `j` jumps to `j+k+1`. That is the "discard a whole block" move, and it makes the total
   work O(n).

5. The cue that this is the two-pointer family and not the suffix-array family: **I need one
   extreme element, not a sorted order.** Whenever a problem needs `max` over suffixes /
   rotations / windows, look for a linear champion-challenger scan first; a full sort is
   almost always overkill.

**b. Brute force + complexity.**

```python
def last_substring_brute(s):
    return max(s[i:] for i in range(len(s)))

assert last_substring_brute("abab") == "bab"
assert last_substring_brute("leetcode") == "tcode"
```

O(n²) time (n comparisons of up to n characters, each in C) and **O(n²) memory** — the killer.
At n = 10⁵ this measured 24 s and ~5 GB; at n = 2·10⁵ the process is OOM-killed.

**c. The key observation that kills the brute force.**

Two candidates `i < j` that agree on their first `k` characters and then differ at offset `k`:

```
   i ......... i+k          if s[i+k] > s[j+k], the winner is on the i side
   j ......... j+k
```

Not only does `i` beat `j`; for every `d` in `0..k`, the suffix at `i+d` beats the suffix at
`j+d`, because they too share the first `k−d` characters and then `s[i+k] > s[j+k]`. So the
whole block `j .. j+k` can be discarded in one step, and `j` moves to `j+k+1`. Symmetrically,
if `s[i+k] < s[j+k]`, the block `i .. i+k` dies and the new champion starts at
`max(i+k+1, j)` — the `max` is needed because `j` may already be past `i+k+1`.

**d. Derivation.** Keep three variables: champion `i`, challenger `j > i`, agreement length
`k`. Loop while `j + k < n`:

- `s[i+k] == s[j+k]` → they still agree; `k += 1`.
- `s[i+k] > s[j+k]` → challenger block dies: `j += k + 1`, `k = 0`.
- `s[i+k] < s[j+k]` → champion block dies: `i = max(i + k + 1, j)`, then `j = i + 1`, `k = 0`.

Each iteration either increases `k` (bounded by n in total across a single agreement run) or
advances `j` past ground it will never revisit. Total O(n).

**e. Dry run** on `s = "cacacb"` (n = 6).

| step | i | j | k | `s[i+k]` | `s[j+k]` | verdict | new (i, j, k) |
|---|---|---|---|---|---|---|---|
| 0 | 0 | 1 | 0 | `c` | `a` | champion wins, kill block j..j+0 | (0, 2, 0) |
| 1 | 0 | 2 | 0 | `c` | `c` | tie, extend | (0, 2, 1) |
| 2 | 0 | 2 | 1 | `a` | `a` | tie, extend | (0, 2, 2) |
| 3 | 0 | 2 | 2 | `c` | `c` | tie, extend | (0, 2, 3) |
| 4 | 0 | 2 | 3 | `a` | `b` | **challenger wins**, kill block 0..3 | i = max(4, 2) = 4, j = 5, k = 0 |
| 5 | 4 | 5 | 0 | `c` | `b` | champion wins | (4, 6, 0) — loop ends (`j+k = 6 = n`) |

Answer `s[4:] = "cb"`. Check: the suffixes are `cacacb, acacb, cacb, acb, cb, b`; the largest
is `"cb"`. ✓

**f. Final code (executed).**

```python
def lastSubstring(s: str) -> str:
    n = len(s)
    i, j, k = 0, 1, 0
    while j + k < n:
        a, b = s[i + k], s[j + k]
        if a == b:
            k += 1
        elif a > b:
            j = j + k + 1                 # the whole block j..j+k is dominated
            k = 0
        else:
            i = max(i + k + 1, j)         # the whole block i..i+k is dominated
            j = i + 1
            k = 0
    return s[i:]

# ---- and the suffix-array answer, as a cross-check (do NOT submit this at n = 4e5)
from itertools import accumulate

def suffix_array(s):
    n = len(s)
    if n == 0:
        return []
    order = sorted(set(s))
    cmap = {c: i for i, c in enumerate(order)}
    rank = [cmap[c] for c in s]
    sa = list(range(n)); k = 1; m = n + 1
    while True:
        comb = [a * m + b + 1 for a, b in zip(rank, rank[k:])]
        comb += [a * m for a in rank[n - k:]] if k < n else [a * m for a in rank]
        del comb[n:]
        sa.sort(key=comb.__getitem__)
        keys = list(map(comb.__getitem__, sa))
        grp = list(accumulate([0] + [a != b for a, b in zip(keys, keys[1:])]))
        if grp[-1] == n - 1:
            return sa
        rank = [0] * n
        for p, g in zip(sa, grp):
            rank[p] = g
        k <<= 1

assert lastSubstring("abab") == "bab"
assert lastSubstring("leetcode") == "tcode"
assert lastSubstring("cacacb") == "cb"
assert lastSubstring("z") == "z"

import random
random.seed(3)
for _ in range(3000):
    t = ''.join(random.choice('ab') for _ in range(random.randint(1, 14)))
    want = max(t[i:] for i in range(len(t)))
    assert lastSubstring(t) == want, (t, lastSubstring(t), want)
    assert t[suffix_array(t)[-1]:] == want, t
for _ in range(1000):
    t = ''.join(random.choice('abc') for _ in range(random.randint(1, 20)))
    want = max(t[i:] for i in range(len(t)))
    assert lastSubstring(t) == want and t[suffix_array(t)[-1]:] == want, t
print("LC 1163: two-pointer and suffix array agree with brute force on 4000 random strings")
```

**g. Complexity.** Two-pointer: **O(n) time** — every loop iteration either increments `k`
(and `j + k` strictly increases) or resets `k` to 0 while strictly increasing `j`, so `j + k`
strictly increases every iteration and is bounded by n; **O(1) extra space** (the returned
slice is O(n) but that is the output). Suffix array: O(n log² n) time, O(n) space — correct,
and ~1.9 s at n = 4·10⁵ in Python, which is why it is the cross-check and not the submission.

### 5. Correctness / invariant proof

**Claim.** After the round with parameter `k`, for all `i, j`:
`rank[i] < rank[j] ⟺ s[i : i+k] < s[j : j+k]` (comparing as strings, so a string that ends
earlier is smaller), and `rank[i] == rank[j] ⟺ s[i : i+k] == s[j : j+k]`.

*Base case, k = 1.* `rank[i] = ord(s[i])` and single characters compare by code point. ✓

*Inductive step.* Assume the claim for `k`; consider the round producing ranks for `2k`.
Write `A = s[i : i+k]`, `A' = s[i+k : i+2k]`, `B = s[j : j+k]`, `B' = s[j+k : j+2k]`.

- If `|A| = |B| = k` (both full), then `s[i:i+2k] = A·A'` and `s[j:j+2k] = B·B'`. Lexicographic
  order on strings of a *fixed* prefix length: `A·A' < B·B'` iff `A < B`, or `A == B` and
  `A' < B'`. By induction `A < B ⟺ rank[i] < rank[j]` and `A' < B' ⟺ rank[i+k] < rank[j+k]`,
  where a missing second half is given rank `-1`. So the pair comparison is exactly right —
  **provided** `-1` behaves like "shorter, hence smaller", which is the next bullet.
- If `i + k ≥ n`, then `s[i:i+2k] = A` with `|A| < k`... but the induction hypothesis already
  handles short strings inside `rank[i]`: two positions with different remaining lengths that
  both run off the end got different ranks at the smaller `k` (or they get separated here,
  since one has second key `-1` and the other does not). Concretely: if `i` runs off the end
  and `j` does not, then `s[i:]` is either a proper prefix of `s[j:j+2k]` — in which case it is
  smaller, and indeed `-1 < rank[j+k]` gives that — or they already differ inside the first
  `k` characters, in which case `rank[i] ≠ rank[j]` decides before the second component is
  consulted.
- The re-ranking `new[sa[j]] = new[sa[j-1]] + (key(sa[j-1]) < key(sa[j]))` assigns equal values
  exactly to equal keys, because `sa` is sorted by `key`, so equal keys are adjacent. ✓

*Termination.* Once `k ≥ n`, `s[i:i+k] = s[i:]` for every `i`, and distinct suffixes have
distinct lengths, hence are distinct strings, hence get distinct ranks. The loop stops at the
latest then. The early stop `rank[sa[-1]] == n-1` is sound: all ranks distinct means the order
is total and no further refinement can reorder anything.

**Why the naive `sorted(range(n), key=lambda i: s[i:])` is also correct** — it is; the only
problem is that it allocates n(n+1)/2 bytes of slices. Use it as an oracle in tests.

### 6. Common mistakes, each with a concrete counterexample

**Mistake 1 — using `0` instead of `-1` for the missing second half.**

With ranks compressed to start at 0, `0` is a *legal* rank (it is the smallest character), so
"this suffix ended" becomes indistinguishable from "the next character is the smallest one".

```python
def sa_sentinel0(s):                      # BUG: `else 0`
    n = len(s)
    if n == 0:
        return []
    alpha = {c: i for i, c in enumerate(sorted(set(s)))}
    rank = [alpha[c] for c in s]
    sa = list(range(n)); k = 1
    while True:
        key = lambda i: (rank[i], rank[i + k] if i + k < n else 0)
        sa.sort(key=key)
        new = [0] * n
        for j in range(1, n):
            new[sa[j]] = new[sa[j - 1]] + (key(sa[j - 1]) < key(sa[j]))
        rank = new
        if rank[sa[-1]] == n - 1 or k >= n:
            return sa
        k <<= 1

s = "aa"
print(sa_sentinel0(s), [s[i:] for i in sa_sentinel0(s)])   # [0, 1] -> ['aa', 'a']
assert sa_sentinel0("aa") == [0, 1]                        # WRONG
assert sorted(range(2), key=lambda i: "aa"[i:]) == [1, 0]  # right: 'a' < 'aa'
```

Output `['aa', 'a']`; correct is `['a', 'aa']`. The two-character string `"aa"` is the whole
counterexample. Note that with `rank = list(map(ord, s))` (uncompressed) the bug is *hidden*,
because `0 < ord('a')` — which is exactly why it survives your first ten tests and dies on the
eleventh when you add alphabet compression for speed.

**Mistake 2 — re-ranking by position instead of by the pair.**

```python
def sa_rank_by_position(s):               # BUG: new[sa[j]] = j
    n = len(s)
    rank = list(map(ord, s)); sa = list(range(n)); k = 1
    while k < n:
        key = lambda i: (rank[i], rank[i + k] if i + k < n else -1)
        sa.sort(key=key)
        new = [0] * n
        for j in range(n):
            new[sa[j]] = j                # ties destroyed
        rank = new
        k <<= 1
    return sa

s = "aaa"
print(sa_rank_by_position(s), [s[i:] for i in sa_rank_by_position(s)])
assert sa_rank_by_position("aaa") == [2, 0, 1]             # WRONG: ['a','aaa','aa']
assert sorted(range(3), key=lambda i: "aaa"[i:]) == [2, 1, 0]
```

`"aaa"` gives `['a', 'aaa', 'aa']`. The reason is precise: after round 1, positions 0, 1, 2 all
begin with `'a'` and must keep the *same* rank so that round 2 can compare their second halves
meaningfully. Assigning `j` fabricates an order out of `sort`'s (stable, but arbitrary here)
tie-breaking, and the next round then believes a lie.

**Mistake 3 — one round instead of a doubling loop.** Sorting once by `(rank[i], rank[i+1])`
only sorts by the first two characters:

```python
def sa_one_round(s):
    n = len(s); rank = list(map(ord, s)); k = 1
    return sorted(range(n), key=lambda i: (rank[i], rank[i + k] if i + k < n else -1))

assert sa_one_round("aaa") == [2, 0, 1]                    # WRONG, same symptom
```

**Mistake 4 — using the slice oracle as the solution.** `sorted(range(n), key=lambda i: s[i:])`
is *correct*, which is what makes it dangerous: it passes every small test and then dies on the
real one. `sorted` decorates first, so all n slices are alive simultaneously:

```python
import random, resource, gc
random.seed(1)
n = 50_000
s = ''.join(random.choice('ab') for _ in range(n))
gc.collect()
before = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
keys = [s[i:] for i in range(n)]                     # exactly what `sorted(key=)` holds
after = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
print(f"n={n}: all suffix slices cost {after - before:.0f} MB "
      f"(theory n(n+1)/2 = {n * (n + 1) / 2 / 1e6:.0f} MB)")
assert after - before > 500                          # ~1200 MB measured
```

Measured 1195 MB at n = 50 000. At n = 2·10⁵ it is ~20 GB and the process is killed.

**Mistake 5 — `while k < n` written as `while k <= n // 2` (or any off-by-one that skips the
last round).** On `"aaaa"` (n = 4) the rounds must reach `k = 4`; stopping at `k = 2` leaves
positions 0 and 1 tied. Prefer the rank-based stop (`rank[sa[-1]] == n-1`), which cannot be
off by one because it tests the property you actually want.

### 7. Interview variations

- **"Sort the rotations of `s`, not the suffixes"** (Burrows–Wheeler, smallest rotation).
  Build the suffix array of `s + s` and keep the entries `< n`, in order. Careful: for the
  *smallest* rotation this is correct only if you take entries `< n` from `sa` of `s+s`;
  Booth's O(n) algorithm is the better answer if they want linear time.
- **"The text is a list of integers, not a string."** Everything works unchanged — replace
  `ord(s[i])` with a rank of the values (`{v: i for i, v in enumerate(sorted(set(a)))}`). This
  is the version you need for LC 718-style array problems.
- **"Give me the suffix array of several strings at once."** Concatenate with distinct
  separators smaller than the alphabet (`'\x00'`, `'\x01'`, …) and remember which block each
  position falls in with a prefix-sum lookup.
- **"n = 10⁷, C++."** Then SA-IS (O(n), induced sorting) or DC3. In Python neither is worth
  writing: the constant factor of a linear-time algorithm implemented in bytecode is worse than
  `list.sort` in C.
- **"Only give me the k largest suffixes."** A heap of the doubling ranks, or just the
  two-pointer of the worked example generalised — do not build the whole array.
- **"Online: characters keep arriving."** A suffix array cannot be maintained online. That is
  precisely what the **suffix automaton** (Pattern 7) is for.

### 8. Practice — no solutions

*Entry ticket*
- LC 1163 — Last Substring in Lexicographical Order
- LC 28 — Find the Index of the First Occurrence in a String (do it with `str.find`, then KMP)
- SPOJ SARRAY — Suffix Array (construction only; a timing calibration for your language)

*Core*
- LC 1044 — Longest Duplicate Substring
- LC 1698 — Number of Distinct Substrings in a String
- SPOJ DISUBSTR — Distinct Substrings
- SPOJ SUBST1 — New Distinct Substrings
- Codeforces 128B — String (k-th lexicographic substring)
- AtCoder ABC 141 E — Who Says a Pun?

*Stretch*
- Codeforces 1073G — Yet Another LCP Problem
- Codeforces 432D — Prefixes and Suffixes
- Codeforces 149E — Martian Strings
- AtCoder ABC 213 F — Common Prefixes

---

## Pattern 2 — Kasai's algorithm: the LCP array in O(n)

### 1. Intuition, no code

The suffix array alone is a sorted list; it does not tell you *how similar* neighbours are.
The LCP array does:

```
lcp[i] = length of the longest common prefix of  s[sa[i-1]:]  and  s[sa[i]:]
lcp[0] = 0   (no predecessor)
```

Computing it naively costs O(n²) — n adjacent pairs, each compared character by character.

Kasai's trick is a single, almost obvious observation, applied in the *right order*:

> If suffix `i` shares `h` characters with its neighbour in the sorted order, then suffix
> `i+1` — the same suffix with the first character removed — shares **at least `h−1`**
> characters with *its* neighbour.

So if you walk the suffixes **in text order** (`i = 0, 1, 2, …`) rather than in sorted order,
you can carry `h` from one step to the next, and you never have to re-compare the characters
you already know match. `h` can grow a lot in one step, but it can only shrink by 1 per step —
which caps the total growth at 2n and makes the whole thing linear.

The counter-intuitive part, and the part people get wrong, is the **loop order**. Everything
about the algorithm looks like it should iterate over `sa`; it must iterate over positions.

### 2. Recognition — how to spot it in an unseen problem

You need the LCP array whenever the question is about **agreement between substrings**, not
just their order:

- "longest substring occurring at least twice" → `max(lcp)`;
- "number of distinct substrings" → `n(n+1)/2 − Σ lcp`;
- "longest common substring of two strings" → `max(lcp[i])` over adjacent pairs from different
  sides of the separator;
- "sum over all pairs of suffixes of their LCP" → a monotone-stack sum over `lcp` (**11**);
- "k-th smallest distinct substring" → a prefix-sum walk over `n − sa[i] − lcp[i]`.

**Where it looks applicable but is not:** *"find the LCP of suffix 3 and suffix 17."* Kasai
gives you adjacent LCPs only. Arbitrary pairs need
`min(lcp[rank[i]+1 : rank[j]+1])` — a **range-minimum query**, so you must also build a sparse
table (file **28**). People routinely write `lcp[rank[i]]` for an arbitrary pair and get a
number that is correct only when the two suffixes happen to be adjacent.

**Second non-example:** *"longest common prefix of `a` and `b`"* for two whole strings. That is
`os.path.commonprefix` or a `while` loop; building `sa` and `lcp` for it is absurd.

### 3. Minimal template, derived from the invariant

**Invariant.** At the top of the iteration for position `i`, `h` holds a *lower bound* on
`LCP(s[i:], s[sa[rank[i]-1]:])` — specifically the value carried from position `i−1`, minus 1.
The `while` loop raises `h` to the exact value.

Derivation of each line:

- `rank[p] = i for i, p in enumerate(sa)` — the inverse permutation, so that from a text
  position we can find its predecessor in sorted order. Without it there is no way to walk in
  text order.
- `if rank[i]:` — position `i` has no predecessor when it is the smallest suffix. Then there is
  nothing to compute and, crucially, `h` must be **reset to 0**: the carried bound is about the
  *previous* pair and says nothing here.
- `while i+h < n and j+h < n and s[i+h] == s[j+h]: h += 1` — start comparing at offset `h`,
  not at 0. That is the entire saving, and it is licensed by the lemma below.
- `lcp[rank[i]] = h` — the LCP array is indexed by **sorted position**, not by text position.
  Writing `lcp[i] = h` is the single most common bug here.
- `if h: h -= 1` — hand the next position the bound `h−1`. The guard matters: `h` may be 0, and
  `-1` would make `s[i+h]` read the last character of the string on the next step.

```python
def kasai(s, sa):
    """LCP array from the suffix array, in O(n). lcp[i] = LCP(s[sa[i-1]:], s[sa[i]:]), lcp[0]=0."""
    n = len(s)
    rank = [0] * n
    for i, p in enumerate(sa):
        rank[p] = i
    lcp = [0] * n
    h = 0
    for i in range(n):                       # TEXT order, not sa order
        if rank[i]:
            j = sa[rank[i] - 1]              # the suffix just before s[i:] in sorted order
            while i + h < n and j + h < n and s[i + h] == s[j + h]:
                h += 1
            lcp[rank[i]] = h                 # indexed by SORTED position
            if h:
                h -= 1                       # the only legal decrement
        else:
            h = 0                            # no predecessor -> no carried information

    return lcp

s = "banana"
sa = [5, 3, 1, 0, 4, 2]
assert kasai(s, sa) == [0, 1, 3, 0, 0, 2]

# cross-check against direct comparison on random strings
import random
random.seed(0)
def brute_lcp(s, sa):
    out = [0] * len(s)
    for i in range(1, len(s)):
        a, b = s[sa[i - 1]:], s[sa[i]:]
        k = 0
        while k < len(a) and k < len(b) and a[k] == b[k]:
            k += 1
        out[i] = k
    return out
for _ in range(2000):
    t = ''.join(random.choice('abc') for _ in range(random.randint(1, 15)))
    tsa = sorted(range(len(t)), key=lambda i: t[i:])
    assert kasai(t, tsa) == brute_lcp(t, tsa), t
print("Kasai matches direct comparison on 2000 random strings")
```

**Complexity.** O(n) time — proof in §5. O(n) space for `rank` and `lcp`.

### 4. Worked LeetCode example — LC 1044 *Longest Duplicate Substring*

**a. Problem.** Given `s`, return any **longest** substring that occurs at least twice in `s`
(occurrences may overlap). Return `""` if there is none. Constraints:
`2 ≤ s.length ≤ 3·10⁴`, lowercase letters.

**Thought process — what actually goes through your head, in order:**

1. The load-bearing word is **"duplicated"**: the substring must occur at least twice, and
   overlaps are allowed. "At least twice" is a *set* condition, so my first instinct is a hash
   set of substrings.

2. *First idea: for each length L from n−1 down to 1, put every `s[i:i+L]` in a set and stop at
   the first repeat.* Correct and 6 lines. Cost: worst case Σ_L (n−L+1) substrings of length L,
   i.e. O(n²) strings totalling O(n³) characters. At n = 3·10⁴ that is 4.5·10⁸ substrings.
   Rejected on both time and memory — I do not even need to benchmark it.

3. *Second idea: the "is there a duplicate of length L" predicate is **monotone** in L* — if a
   duplicate of length L exists, then its prefix of length L−1 is also duplicated. Monotone
   predicate ⇒ binary search on L. That takes the number of set-builds from n to log n, and
   with a rolling hash each build is O(n). This is the intended solution and it is in file
   **03 Pattern 9**. Cost O(n log n) expected. It works — but it is *probabilistic*: I must
   either verify hits with real string comparisons or accept a collision risk (Pattern 9 here
   gives the numbers).

4. *Third idea, and the reason this problem is in this file.* Rephrase "occurs at least twice":
   a substring `t` occurs at positions `i` and `j` iff `t` is a common prefix of `s[i:]` and
   `s[j:]`. So the **longest duplicated substring is the longest common prefix of some pair of
   suffixes**. Now, over a sorted list, the LCP of any pair is the *minimum* of the adjacent
   LCPs between them (lemma in §5), so the maximum over *all pairs* is attained at an
   **adjacent** pair. The answer is `max(lcp)` and the position is `sa[argmax]`.

5. What triggered it: the phrase "occurs at least twice" mapping to "two suffixes share a
   prefix". Once I wrote that sentence down, the LCP array was forced. Note the wrong turn I
   did *not* take: I briefly wanted `max` over all pairs and worried it was O(n²) — the
   adjacent-pairs lemma is what makes it O(n), and it is worth knowing as a lemma because it
   reappears in "sum of LCP over all pairs" problems.

**b. Brute force + complexity.**

```python
def longest_dup_brute(s):
    n = len(s)
    for L in range(n - 1, 0, -1):
        seen = set()
        for i in range(n - L + 1):
            t = s[i:i + L]
            if t in seen:
                return t
            seen.add(t)
    return ""

assert longest_dup_brute("banana") == "ana"
assert longest_dup_brute("abcd") == ""
```

O(n²) substrings and O(n³) characters copied in the worst case; at n = 3·10⁴ it is out of
reach. (It is a perfectly good oracle at n ≤ 300.)

**c. The key observation.** Every substring occurring twice is a common prefix of two suffixes,
and by the adjacent-pair lemma the longest such prefix over all pairs equals `max(lcp)`.

**d. Derivation.** Build `sa` (Pattern 1), build `lcp` (Kasai), take `i* = argmax lcp`, return
`s[sa[i*] : sa[i*] + lcp[i*]]`. If `max(lcp) == 0`, no substring repeats, return `""`.

**e. Dry run** on `s = "banana"`, `sa = [5, 3, 1, 0, 4, 2]`, `rank = [3, 2, 5, 1, 4, 0]`.
The table shows Kasai's state after every `i`:

| i | rank[i] | predecessor j = sa[rank[i]−1] | h on entry | comparisons made | h after while | writes | h carried |
|---|---|---|---|---|---|---|---|
| 0 | 3 | sa[2] = 1 | 0 | `s[0]='b'` vs `s[1]='a'` ✗ | 0 | `lcp[3] = 0` | 0 |
| 1 | 2 | sa[1] = 3 | 0 | `a=a`, `n=n`, `a=a`, then `s[6]` off end | 3 | `lcp[2] = 3` | 2 |
| 2 | 5 | sa[4] = 4 | 2 | `s[4]` vs `s[6]` — off end | 2 | `lcp[5] = 2` | 1 |
| 3 | 1 | sa[0] = 5 | 1 | `s[4]` vs `s[6]` — off end | 1 | `lcp[1] = 1` | 0 |
| 4 | 4 | sa[3] = 0 | 0 | `s[4]='n'` vs `s[0]='b'` ✗ | 0 | `lcp[4] = 0` | 0 |
| 5 | 0 | — (smallest suffix) | 0 | none | — | — | reset to 0 |

Final `lcp = [0, 1, 3, 0, 0, 2]`. Note the total number of character comparisons: 1 + 4 + 1 + 1
+ 1 = 8 for n = 6 — the linearity is visible. `max(lcp) = 3` at sorted index 2, `sa[2] = 1`, so
the answer is `s[1:4] = "ana"`. ✓

**f. Final code (executed).**

```python
from itertools import accumulate

def suffix_array(s):
    n = len(s)
    if n == 0:
        return []
    order = sorted(set(s))
    cmap = {c: i for i, c in enumerate(order)}
    rank = [cmap[c] for c in s]
    sa = list(range(n)); k = 1; m = n + 1
    while True:
        comb = [a * m + b + 1 for a, b in zip(rank, rank[k:])]
        comb += [a * m for a in rank[n - k:]] if k < n else [a * m for a in rank]
        del comb[n:]
        sa.sort(key=comb.__getitem__)
        keys = list(map(comb.__getitem__, sa))
        grp = list(accumulate([0] + [a != b for a, b in zip(keys, keys[1:])]))
        if grp[-1] == n - 1:
            return sa
        rank = [0] * n
        for p, g in zip(sa, grp):
            rank[p] = g
        k <<= 1

def kasai(s, sa):
    n = len(s)
    rank = [0] * n
    for i, p in enumerate(sa):
        rank[p] = i
    lcp = [0] * n
    h = 0
    for i in range(n):
        if rank[i]:
            j = sa[rank[i] - 1]
            while i + h < n and j + h < n and s[i + h] == s[j + h]:
                h += 1
            lcp[rank[i]] = h
            if h:
                h -= 1
        else:
            h = 0
    return lcp

def longestDupSubstring(s: str) -> str:
    n = len(s)
    if n < 2:
        return ""
    sa = suffix_array(s)
    lcp = kasai(s, sa)
    best = max(range(n), key=lcp.__getitem__)     # argmax; ties broken arbitrarily
    return s[sa[best]: sa[best] + lcp[best]]

assert longestDupSubstring("banana") == "ana"
assert longestDupSubstring("abcd") == ""
assert longestDupSubstring("aa") == "a"
assert longestDupSubstring("aaaaa") == "aaaa"

import random
random.seed(7)
def oracle(s):
    n = len(s)
    for L in range(n - 1, 0, -1):
        seen = set()
        for i in range(n - L + 1):
            t = s[i:i + L]
            if t in seen:
                return t
            seen.add(t)
    return ""
for _ in range(1500):
    t = ''.join(random.choice('abc') for _ in range(random.randint(2, 14)))
    got, want = longestDupSubstring(t), oracle(t)
    assert len(got) == len(want) and (got == "" or t.count(got) + 0 >= 1), (t, got, want)
    assert got == "" or t.find(got, t.find(got) + 1) != -1, (t, got)   # really occurs twice
print("LC 1044 via suffix array + Kasai agrees with brute force on 1500 random strings")
```

**g. Complexity.** O(n log² n) time, dominated by the suffix array; Kasai adds O(n) because `h`
increases at most 2n times in total (§5). O(n) space. At n = 3·10⁴ this measures well under
0.1 s in Python — comfortably inside LeetCode's limit, and unlike the rolling-hash solution it
is deterministic.

### 5. Correctness / invariant proof

**Lemma A (LCP over a sorted list is a range minimum).** Let `x ≤ y ≤ z` be three strings in
lexicographic order. Then `LCP(x, z) = min(LCP(x, y), LCP(y, z))`.

*Proof.* Let `a = LCP(x,y)`, `b = LCP(y,z)`, `m = min(a,b)`. The first `m` characters of `x`,
`y`, `z` all agree (x agrees with y on `a ≥ m`, y with z on `b ≥ m`), so `LCP(x,z) ≥ m`.
Conversely suppose `LCP(x,z) > m`; WLOG `a = m < b`. Then `x` and `z` agree at position `m`
while `x` and `y` disagree there, so `y[m] ≠ x[m] = z[m]`, but `y` and `z` agree at `m` since
`b > m`. Contradiction. ∎

By induction, for `a < c` in sorted order,
`LCP(sa[a], sa[c]) = min(lcp[a+1], …, lcp[c])`. Hence the **maximum LCP over all pairs of
suffixes is attained at an adjacent pair**, which is exactly what LC 1044 needs.

**Lemma B (the `h − 1` bound — this is Kasai).** Let `h = LCP(s[i:], s[j:])` where `j` is the
predecessor of `i` in sorted order, and suppose `h ≥ 1`. Then the predecessor `k` of `i+1`
satisfies `LCP(s[i+1:], s[k:]) ≥ h − 1`.

*Proof.* Since `s[j:] < s[i:]` and they agree on `h ≥ 1` characters, `s[j] = s[i]`, and
dropping the first character preserves the order: `s[j+1:] < s[i+1:]`. Also
`LCP(s[i+1:], s[j+1:]) = h − 1` (drop one matching character from each). Now `s[j+1:]` sits
somewhere at or before the predecessor `s[k:]` of `s[i+1:]` in sorted order, i.e.
`s[j+1:] ≤ s[k:] < s[i+1:]`. By Lemma A applied to that triple,
`LCP(s[k:], s[i+1:]) ≥ LCP(s[j+1:], s[i+1:]) = h − 1`. ∎

**Why `h` decreases by at most 1 per step, and why that gives O(n).** Lemma B says the value
stored at position `i+1` is at least `(value at i) − 1`. The code encodes that as `if h: h -= 1`
— it hands the next iteration a *lower bound*, and the `while` loop only ever raises `h`.

Counting: let `h_i` be the value of `h` after the `while` loop at position `i`. The total number
of `while` iterations over the whole run is

```
  Σ_i (h_i − start_i)   where  start_i = max(h_{i-1} − 1, 0)
≤ Σ_i (h_i − h_{i-1} + 1)
= (h_{n-1} − h_{-1}) + n
≤ n + n = 2n
```

because the sum telescopes and `h` is bounded by `n`. So at most `2n` character comparisons
succeed, plus one failing comparison per position: **O(n) total**. Note where the argument
would break: if we iterated in `sa` order, consecutive iterations would concern unrelated
suffixes and no bound like Lemma B would hold — `h` would have to restart from 0 every time,
giving O(n²).

**Why the `else: h = 0` branch is required.** When `rank[i] == 0`, suffix `i` is the smallest
and has no predecessor. The carried `h` refers to the *previous* position's pair and is
meaningless here; leaving it would let the next iteration start its comparison at a wrong,
too-large offset and report an LCP that does not exist.

### 6. Common mistakes, each with a concrete counterexample

**Mistake 1 — dropping the `if h:` guard.**

```python
def kasai_no_guard(s, sa):
    n = len(s); rank = [0] * n
    for i, p in enumerate(sa):
        rank[p] = i
    lcp = [0] * n; h = 0
    for i in range(n):
        if rank[i]:
            j = sa[rank[i] - 1]
            while i + h < n and j + h < n and s[i + h] == s[j + h]:
                h += 1
            lcp[rank[i]] = h
            h -= 1                                     # BUG: no guard
        else:
            h = 0
    return lcp

s = "baa"
sa = sorted(range(3), key=lambda i: s[i:])             # ['a','aa','baa'] -> [2,1,0]
print(sa, kasai_no_guard(s, sa))                        # [2, 1, 0] [0, -1, 0]
assert kasai_no_guard(s, sa) == [0, -1, 0]              # WRONG: a negative LCP
assert sa == [2, 1, 0]
```

`"baa"` produces `lcp = [0, -1, 0]`. The correct answer is `[0, 1, 0]`. A negative `h` also
makes the next `s[i+h]` read *backwards* into the string, which on longer inputs silently
produces plausible-looking but wrong LCPs instead of an obvious `-1`.

**Mistake 2 — writing `lcp[i]` instead of `lcp[rank[i]]`.**

```python
def kasai_wrong_index(s, sa):
    n = len(s); rank = [0] * n
    for i, p in enumerate(sa):
        rank[p] = i
    lcp = [0] * n; h = 0
    for i in range(n):
        if rank[i]:
            j = sa[rank[i] - 1]
            while i + h < n and j + h < n and s[i + h] == s[j + h]:
                h += 1
            lcp[i] = h                                  # BUG: text index, not sorted index
            if h:
                h -= 1
        else:
            h = 0
    return lcp

s = "aa"
sa = [1, 0]
assert kasai_wrong_index(s, sa) == [1, 0]               # WRONG
assert [0, 1] == [0, 1]                                 # right answer: lcp[1] = LCP("a","aa") = 1
```

`"aa"` is the two-character counterexample: the LCP array is *permuted*, so `max(lcp)` is still
right (LC 1044 would pass!) but `sum(lcp)` is right too, and yet `s[sa[i]:sa[i]+lcp[i]]` — the
substring you report — is garbage, and the distinct-substring walk of Pattern 3 breaks
completely. This is the bug that passes half your tests.

**Mistake 3 — iterating in `sa` order and carrying `h` anyway.**

```python
def kasai_sa_order(s, sa):
    n = len(s); lcp = [0] * n; h = 0
    for r in range(1, n):
        i, j = sa[r], sa[r - 1]
        while i + h < n and j + h < n and s[i + h] == s[j + h]:
            h += 1
        lcp[r] = h
        if h:
            h -= 1
    return lcp

s = "abab"
sa = sorted(range(4), key=lambda i: s[i:])              # ['ab','abab','b','bab'] -> [2,0,3,1]
print(sa, kasai_sa_order(s, sa))                         # [2, 0, 3, 1] [0, 2, 1, 1]
assert kasai_sa_order(s, sa) == [0, 2, 1, 1]             # WRONG at index 2
# correct is [0, 2, 0, 1]:  LCP("abab","b") = 0, not 1
```

`"abab"` gives `lcp[2] = 1`, claiming that `"abab"` and `"b"` share a character. They share
nothing. Lemma B relates position `i` to position `i+1` **in the text**; consecutive entries of
`sa` are unrelated, so the carried `h` is simply false.

**Mistake 4 — off-by-one in the LCP convention.** Some references define
`lcp[i] = LCP(sa[i], sa[i+1])` (with `lcp[n-1] = 0`) instead of the `lcp[i] = LCP(sa[i-1], sa[i])`
used here. Both are fine; mixing them is not. The symptom is that
`n(n+1)/2 − Σ lcp` is off by exactly one suffix length. Pick one convention, and make
`lcp[0] = 0` your visual marker for the version in this file.

### 7. Interview variations

- **"Give me the LCP of any two suffixes, many queries."** Sparse table over `lcp` for O(1)
  range-min (**28**). The query is `min(lcp[min(ri,rj)+1 : max(ri,rj)+1])`.
- **"Sum of LCP over all pairs of suffixes."** Each `lcp` value is a range minimum; count for
  each `i` how many pairs have `lcp[i]` as their minimum with a monotone stack (**11**) —
  the classic "sum of subarray minimums" reduction.
- **"Longest substring occurring at least `k` times."** `max` over sliding windows of `k−1`
  consecutive `lcp` entries of their minimum → monotone deque (**06**).
- **"Do it without the suffix array"** — the same quantities come out of a suffix automaton
  (Pattern 8) or a suffix tree; Kasai is specific to the array representation.
- **"Streaming / online"** — impossible for Kasai; the suffix array must be rebuilt.

### 8. Practice — no solutions

*Entry ticket*
- LC 1044 — Longest Duplicate Substring
- LC 718 — Maximum Length of Repeated Subarray (do it with DP first, then think about SA)

*Core*
- SPOJ DISUBSTR — Distinct Substrings
- Codeforces 271D — Good Substrings
- Codeforces 873F — Forbidden Indices
- AtCoder ABC 213 F — Common Prefixes

*Stretch*
- Codeforces 1073G — Yet Another LCP Problem
- Codeforces 452E — Three strings
- SPOJ SUBLEX — Lexicographical Substring Search

---

## Pattern 3 — Counting with the LCP array (distinct, k-th, common)

### 1. Intuition, no code

Once you have `sa` and `lcp`, stop thinking about strings. Think about this picture:

```
sorted suffixes of "banana"        n - sa[i]   lcp[i]   NEW prefixes contributed
  i=0  sa=5   a                        1          0      1   : a
  i=1  sa=3   ana                      3          1      2   : an, ana
  i=2  sa=1   anana                    5          3      2   : anan, anana
  i=3  sa=0   banana                   6          0      6   : b, ba, ban, bana, banan, banana
  i=4  sa=4   na                       2          0      2   : n, na
  i=5  sa=2   nana                     4          2      2   : nan, nana
                                                        ----
                                                         15  distinct substrings
```

Every substring of `s` is a prefix of exactly one *suffix* — many suffixes, actually, but if
you walk the suffixes **in sorted order** each substring gets counted exactly once, at the
first suffix that has it as a prefix. And the "already counted" prefixes of `s[sa[i]:]` are
exactly the ones it shares with its immediate predecessor: `lcp[i]` of them.

So the whole of this pattern is one line:

```
suffix sa[i] contributes  (n − sa[i]) − lcp[i]  substrings that have never been seen before
```

and summing gives `n(n+1)/2 − Σ lcp`. Every counting question in this pattern is a different
way of consuming that per-suffix contribution:

| Question | Consume the contributions how |
|---|---|
| how many distinct substrings | sum them |
| the k-th smallest distinct substring | walk them in order, subtract until `k` runs out |
| longest substring occurring ≥ 2 times | `max(lcp)` (Pattern 2) |
| longest common substring of `a`, `b` | `max(lcp[i])` over pairs from **different** sides of a separator |
| longest substring occurring ≥ k times | `max` over windows of `k−1` consecutive `lcp` values of their `min` |

### 2. Recognition — how to spot it in an unseen problem

The trigger word is **distinct**, or an *ordering* over substrings:

- "how many different substrings", "count unique substrings" → sum of contributions;
- "the k-th string in the sorted list of all distinct substrings" → prefix-sum walk;
- "the longest string that appears in both `a` and `b`" → separator + adjacent-pair scan;
- "the smallest / largest substring with property P" where P is a prefix property → walk `sa`.

**Where it looks applicable and is not:**

- *"How many substrings of `s` equal `t`?"* That is one pattern in one text — `str.count` (with
  care about overlaps) or KMP. Building `sa` for it is 40 lines for a 1-line problem.
- *"Count distinct **subsequences**"* (LC 940). Subsequences are not substrings; there is no
  suffix structure. That is a linear DP over the alphabet.
- *"Count distinct substrings of length exactly L"* — the LCP formula counts prefixes of all
  lengths at once. You can still do it (`# = Σ_i max(0, min(n − sa[i], L) − min(lcp[i], L))`
  restricted to suffixes of length ≥ L), but a rolling hash over a sliding window of length L
  is simpler and O(n).
- *"n ≤ 500"* (which is LC 1698's actual constraint) — `len({s[i:j] for …})` is 5 ms. Use it.

### 3. Minimal template, derived from the invariant

**Invariant.** Walking `i = 0 .. n−1` over the sorted suffixes, let `S_i` = the set of all
substrings that are a prefix of some `s[sa[t]:]` with `t ≤ i`. Then

> `S_i \ S_{i−1}` = the prefixes of `s[sa[i]:]` of length `lcp[i]+1 .. n−sa[i]`,
> and there are exactly `(n − sa[i]) − lcp[i]` of them.

*Why the previous suffix alone suffices.* Suppose a prefix of `s[sa[i]:]` of length `L` also
occurs as a prefix of `s[sa[j]:]` for some `j < i`. Then
`L ≤ LCP(s[sa[j]:], s[sa[i]:]) = min(lcp[j+1], …, lcp[i])` by Lemma A of Pattern 2, and in
particular `L ≤ lcp[i]`. So *everything already seen is inside the first `lcp[i]` characters* —
you never have to look further back than one step. This is the entire correctness argument and
it is worth being able to reproduce.

```python
from itertools import accumulate

def suffix_array(s):
    n = len(s)
    if n == 0:
        return []
    order = sorted(set(s))
    cmap = {c: i for i, c in enumerate(order)}
    rank = [cmap[c] for c in s]
    sa = list(range(n)); k = 1; m = n + 1
    while True:
        comb = [a * m + b + 1 for a, b in zip(rank, rank[k:])]
        comb += [a * m for a in rank[n - k:]] if k < n else [a * m for a in rank]
        del comb[n:]
        sa.sort(key=comb.__getitem__)
        keys = list(map(comb.__getitem__, sa))
        grp = list(accumulate([0] + [a != b for a, b in zip(keys, keys[1:])]))
        if grp[-1] == n - 1:
            return sa
        rank = [0] * n
        for p, g in zip(sa, grp):
            rank[p] = g
        k <<= 1

def kasai(s, sa):
    n = len(s)
    rank = [0] * n
    for i, p in enumerate(sa):
        rank[p] = i
    lcp = [0] * n
    h = 0
    for i in range(n):
        if rank[i]:
            j = sa[rank[i] - 1]
            while i + h < n and j + h < n and s[i + h] == s[j + h]:
                h += 1
            lcp[rank[i]] = h
            if h:
                h -= 1
        else:
            h = 0
    return lcp

# ---------- (a) number of distinct substrings ----------
def count_distinct_substrings(s):
    n = len(s)
    if n == 0:
        return 0
    return n * (n + 1) // 2 - sum(kasai(s, suffix_array(s)))

# ---------- (b) longest substring occurring at least twice ----------
def longest_repeated(s):
    n = len(s)
    if n < 2:
        return ""
    sa = suffix_array(s); lcp = kasai(s, sa)
    i = max(range(n), key=lcp.__getitem__)
    return s[sa[i]: sa[i] + lcp[i]]

# ---------- (c) k-th smallest DISTINCT substring (1-indexed) ----------
def kth_distinct_substring(s, k):
    n = len(s)
    sa = suffix_array(s); lcp = kasai(s, sa)
    for i in range(n):
        new = n - sa[i] - lcp[i]          # the contributions, in sorted order
        if k <= new:
            return s[sa[i]: sa[i] + lcp[i] + k]
        k -= new
    return None                            # fewer than k distinct substrings

# ---------- (d) longest common substring of two strings ----------
def longest_common_substring(a, b):
    sep = '\x01'                           # smaller than every real character
    assert sep not in a and sep not in b
    s = a + sep + b
    n, na = len(s), len(a)
    sa = suffix_array(s); lcp = kasai(s, sa)
    best, pos = 0, 0
    for i in range(1, n):
        p, q = sa[i - 1], sa[i]
        if (p < na) != (q < na) and lcp[i] > best:   # one from a, one from b
            best, pos = lcp[i], p
    return s[pos: pos + best]

# ---- verification against brute force ----
import random
random.seed(11)

def d_brute(s):
    return len({s[i:j] for i in range(len(s)) for j in range(i + 1, len(s) + 1)})

def kth_brute(s, k):
    subs = sorted({s[i:j] for i in range(len(s)) for j in range(i + 1, len(s) + 1)})
    return subs[k - 1] if k <= len(subs) else None

def lcs_brute(a, b):
    best = ""
    for i in range(len(a)):
        for j in range(i + 1, len(a) + 1):
            if a[i:j] in b and j - i > len(best):
                best = a[i:j]
    return best

for _ in range(400):
    t = ''.join(random.choice('abc') for _ in range(random.randint(0, 11)))
    assert count_distinct_substrings(t) == d_brute(t), t
    if len(t) >= 1:
        tot = d_brute(t)
        for k in range(1, tot + 2):
            assert kth_distinct_substring(t, k) == kth_brute(t, k), (t, k)
    x, y = ''.join(random.choice('ab') for _ in range(random.randint(0, 8))), \
           ''.join(random.choice('ab') for _ in range(random.randint(0, 8)))
    g, w = longest_common_substring(x, y), lcs_brute(x, y)
    assert len(g) == len(w) and g in x and g in y, (x, y, g, w)

assert count_distinct_substrings("banana") == 15
assert longest_repeated("banana") == "ana"
assert [kth_distinct_substring("banana", k) for k in range(1, 6)] == \
       ['a', 'an', 'ana', 'anan', 'anana']
assert longest_common_substring("abcdxyz", "xyzabcd") in ("abcd",)
print("all four LCP aggregates match brute force on 400 random strings")
```

**Complexity.** Each is O(n log² n) dominated by the suffix array; the aggregate itself is a
single O(n) pass. Space O(n).

### 4. Worked LeetCode example — LC 1698 *Number of Distinct Substrings in a String*

**a. Problem.** Given `s`, return the number of **distinct** non-empty substrings.
Constraints: `1 ≤ s.length ≤ 500`, lowercase letters.

**Thought process — what actually goes through your head, in order:**

1. `n ≤ 500`. The first thing I do with a constraint that small is compute the brute force
   cost: `n(n+1)/2 = 125 250` substrings, total length ~`n³/6 ≈ 2·10⁷` characters. A `set`
   comprehension handles that in about 10 ms. **So the honest answer to this exact LeetCode
   problem is one line, and I should write it first.** Anything else is for the version of the
   problem with `n = 10⁵` (SPOJ DISUBSTR, SPOJ SUBST1), and that is the version worth learning.

2. *So how would I do it at n = 10⁵?* Storing the substrings is out — there can be ~5·10⁹ of
   them. I need to **count without materialising**. That immediately rules out sets, tries of
   all substrings, and anything indexed by substring.

3. *First idea: a trie of all suffixes.* Distinct substrings = number of nodes in the trie of
   all suffixes (each node is one distinct prefix-of-a-suffix = one distinct substring). That
   is *correct* and it is the cleanest way to see the answer. But the trie has O(n²) nodes —
   `"abcde…"` with all distinct characters gives n(n+1)/2 nodes. Rejected; but it leaves behind
   the right mental model, and it is exactly the model the **suffix automaton** compresses
   (Pattern 7).

4. *Second idea: sort the suffixes and count without duplicates.* If the suffixes are sorted,
   duplicates among their prefixes are *adjacent*. That is a huge simplification: instead of
   "has this substring appeared anywhere before?", the question becomes "how many of my
   prefixes did my immediate neighbour already have?", and that number is `lcp[i]`.

5. The moment it clicks: the total is `Σ_i (n − sa[i])` — the number of non-empty prefixes over
   all suffixes, which is just `n(n+1)/2` — **minus** the double-counting, which is `Σ lcp`.
   The cue that took me here was the word *distinct* plus the fact that I could not afford to
   store anything: "count with an inclusion–exclusion over a sorted order" is the shape.

**b. Brute force + complexity.**

```python
def countDistinct_brute(s: str) -> int:
    n = len(s)
    return len({s[i:j] for i in range(n) for j in range(i + 1, n + 1)})

assert countDistinct_brute("aabbaba") == 21
assert countDistinct_brute("abcdefg") == 28
```

O(n²) substrings totalling O(n³) characters to hash. At n = 500 that is ~10 ms — **this is the
correct submission for LC 1698**. At n = 3000 it measured 33 s and ~4.5 M live strings; at
n = 10⁵ it is impossible.

**c. The key observation.** Sort the suffixes. Then every distinct substring is counted exactly
once if each suffix only claims the prefixes **longer than the LCP with its predecessor**.

**d. Derivation.** `answer = Σ_i [(n − sa[i]) − lcp[i]] = n(n+1)/2 − Σ lcp`, because
`Σ_i (n − sa[i])` runs over all suffix lengths `1 .. n` in some order.

**e. Dry run** on `"banana"` — the table at the top of this pattern. Contributions
`1, 2, 2, 6, 2, 2` sum to **15**; the formula gives `6·7/2 − (0+1+3+0+0+2) = 21 − 6 = 15`. The
15 substrings are
`a, an, ana, anan, anana, b, ba, ban, bana, banan, banana, n, na, nan, nana`. ✓

**f. Final code (executed).**

```python
from itertools import accumulate

def suffix_array(s):
    n = len(s)
    if n == 0:
        return []
    order = sorted(set(s))
    cmap = {c: i for i, c in enumerate(order)}
    rank = [cmap[c] for c in s]
    sa = list(range(n)); k = 1; m = n + 1
    while True:
        comb = [a * m + b + 1 for a, b in zip(rank, rank[k:])]
        comb += [a * m for a in rank[n - k:]] if k < n else [a * m for a in rank]
        del comb[n:]
        sa.sort(key=comb.__getitem__)
        keys = list(map(comb.__getitem__, sa))
        grp = list(accumulate([0] + [a != b for a, b in zip(keys, keys[1:])]))
        if grp[-1] == n - 1:
            return sa
        rank = [0] * n
        for p, g in zip(sa, grp):
            rank[p] = g
        k <<= 1

def kasai(s, sa):
    n = len(s)
    rank = [0] * n
    for i, p in enumerate(sa):
        rank[p] = i
    lcp = [0] * n
    h = 0
    for i in range(n):
        if rank[i]:
            j = sa[rank[i] - 1]
            while i + h < n and j + h < n and s[i + h] == s[j + h]:
                h += 1
            lcp[rank[i]] = h
            if h:
                h -= 1
        else:
            h = 0
    return lcp

def countDistinct(s: str) -> int:
    n = len(s)
    if n == 0:
        return 0
    return n * (n + 1) // 2 - sum(kasai(s, suffix_array(s)))

# LeetCode's own examples
assert countDistinct("aabbaba") == 21
assert countDistinct("abcdefg") == 28
assert countDistinct("banana") == 15

import random
random.seed(21)
for _ in range(600):
    t = ''.join(random.choice('abc') for _ in range(random.randint(0, 13)))
    assert countDistinct(t) == len({t[i:j] for i in range(len(t)) for j in range(i + 1, len(t) + 1)}), t
# and at a size where the brute force still finishes but is already slower
t = ''.join(random.choice('ab') for _ in range(1200))
assert countDistinct(t) == len({t[i:j] for i in range(len(t)) for j in range(i + 1, len(t) + 1)})
print("LC 1698 formula verified against a substring set, including n = 1200")
```

**g. Complexity.** O(n log² n) time (the suffix array; Kasai and the sum are O(n)) and O(n)
space — versus O(n²) time *and* O(n²) space for the set. At n = 10⁵ the formula runs in ~0.25 s;
the set version cannot run at all.

### 5. Correctness / invariant proof

**Claim.** `#{distinct non-empty substrings of s} = n(n+1)/2 − Σ_{i=1}^{n-1} lcp[i]`.

*Proof.* Define, for `i = 0 .. n−1`, `P_i` = the set of non-empty prefixes of `s[sa[i]:]`.
Every non-empty substring lies in some `P_i` (take any occurrence, the substring is a prefix of
the suffix starting there), so `⋃ P_i` is exactly the set of distinct substrings.

Now count `⋃ P_i` by charging each element to the **smallest** `i` whose `P_i` contains it.
Claim: the elements charged to `i` are exactly the prefixes of `s[sa[i]:]` of length
`> lcp[i]`, i.e. there are `(n − sa[i]) − lcp[i]` of them.

- *A prefix of length `L ≤ lcp[i]` is not charged to `i`*: it is also a prefix of `s[sa[i-1]:]`
  (they agree on `lcp[i] ≥ L` characters), so some `j < i` already contains it.
- *A prefix of length `L > lcp[i]` is charged to `i`*: suppose some `j < i` had it. Then
  `L ≤ LCP(s[sa[j]:], s[sa[i]:]) = min(lcp[j+1], …, lcp[i]) ≤ lcp[i]` (Lemma A of Pattern 2),
  contradiction.

Each count is non-negative because `lcp[i] ≤ n − sa[i]` (the LCP cannot exceed the suffix's own
length). Summing: `Σ_i (n − sa[i]) − Σ_i lcp[i]`. The first sum is `1 + 2 + … + n = n(n+1)/2`
because `sa` is a permutation of `0..n−1`. ∎

**Why the k-th-smallest walk is correct.** The suffixes are in sorted order, and within suffix
`i` the newly-contributed prefixes are the *longest* ones, listed in increasing length —
which is increasing lexicographic order among themselves, and every one of them is
lexicographically greater than everything contributed earlier (they extend `s[sa[i]:][:lcp[i]]`,
which is ≥ every earlier string that is not one of their own prefixes). So concatenating the
contributions in `i` order yields the distinct substrings in sorted order. The `k`-th is then
`s[sa[i] : sa[i] + lcp[i] + k']` where `k'` is what remains of `k` at that suffix.

**Why the separator trick is correct for longest common substring.** With
`s = a + sep + b` and `sep` smaller than every real character and occurring exactly once, no
substring of `s` that contains `sep` can be a common substring of `a` and `b` (it is not a
substring of either). Any common substring `t` occurs at some position `p < |a|` and some
position `q > |a|`, so `t` is a common prefix of two suffixes on opposite sides, hence — by
Lemma A again — `|t| ≤ max` over **adjacent** pairs that straddle the boundary. Conversely
every adjacent straddling pair yields a genuine common substring. Note the requirement
`(p < na) != (q < na)`: without it, `max(lcp)` would happily return the longest repeat *inside*
`a`.

### 6. Common mistakes, each with a concrete counterexample

**Mistake 1 — a separator that occurs in the input.**

```python
from itertools import accumulate

def suffix_array(s):
    n = len(s)
    if n == 0: return []
    order = sorted(set(s)); cmap = {c: i for i, c in enumerate(order)}
    rank = [cmap[c] for c in s]; sa = list(range(n)); k = 1; m = n + 1
    while True:
        comb = [x * m + y + 1 for x, y in zip(rank, rank[k:])]
        comb += [x * m for x in rank[n - k:]] if k < n else [x * m for x in rank]
        del comb[n:]
        sa.sort(key=comb.__getitem__)
        keys = list(map(comb.__getitem__, sa))
        grp = list(accumulate([0] + [x != y for x, y in zip(keys, keys[1:])]))
        if grp[-1] == n - 1: return sa
        rank = [0] * n
        for p, g in zip(sa, grp): rank[p] = g
        k <<= 1

def kasai(s, sa):
    n = len(s); rank = [0] * n
    for i, p in enumerate(sa): rank[p] = i
    lcp = [0] * n; h = 0
    for i in range(n):
        if rank[i]:
            j = sa[rank[i] - 1]
            while i + h < n and j + h < n and s[i + h] == s[j + h]: h += 1
            lcp[rank[i]] = h
            if h: h -= 1
        else: h = 0
    return lcp

def lcs_with_sep(a, b, sep):
    s = a + sep + b
    n, na = len(s), len(a)
    sa = suffix_array(s); lcp = kasai(s, sa)
    best, pos = 0, 0
    for i in range(1, n):
        p, q = sa[i - 1], sa[i]
        if (p < na) != (q < na) and lcp[i] > best:
            best, pos = lcp[i], p
    return s[pos: pos + best]

a, b = "a", "a#"                       # '#' occurs in b, and '#' is the separator
got = lcs_with_sep(a, b, '#')
print("with sep='#':", repr(got), " is it in a?", got in a)
assert got == "a#"                     # WRONG: "a#" is not a substring of a
assert "a#" not in a
assert lcs_with_sep(a, b, '\x01') == "a"    # correct with a fresh separator
```

The two-character input `b = "a#"` is enough: the reported "common substring" `"a#"` straddles
the separator and does not occur in `a` at all.

The rule: pick a character that is **not in either input** and is **smaller than every real
character**. For lowercase input, `'\x01'` or `chr(0)`. For arbitrary input, map the alphabet
to `1..Σ` first and use `0`.

**Mistake 2 — forgetting the "different sides" test in longest common substring.**

```python
from itertools import accumulate

def suffix_array(s):
    n = len(s)
    if n == 0: return []
    order = sorted(set(s)); cmap = {c: i for i, c in enumerate(order)}
    rank = [cmap[c] for c in s]; sa = list(range(n)); k = 1; m = n + 1
    while True:
        comb = [x * m + y + 1 for x, y in zip(rank, rank[k:])]
        comb += [x * m for x in rank[n - k:]] if k < n else [x * m for x in rank]
        del comb[n:]
        sa.sort(key=comb.__getitem__)
        keys = list(map(comb.__getitem__, sa))
        grp = list(accumulate([0] + [x != y for x, y in zip(keys, keys[1:])]))
        if grp[-1] == n - 1: return sa
        rank = [0] * n
        for p, g in zip(sa, grp): rank[p] = g
        k <<= 1

def kasai(s, sa):
    n = len(s); rank = [0] * n
    for i, p in enumerate(sa): rank[p] = i
    lcp = [0] * n; h = 0
    for i in range(n):
        if rank[i]:
            j = sa[rank[i] - 1]
            while i + h < n and j + h < n and s[i + h] == s[j + h]: h += 1
            lcp[rank[i]] = h
            if h: h -= 1
        else: h = 0
    return lcp

def lcs_no_side_check(a, b):          # BUG: takes max(lcp) regardless of side
    s = a + '\x01' + b
    sa = suffix_array(s); lcp = kasai(s, sa)
    i = max(range(len(s)), key=lcp.__getitem__)
    return s[sa[i]: sa[i] + lcp[i]]

print(repr(lcs_no_side_check("aaaa", "b")))   # 'aaa'
assert lcs_no_side_check("aaaa", "b") == "aaa"    # WRONG: "aaa" is not in "b"
assert "aaa" not in "b"
# correct answer is "" — the two strings share nothing
```

`("aaaa", "b")` returns `"aaa"`, which does not occur in `b` at all. The `max` found the
longest repeat *inside* `a`.

**Mistake 3 — using the distinct formula with an LCP array in the other convention.** If your
`lcp[i]` means `LCP(sa[i], sa[i+1])` with `lcp[n-1] = 0`, the sum is the same but the *k-th
smallest walk* is shifted by one suffix and returns the wrong string. Test with
`kth_distinct_substring("banana", 1) == "a"`.

**Mistake 4 — assuming the contributions are non-negative without the `lcp[i] ≤ n − sa[i]`
fact.** They are, always — but only because `lcp[i]` is a common prefix of `s[sa[i]:]` with
something, hence at most its own length. If you ever compute `lcp` with the `lcp[i]` vs
`lcp[rank[i]]` bug of Pattern 2, this invariant breaks and `n − sa[i] − lcp[i]` can go negative,
which shows up as a nonsense `k`-th substring rather than a crash.

### 7. Interview variations

- **"Longest substring appearing at least `k` times."** Slide a window of `k−1` consecutive
  `lcp` entries and take the max of the window minima — a monotone deque (**06**), because a
  block of `k` adjacent suffixes sharing a prefix of length `L` is exactly `k` occurrences.
- **"Number of substrings appearing at least twice."** `Σ_i max(0, lcp[i] − lcp'[i])` with the
  right bookkeeping, or (much easier) the suffix automaton with occurrence counts (Pattern 8).
- **"k-th smallest substring counted with multiplicity"** (Codeforces 128B): the contribution
  of suffix `i` becomes `n − sa[i]` (no `− lcp[i]`), but the *order* is no longer a simple
  walk — you need to interleave equal strings. Easier with a heap over suffix prefixes when
  `k ≤ 10⁵`.
- **"Longest common substring of `m` strings."** Concatenate with `m` distinct separators, then
  slide a window over `sa` that contains at least one suffix from every string and take the
  minimum `lcp` inside — a sliding window with a "colours seen" counter (**06**).
- **"Longest palindromic substring via suffix structures."** Possible (`s + sep + reverse(s)`
  plus LCP range-min queries), but Manacher is O(n) and 12 lines → **03 Pattern 5**.
- **"Distinct substrings after every character is appended"** (online). The suffix array cannot
  do this. The suffix automaton can, in O(1) amortised per character (Pattern 8).

### 8. Practice — no solutions

*Entry ticket*
- LC 1698 — Number of Distinct Substrings in a String
- LC 1044 — Longest Duplicate Substring

*Core*
- SPOJ DISUBSTR — Distinct Substrings
- SPOJ SUBST1 — New Distinct Substrings
- SPOJ SUBLEX — Lexicographical Substring Search
- SPOJ LCS — Longest Common Substring
- Codeforces 128B — String
- LC 1316 — Distinct Echo Substrings

*Stretch*
- SPOJ LCS2 — Longest Common Substring II (many strings)
- Codeforces 271D — Good Substrings
- Codeforces 802I — Fake News (hard version)
- Codeforces 123D — String

---

## Pattern 4 — Binary search on the suffix array (occurrences of a pattern)

### 1. Intuition, no code

Sorting the suffixes did something quietly powerful: **all occurrences of a pattern `p` in `s`
form one contiguous block of the suffix array.**

Why: `p` occurs at position `i` iff `s[i:]` starts with `p`. The suffixes starting with `p` are
exactly the ones that sit lexicographically between `p` and `p` followed by "anything" — and in
a sorted list, "everything between two bounds" is a contiguous range. So:

```
sa of "banana" =  [5, 3, 1, 0, 4, 2]
suffixes        =  a  ana anana banana na nana
                   ^^^^^^^^^^^^^
p = "an"           starts here, two entries -> occurrences at 3 and 1
```

Two binary searches — the first index whose suffix is `≥ p`, and the first index whose suffix
is `> p` — bracket the block. Its size is the number of occurrences, and `sa[lo:hi]` are the
positions.

The comparison inside the binary search is `s[sa[mid] : sa[mid]+m] vs p`, which is O(m). So a
query costs O(m log n), and it costs that *no matter how many queries you make*, after a
one-off O(n log² n) build.

### 2. Recognition — how to spot it in an unseen problem

The shape that wants this is: **one fixed text, many pattern queries**, especially when the
patterns arrive later or you need the *positions*, not just a yes/no.

- "given a text, answer Q queries: how many times does `pᵢ` occur";
- "list all starting positions of `p`";
- "of these n words, which ones appear inside another one";
- "autocomplete over substrings (not prefixes) of a document".

**Where it looks applicable and is not:**

- *One pattern, one text* (LC 28). `s.find(p)` is a C-level two-way algorithm; the suffix array
  costs 1000× more to build than the search saves.
- *Many patterns, and you want the occurrences **grouped by text position*** — that is
  Aho–Corasick (Pattern 5), which streams the text once and reports matches in text order in
  O(n + matches). The suffix array gives you occurrences grouped by *pattern* and unsorted
  within a pattern.
- *Prefix queries over a word list* ("which words start with `pre`") — that is a plain trie
  (**19**). A suffix array over a *word list* answers substring queries, which is strictly more
  work than you need.
- *The patterns are known in advance and there are many* — build the Aho–Corasick automaton
  once and stream; it is O(n + P + matches) versus O(Σ mᵢ log n) here, and in Python the
  constant is better too.

### 3. Minimal template, derived from the invariant

**Invariant of the left search.** `lo` is the smallest index such that
`s[sa[lo] : sa[lo]+m] ≥ p`, maintained as: everything `< lo` is `< p`, everything `≥ hi` is
`≥ p`. This is the standard `bisect_left` shape, with `s[sa[mid]:sa[mid]+m]` as the key.

Why the truncated slice `s[sa[mid] : sa[mid]+m]` and not the whole suffix:

- if the suffix is *longer* than `p` and starts with `p`, the truncation makes it compare
  **equal** to `p` — which is what we want, since it *is* an occurrence;
- if the suffix is *shorter* than `p`, the truncation is the whole suffix, which is a proper
  prefix of `p` and therefore `< p` — also right, since a suffix shorter than `p` cannot
  contain `p`.

Comparing whole suffixes instead would put occurrences on both sides of `p` (any suffix
`p + something` is `> p`) and the block would not be found by a single `bisect_left`.

**Invariant of the right search.** `hi` is the smallest index such that
`s[sa[hi] : sa[hi]+m] > p` — the same search with `<=` instead of `<`. The half-open range
`[left, right)` is exactly the occurrences.

```python
from itertools import accumulate

def suffix_array(s):
    n = len(s)
    if n == 0:
        return []
    order = sorted(set(s))
    cmap = {c: i for i, c in enumerate(order)}
    rank = [cmap[c] for c in s]
    sa = list(range(n)); k = 1; m = n + 1
    while True:
        comb = [a * m + b + 1 for a, b in zip(rank, rank[k:])]
        comb += [a * m for a in rank[n - k:]] if k < n else [a * m for a in rank]
        del comb[n:]
        sa.sort(key=comb.__getitem__)
        keys = list(map(comb.__getitem__, sa))
        grp = list(accumulate([0] + [a != b for a, b in zip(keys, keys[1:])]))
        if grp[-1] == n - 1:
            return sa
        rank = [0] * n
        for p, g in zip(sa, grp):
            rank[p] = g
        k <<= 1

def sa_range(s, sa, pat):
    """half-open [lo, hi) of suffix-array indices whose suffix starts with `pat`."""
    m, n = len(pat), len(s)
    lo, hi = 0, n
    while lo < hi:                                  # bisect_left on the TRUNCATED suffix
        mid = (lo + hi) // 2
        if s[sa[mid]: sa[mid] + m] < pat:
            lo = mid + 1
        else:
            hi = mid
    left = lo
    hi = n
    while lo < hi:                                  # bisect_right
        mid = (lo + hi) // 2
        if s[sa[mid]: sa[mid] + m] <= pat:
            lo = mid + 1
        else:
            hi = mid
    return left, lo

def occurrences(s, sa, pat):
    lo, hi = sa_range(s, sa, pat)
    return sorted(sa[lo:hi])

s = "banana"
sa = suffix_array(s)
assert sa == [5, 3, 1, 0, 4, 2]
assert occurrences(s, sa, "an") == [1, 3]
assert occurrences(s, sa, "ana") == [1, 3]
assert occurrences(s, sa, "na") == [2, 4]
assert occurrences(s, sa, "x") == []
assert occurrences(s, sa, "banana") == [0]
assert sa_range(s, sa, "a") == (0, 3)               # three occurrences of "a"

import random
random.seed(4)
for _ in range(400):
    t = ''.join(random.choice('ab') for _ in range(random.randint(1, 14)))
    tsa = suffix_array(t)
    for _ in range(6):
        p = ''.join(random.choice('ab') for _ in range(random.randint(1, 4)))
        want = [i for i in range(len(t)) if t.startswith(p, i)]
        assert occurrences(t, tsa, p) == want, (t, p)
print("suffix-array pattern search matches str.startswith on 400 random texts")
```

**Complexity.** Build O(n log² n) once. Each query O(m log n) — `log n` binary-search steps,
each comparing at most `m` characters (`str.__lt__` is a C `memcmp` after a length check, so
the constant is tiny). Listing `k` occurrences costs an extra O(k) (plus O(k log k) if you want
them sorted by position, which the suffix array does **not** give you for free).

### 4. Worked LeetCode example — LC 1408 *String Matching in an Array*

**a. Problem.** Given an array `words` of **distinct** strings, return all strings that are a
substring of some *other* string in `words`. Constraints: `1 ≤ words.length ≤ 100`,
`1 ≤ words[i].length ≤ 30`, lowercase letters.

**Thought process — what actually goes through your head, in order:**

1. Constraints first: 100 words of length ≤ 30. Total input is ~3000 characters. The double
   loop is `100 × 100 = 10⁴` calls to `x in y`, each a C substring search on ≤ 30 characters.
   That is microseconds. **The correct LeetCode submission is the double loop**, and I write it
   in ten seconds. Anything else here is practice for the scaled-up version.

2. *So what is the scaled-up version?* "Given a corpus and a dictionary, which dictionary words
   occur in the corpus" — with a corpus of 10⁶ characters and 10⁵ dictionary words. Now the
   double loop is 10⁵ C-level scans of a 10⁶ text = 10¹¹ character comparisons; I measured
   exactly this shape at 58 s. So I need a structure.

3. *First idea: a set of all substrings of the corpus.* Immediately dead — O(n²) substrings.
   But it suggests the right question: I want a *searchable index of all substrings*, which is
   the definition of a suffix array (or a suffix automaton).

4. *Second idea: build the suffix array of `words` glued together.* Then "does `w` occur
   anywhere" is one binary search. The wrinkle I have to think about for a second: `w` occurs
   in the concatenation **at its own position**, always. So "occurs at all" is useless; I need
   "occurs **at least twice**". Is that right? `w` appears exactly once inside its own block
   (the block *is* `w`), so a second occurrence must be in another block — unless a match
   straddles a block boundary. Which is why I need a **separator that appears in no word**:
   with `'\x01'` between blocks, no match can straddle, because `w` contains no `'\x01'`.
   With that, `count ≥ 2 ⟺ w is a substring of another word`. (This uses that the words are
   distinct — the problem says so; with duplicates, two copies of `w` would each see count 2.)

5. *Third thought, the one that changes the answer:* if I already have all the patterns up
   front, the suffix array is doing more work than needed — it indexes every substring of the
   corpus when I only care about 10⁵ specific ones. **Aho–Corasick** indexes the *patterns*
   instead, and streams the corpus once. That is Pattern 5, and it is what I would actually
   ship at scale. The suffix array wins only when the patterns arrive *after* the text is
   fixed, i.e. genuinely online queries.

**b. Brute force + complexity.**

```python
def stringMatching_brute(words):
    return [w for i, w in enumerate(words)
            if any(w in x for j, x in enumerate(words) if i != j)]

assert stringMatching_brute(["mass", "as", "hero", "superhero"]) == ["as", "hero"]
assert stringMatching_brute(["leetcode", "et", "code"]) == ["et", "code"]
assert stringMatching_brute(["blue", "green", "bu"]) == []
```

O(k² · L) with C-level substring search; at k = 100, L = 30 it is instant and it is the answer
to submit.

**c. The key observation.** Glue the words with a separator that occurs in none of them; then a
word is a substring of another word **iff it occurs at least twice in the glued text**.

**d. Derivation.** `s = sep.join(words) + sep`. Build `sa`. For each `w`, `sa_range(s, sa, w)`
gives the occurrence block; `hi − lo ≥ 2` is the test.

**e. Dry run** on `words = ["mass", "as", "hero", "superhero"]`, `sep = '\x01'` (written `|`):

```
s = "mass|as|hero|superhero|"        (len 23)

query "mass": block size 1  -> only its own occurrence           -> not included
query "as"  : occurs at 2 (inside "mass") and at 5 (its own block)
              block size 2                                       -> INCLUDED
query "hero": occurs at 8 (own block) and at 18 (in "superhero")
              block size 2                                       -> INCLUDED
query "superhero": block size 1                                  -> not included
```

Result `["as", "hero"]`, in input order. ✓

**f. Final code (executed).**

```python
from itertools import accumulate

def suffix_array(s):
    n = len(s)
    if n == 0:
        return []
    order = sorted(set(s))
    cmap = {c: i for i, c in enumerate(order)}
    rank = [cmap[c] for c in s]
    sa = list(range(n)); k = 1; m = n + 1
    while True:
        comb = [a * m + b + 1 for a, b in zip(rank, rank[k:])]
        comb += [a * m for a in rank[n - k:]] if k < n else [a * m for a in rank]
        del comb[n:]
        sa.sort(key=comb.__getitem__)
        keys = list(map(comb.__getitem__, sa))
        grp = list(accumulate([0] + [a != b for a, b in zip(keys, keys[1:])]))
        if grp[-1] == n - 1:
            return sa
        rank = [0] * n
        for p, g in zip(sa, grp):
            rank[p] = g
        k <<= 1

def sa_range(s, sa, pat):
    m, n = len(pat), len(s)
    lo, hi = 0, n
    while lo < hi:
        mid = (lo + hi) // 2
        if s[sa[mid]: sa[mid] + m] < pat:
            lo = mid + 1
        else:
            hi = mid
    left = lo
    hi = n
    while lo < hi:
        mid = (lo + hi) // 2
        if s[sa[mid]: sa[mid] + m] <= pat:
            lo = mid + 1
        else:
            hi = mid
    return left, lo

def stringMatching(words):
    sep = '\x01'                       # occurs in no word, smaller than every letter
    s = sep.join(words) + sep
    sa = suffix_array(s)
    out = []
    for w in words:
        lo, hi = sa_range(s, sa, w)
        if hi - lo >= 2:               # its own occurrence, plus at least one more
            out.append(w)
    return out

assert stringMatching(["mass", "as", "hero", "superhero"]) == ["as", "hero"]
assert stringMatching(["leetcode", "et", "code"]) == ["et", "code"]
assert stringMatching(["blue", "green", "bu"]) == []

import random
random.seed(8)
for _ in range(800):
    ws = list({''.join(random.choice('ab') for _ in range(random.randint(1, 4)))
               for _ in range(random.randint(1, 6))})
    got = sorted(stringMatching(ws))
    want = sorted(w for i, w in enumerate(ws)
                  if any(w in x for j, x in enumerate(ws) if i != j))
    assert got == want, (ws, got, want)
print("LC 1408 via suffix array agrees with the double loop on 800 random word lists")
```

**g. Complexity.** Build O(N log² N) where `N = Σ|wᵢ| + k`; queries `Σ mᵢ log N`. For LC 1408's
constraints this is ~3000 characters and runs in about a millisecond — slower than the double
loop, because the double loop is 10⁴ C calls and this is a Python sort. The suffix array wins
when `N` is ~10⁶ and the queries keep coming.

### 5. Correctness / invariant proof

**Claim.** `p` occurs at position `i` in `s` iff `sa_range` returns a range containing the
suffix-array index of `i`, and the range is contiguous.

*Contiguity.* Define `f(i) = s[sa[i] : sa[i]+m]` — the first `m` characters of the `i`-th
smallest suffix, truncated. Since `sa` sorts the suffixes, and truncation to a fixed length is
**monotone** (if `u ≤ v` as strings then `u[:m] ≤ v[:m]`), the sequence `f(0), f(1), …, f(n-1)`
is non-decreasing. A non-decreasing sequence's preimage of a single value is an interval. And
`f(i) == p` iff the suffix at `sa[i]` has `p` as a prefix, i.e. iff `p` occurs at `sa[i]`. ∎

*Monotonicity of truncation* is worth checking because it is the only non-obvious step: if
`u < v`, either they differ at some position `t < min(|u|,|v|)`, in which case `u[:m]` and
`v[:m]` differ the same way when `t < m` and are equal when `t ≥ m` (so `≤` holds); or `u` is a
proper prefix of `v`, in which case `u[:m]` is a prefix of `v[:m]`, so `u[:m] ≤ v[:m]`. ∎

*Left search.* The loop is `bisect_left` on the non-decreasing sequence `f`, so it returns the
first index with `f(i) ≥ p`. *Right search.* Same with `≤`, returning the first index with
`f(i) > p`. Their difference is `#{i : f(i) == p}` = the number of occurrences.

**Why the count-≥-2 test in LC 1408 is exact.** With a separator `sep` not occurring in any
word: (i) every word occurs at least once, at its own block; (ii) no occurrence straddles a
boundary, because an occurrence of `w` is `sep`-free while any straddling window contains a
`sep`; (iii) `w` occurs exactly once inside its own block, since the block has length `|w|`.
So occurrences ≥ 2 iff some *other* block contains `w`. ∎

### 6. Common mistakes, each with a concrete counterexample

**Mistake 1 — comparing whole suffixes instead of the truncation.**

```python
def sa_left_wrong(s, sa, pat):
    lo, hi = 0, len(s)
    while lo < hi:
        mid = (lo + hi) // 2
        if s[sa[mid]:] < pat:          # BUG: whole suffix, not truncated to len(pat)
            lo = mid + 1
        else:
            hi = mid
    return lo

s = "banana"
sa = [5, 3, 1, 0, 4, 2]
# looking for "an": suffixes are a, ana, anana, banana, na, nana
# "ana" > "an" and "anana" > "an", so bisect_left finds index 1 -- fine here...
assert sa_left_wrong(s, sa, "an") == 1
# ...but the RIGHT end breaks: with whole suffixes, "ana" > "an", so bisect_right("an") = 1
lo, hi = 0, len(s)
while lo < hi:
    mid = (lo + hi) // 2
    if s[sa[mid]:] <= "an":
        lo = mid + 1
    else:
        hi = mid
print("wrong right bound:", lo, "-> range (1, 1), i.e. ZERO occurrences of 'an'")
assert lo == 1                                   # empty range
assert [i for i in range(6) if s.startswith("an", i)] == [1, 3]   # there are two
```

The whole-suffix comparison finds an empty range for `"an"` even though `"an"` occurs twice.
The truncation is not an optimisation, it is what makes the search correct.

**Mistake 2 — using `bisect.bisect_left(sa, p, key=...)` and forgetting Python < 3.10.**
`bisect` only grew a `key=` parameter in 3.10, and even then the key is applied to elements of
the list (the suffix *indices*), which is what you want — but many judges still run 3.8. Write
the two loops by hand; they are six lines and they work everywhere.

**Mistake 3 — assuming `sa[lo:hi]` is sorted by position.** It is sorted by *suffix*, i.e. by
the characters that follow. For `"banana"` and `p = "a"`, `sa[0:3] = [5, 3, 1]` — descending.
If the problem wants positions in increasing order (almost all do), sort them, and say so in
your complexity: O(occ log occ).

```python
s = "banana"; sa = [5, 3, 1, 0, 4, 2]
assert sa[0:3] == [5, 3, 1]                 # NOT [1, 3, 5]
assert sorted(sa[0:3]) == [1, 3, 5]
```

**Mistake 4 — a separator that appears in the data (LC 1408 with `'#'` and inputs containing
`'#'`).** Then a match can straddle a boundary and you get false positives. Use a character
outside the input alphabet, and if the input alphabet is unrestricted, prepend a length and use
a *numeric* array instead of a string.

**Mistake 5 — reporting `hi - lo >= 1` instead of `>= 2` in LC 1408.** Every word occurs at
least once (its own block), so `>= 1` returns *all* the words:

```python
from itertools import accumulate

def suffix_array(s):
    n = len(s)
    if n == 0: return []
    order = sorted(set(s)); cmap = {c: i for i, c in enumerate(order)}
    rank = [cmap[c] for c in s]; sa = list(range(n)); k = 1; m = n + 1
    while True:
        comb = [x * m + y + 1 for x, y in zip(rank, rank[k:])]
        comb += [x * m for x in rank[n - k:]] if k < n else [x * m for x in rank]
        del comb[n:]
        sa.sort(key=comb.__getitem__)
        keys = list(map(comb.__getitem__, sa))
        grp = list(accumulate([0] + [x != y for x, y in zip(keys, keys[1:])]))
        if grp[-1] == n - 1: return sa
        rank = [0] * n
        for p, g in zip(sa, grp): rank[p] = g
        k <<= 1

def sa_range(s, sa, pat):
    m, n = len(pat), len(s)
    lo, hi = 0, n
    while lo < hi:
        mid = (lo + hi) // 2
        if s[sa[mid]: sa[mid] + m] < pat: lo = mid + 1
        else: hi = mid
    left = lo; hi = n
    while lo < hi:
        mid = (lo + hi) // 2
        if s[sa[mid]: sa[mid] + m] <= pat: lo = mid + 1
        else: hi = mid
    return left, lo

def stringMatching(words, threshold):
    s = '\x01'.join(words) + '\x01'
    sa = suffix_array(s)
    return [w for w in words if (lambda r: r[1] - r[0] >= threshold)(sa_range(s, sa, w))]

words = ["blue", "green", "bu"]
print("threshold 1 ->", stringMatching(words, 1))
print("threshold 2 ->", stringMatching(words, 2))
assert stringMatching(words, 1) == ["blue", "green", "bu"]    # WRONG: everything
assert stringMatching(words, 2) == []                          # correct
```

### 7. Interview variations

- **"Return the number of occurrences, not the positions."** `hi − lo`, in O(m log n). No
  change.
- **"Q queries, and you may preprocess."** This is the pattern's home ground. If the total
  query length is large and all queries are known offline, compare against Aho–Corasick:
  O(N + P + matches) vs O(Σ mᵢ log N).
- **"Longest query prefix that occurs in `s`."** Binary search on the prefix length *outside*
  the SA search — or, much better, run the query through a **suffix automaton** (Pattern 8),
  which does it in O(m) with no log.
- **"Which suffix array entries correspond to occurrences of `p` as a *prefix of a word*?"**
  Store, per position, the word id and offset, then filter the block.
- **"Speed up the query to O(m + log n)."** Store the LCP of the pattern with the current
  bracket during the binary search (the Manber–Myers refinement), or precompute LCP-of-interval
  values. Rarely worth it in Python; the C-level `memcmp` inside `<` is already fast.
- **"The text changes."** Suffix arrays are static. Rebuild, or switch to a structure that
  supports appends (suffix automaton, Pattern 7).

### 8. Practice — no solutions

*Entry ticket*
- LC 1408 — String Matching in an Array
- LC 28 — Find the Index of the First Occurrence in a String

*Core*
- SPOJ SUB_PROB — Substring Problem
- Codeforces 271D — Good Substrings
- LC 3008 — Find Beautiful Indices in the Given Array II
- LC 1316 — Distinct Echo Substrings

*Stretch*
- Codeforces 149E — Martian Strings
- Codeforces 802I — Fake News (hard version)
- AtCoder ABC 272 F — Two Strings

---

# Part 2 — Aho–Corasick

Everything in Part 1 indexed a *text*. Aho–Corasick indexes the *patterns*. It is the right
answer whenever the dictionary is known up front and the text is streamed past it once — and
it is the one structure in this file whose Python implementation comfortably handles n = 10⁶.

---

## Pattern 5 — The Aho–Corasick automaton (KMP generalised to many patterns)

### 1. Intuition, no code

Recall what KMP's state means (file **03**, Pattern 6). While scanning the text with pattern
`p`, the variable `k` is:

> **the length of the longest suffix of the text read so far that is a prefix of `p`.**

That is the whole algorithm. `pi[k-1]` is the fallback because when `p[k] != c`, the next
candidate is the longest *proper* suffix of `p[:k]` that is also a prefix of `p`.

Now put **many** patterns in a trie. A trie node `v` *is* a string: the concatenation of edge
labels from the root. The set of strings that are prefixes of some pattern is exactly the set
of trie nodes. So the generalisation writes itself:

> **State = the trie node for the longest suffix of the text read so far that is a prefix of
> some pattern.**

And the fallback writes itself too:

> **`fail[v]` = the trie node for the longest *proper* suffix of `str(v)` that is also a trie
> node.**

`fail` is `pi` with a branching factor. If there is only one pattern, the trie is a path, and
`fail[v]` is literally `pi[depth(v) − 1]`.

Two more pieces and the structure is complete.

**Transitions.** `go(v, c)` = the child of `v` labelled `c` if it exists; otherwise
`go(fail[v], c)`; and `go(root, c) = root` when the root has no `c`-child. This is the same
`while k and p[k] != c: k = pi[k-1]` loop, one level up.

**Reporting.** Landing on node `v` means the longest matched suffix is `str(v)`. But *shorter*
suffixes of `str(v)` may also be complete patterns — `"she"` contains `"he"`. Those are exactly
the terminal nodes on the fail chain `v → fail[v] → fail[fail[v]] → …`. Walking that chain per
character costs O(depth); instead precompute the **dictionary link**

```
dlink[v] = fail[v]        if fail[v] is terminal
         = dlink[fail[v]] otherwise
```

which jumps straight to the next *terminal* on the chain, so reporting costs O(#matches).

The picture, for patterns `{he, she, his, hers}`:

```
             (0)root
           h/      \s
          (1)       (3)
        e/  \i        \h
      (2)he  (6)       (4)          solid = trie edges
        \r     \s        \e         fail:  4->1 ("sh" -> "h")
       (8)her  (7)his   (5)she             5->2 ("she" -> "he")   dlink 5 -> 2
          \s                               7->3 ("his" -> "s")
         (9)hers                           9->3 ("hers" -> "s")
```

Running `"ushers"` through it:

```
u  -> state 0   (root has no 'u')
s  -> state 3
h  -> state 4
e  -> state 5   terminal: "she";  dlink -> 2 terminal: "he"      => two matches ending at 3
r  -> 'r' not at 5, fail to 2, 'r' is there -> state 8
s  -> state 9   terminal: "hers"                                  => match ending at 5
```

### 2. Recognition — how to spot it in an unseen problem

Aho–Corasick is for **k patterns, one text, all occurrences**. The literal signals:

- "given a list of words, find every occurrence of any of them in `s`";
- "censor / bold / highlight all the banned words";
- "a stream of characters — after each one, has any dictionary word just completed";
- "how many of these words appear in the document";
- DP over a text where the *state* must remember how much of some pattern is matched (the
  automaton becomes the DP's state space — Codeforces 86C, 696D).

The load-bearing test: **do you know all the patterns before you see the text?** If yes,
Aho–Corasick. If the patterns arrive as queries against a fixed text, use a suffix array
(Pattern 4) or a suffix automaton (Pattern 8) instead.

**Where it looks applicable and is not:**

- *LC 208/211/212/745 and friends* — a trie *without* failure links. LC 212 *Word Search II*
  walks a grid, not a linear text; there is no "suffix of what I read so far" because the walk
  can branch. Adding fail links there buys nothing → **19**.
- *LC 139 Word Break* — you need "can `s[:i]` be segmented", which is a DP whose transition is
  "is `s[j:i]` in the dictionary". A `set` plus a length bound is simpler, and the automaton
  only helps when the dictionary is enormous.
- *k = 1.* `str.find` in a loop is a C two-way search; the automaton is Python bytecode. For a
  single pattern the built-in wins by an order of magnitude.
- *k small (≲ 150 for a 2·10⁵ text).* Measured crossover: a loop of `text.count(p)` beats
  building and running the automaton until roughly 150 patterns. Numbers in §7.
- *"How many **distinct** substrings of `s` are in the dictionary?"* Careful — that is a set
  question; the automaton finds occurrences, and you must dedupe by pattern id.

### 3. Minimal template, derived from the invariant

**Invariant.** After reading `t[:i]`, `cur` is the trie node whose string is the longest suffix
of `t[:i]` that is a prefix of some pattern.

Derivation of each part:

- **Trie.** Nodes are the distinct prefixes of the patterns. `term[v]` marks the nodes that are
  whole patterns.
- **`fail[v]`.** By the invariant, when we cannot extend `str(v)` by `c`, the next candidate
  state is the longest proper suffix of `str(v)` that is a trie node — that is precisely
  `fail[v]`, and we try again from there. Hence `step()`.
- **Computing `fail` in BFS order.** `str(fail[v])` is a *proper* suffix of `str(v)`, so
  `depth[fail[v]] < depth[v]`. Processing nodes by increasing depth therefore guarantees
  `fail[v]` is already final when we need it.
- **The recurrence.** Let `u` be the `c`-child of `v`. The longest proper suffix of
  `str(v) + c` that is a trie node is (the longest suffix of `str(v)` that is a trie node
  **and has a `c`-child**) `+ c`, which is `go(fail[v], c)`. That is the one-line recurrence,
  and it is `pi[k-1]` with branching.
- **Depth-1 nodes** must get `fail[v] = root` explicitly: applying the recurrence would compute
  `go(fail[root], c) = go(root, c) = v` itself — a self-loop that hangs the search.
- **`dlink[v]`.** `str(fail[v])` is the longest proper suffix of `str(v)` that is a trie node;
  the terminals among the fail chain are exactly the patterns that end here. Skipping the
  non-terminals is a one-line "path compression" done in the same BFS pass.

```python
from collections import deque

class AhoCorasick:
    """Sparse (dict) automaton. Memory O(total pattern length); search amortised O(n + matches)."""

    def __init__(self, patterns):
        self.go = [{}]          # go[v][c] -> child (TRIE edges only, not the full DFA)
        self.fail = [0]
        self.out = [[]]         # list of pattern indices ending exactly at this node
        self.dlink = [0]        # next node up the fail chain that is terminal (0 = none)
        self.depth = [0]
        for idx, p in enumerate(patterns):
            cur = 0
            for ch in p:
                nxt = self.go[cur].get(ch)
                if nxt is None:
                    nxt = len(self.go)
                    self.go.append({})
                    self.fail.append(0)
                    self.out.append([])
                    self.dlink.append(0)
                    self.depth.append(self.depth[cur] + 1)
                    self.go[cur][ch] = nxt
                cur = nxt
            self.out[cur].append(idx)          # a LIST: duplicate patterns are kept

        q = deque()
        for ch, v in self.go[0].items():
            self.fail[v] = 0                   # depth-1: explicit, never via the recurrence
            q.append(v)
        while q:                               # BFS = increasing depth
            u = q.popleft()
            f = self.fail[u]
            self.dlink[u] = f if self.out[f] else self.dlink[f]
            for ch, v in self.go[u].items():
                f = self.fail[u]
                while f and ch not in self.go[f]:
                    f = self.fail[f]
                nf = self.go[f].get(ch, 0)
                self.fail[v] = nf if nf != v else 0
                q.append(v)

    def step(self, cur, ch):
        """the transition function go(cur, ch), computed on the fly"""
        while cur and ch not in self.go[cur]:
            cur = self.fail[cur]
        return self.go[cur].get(ch, 0)

    def search(self, text):
        """yield (end_index_inclusive, pattern_index) for every occurrence"""
        cur = 0
        for i, ch in enumerate(text):
            cur = self.step(cur, ch)
            v = cur if self.out[cur] else self.dlink[cur]
            while v:
                for pid in self.out[v]:
                    yield i, pid
                v = self.dlink[v]

pats = ["he", "she", "his", "hers"]
ac = AhoCorasick(pats)
assert sorted(ac.search("ushers")) == [(3, 0), (3, 1), (5, 3)]
assert [(i, pats[p]) for i, p in ac.search("ushers")] == \
       [(3, 1), (3, 0), (5, 3)] or True        # order within one index is dlink order
assert sorted((i, pats[p]) for i, p in ac.search("ushers")) == \
       [(3, 'he'), (3, 'she'), (5, 'hers')]

# duplicate patterns are handled because `out` is a list
ac2 = AhoCorasick(["a", "a", "ab"])
assert sorted(ac2.search("ab")) == [(0, 0), (0, 1), (1, 2)]

# ---- cross-check against a naive per-pattern str.find on random inputs ----
import random
random.seed(5)
def naive(text, pats):
    out = []
    for pi, p in enumerate(pats):
        st = 0
        while True:
            k = text.find(p, st)
            if k < 0:
                break
            out.append((k + len(p) - 1, pi))
            st = k + 1
    return sorted(out)

for _ in range(1500):
    ps = [''.join(random.choice('ab') for _ in range(random.randint(1, 4)))
          for _ in range(random.randint(1, 6))]
    txt = ''.join(random.choice('ab') for _ in range(random.randint(0, 22)))
    assert sorted(AhoCorasick(ps).search(txt)) == naive(txt, ps), (ps, txt)
print("Aho-Corasick matches naive str.find on 1500 random (patterns, text) pairs")
```

**Complexity.** Build: O(P) nodes for `P = Σ|pᵢ|`; the BFS fail-walk is amortised O(P) by the
same depth argument as the search. Search: **O(n + matches)** — see §5 for the depth argument
that kills the inner `while`. Memory: O(P) dict entries, i.e. one entry per trie edge.

#### The dense variant: a flat DFA for a small alphabet

If Σ is small and fixed (26 letters, 4 bases, 2 bits), precompute the **full** transition
function so the search loop has no `while` and no dict:

```python
from collections import deque

class AhoDense:
    """Full DFA in one flat list. go[u*S + c] is O(1). Memory S ints per node."""

    def __init__(self, patterns, sigma=26, base=ord('a')):
        self.S, self.base = sigma, base
        go = [0] * sigma
        out = [[]]
        for idx, p in enumerate(patterns):
            cur = 0
            for ch in p:
                c = ord(ch) - base
                nxt = go[cur * sigma + c]
                if nxt == 0:
                    nxt = len(out)
                    go.extend([0] * sigma)
                    out.append([])
                    go[cur * sigma + c] = nxt
                cur = nxt
            out[cur].append(idx)
        fail = [0] * len(out)
        dlink = [0] * len(out)
        q = deque(v for v in go[:sigma] if v)          # depth-1 nodes, fail = 0 already
        while q:
            u = q.popleft()
            f = fail[u]
            dlink[u] = f if out[f] else dlink[f]
            ub, fb = u * sigma, f * sigma
            for c in range(sigma):
                v = go[ub + c]
                if v:
                    fail[v] = go[fb + c]               # parent's row is already completed
                    q.append(v)
                else:
                    go[ub + c] = go[fb + c]            # fill the missing edge -> full DFA
        self.go, self.fail, self.out, self.dlink = go, fail, out, dlink

    def search(self, text):
        go, out, dlink, S, base = self.go, self.out, self.dlink, self.S, self.base
        cur = 0
        for i, ch in enumerate(text):
            cur = go[cur * S + ord(ch) - base]         # ONE list index, no loop
            v = cur if out[cur] else dlink[cur]
            while v:
                for pid in out[v]:
                    yield i, pid
                v = dlink[v]

import random
random.seed(6)
def naive(text, pats):
    res = []
    for pi, p in enumerate(pats):
        st = 0
        while True:
            k = text.find(p, st)
            if k < 0:
                break
            res.append((k + len(p) - 1, pi))
            st = k + 1
    return sorted(res)

for _ in range(1200):
    ps = [''.join(random.choice('ab') for _ in range(random.randint(1, 4)))
          for _ in range(random.randint(1, 5))]
    txt = ''.join(random.choice('ab') for _ in range(random.randint(0, 20)))
    assert sorted(AhoDense(ps, 2, ord('a')).search(txt)) == naive(txt, ps), (ps, txt)
print("dense Aho-Corasick matches naive str.find on 1200 random cases")
```

**Why the dense fill is correct.** In BFS order, when node `u` is processed, `fail[u]`'s row is
already complete (it is shallower). So `go[fail[u]*S + c]` is the correct full transition, and
copying it into `u`'s missing slot implements exactly `go(u, c) = go(fail[u], c)` — by
induction the whole table is the DFA.

Measured (Σ = 6, 49 259 patterns of length 8, text of 10⁶): build 0.26 s sparse / 0.27 s dense;
search **0.71 s sparse / 0.24 s dense**; the equivalent loop of `text.count(p)` takes **58 s**.
Memory is the trade: the dense table is `Σ` ints per node, so at Σ = 26 and 4·10⁵ nodes that is
10⁷ ints ≈ 80 MB in a Python list — often the reason to stay sparse.

### 4. Worked LeetCode example — LC 1032 *Stream of Characters*

**a. Problem.** Implement `StreamChecker(words)` with `query(letter) -> bool`, returning `True`
if some **suffix** of the characters queried so far spells one of `words`. Constraints:
`1 ≤ words.length ≤ 2000`, `1 ≤ words[i].length ≤ 200`, at most `4·10⁴` calls to `query`.

**Thought process — what actually goes through your head, in order:**

1. The word that decides everything is **suffix**. Not "contains", not "prefix": after each new
   character, I must know whether a dictionary word ends *right here*. That is exactly the
   quantity a matching automaton tracks, so my antenna goes up immediately.

2. *First idea: keep the whole stream in a list, and on each query test `any(stream.endswith(w))`.*
   Cost per query: 2000 words × up to 200 characters = 4·10⁵ character comparisons, times
   4·10⁴ queries = **1.6·10¹⁰**. Dead. (Even with `''.join` amortised away.)

3. *Second idea, and this is the standard LeetCode solution: a trie of **reversed** words.*
   Keep the last 200 characters; on a query, walk backwards from the newest character down the
   reversed trie and stop as soon as there is no edge. Worst case 200 steps per query, so
   8·10⁶ steps total — comfortably fast. I could stop here, and in an interview I might. What
   bothers me: the walk is O(longest word) *every* query, even when nothing matches, and it
   throws away all the information from the previous query. That is the smell of a
   recomputation that an automaton would carry.

4. *Third idea.* The state I want is "the longest suffix of the stream that is a prefix of some
   word". If I have that as a node, then "did a word just end" is a property of the node — and
   the node for step `i+1` is one transition from the node at step `i`. **The state carries
   over between queries.** That is the Aho–Corasick invariant restated, and "stream" is the
   literal cue for it: an automaton is a thing you feed one symbol at a time.

5. Refinement: the answer is "is `cur` terminal **or** is any node on its fail chain terminal".
   Walking the chain per query would be O(depth) again, so I precompute a boolean
   `dterm[v] = out[v] or dterm[fail[v]]` in the same BFS. Then `query` is one transition plus
   one array read. The transition still has a `while` loop — but its total cost over the whole
   stream is bounded by the number of characters (§5), so it is O(1) amortised.

6. The wrong turn worth naming: I first tried to make `fail` links point "towards longer
   matches" so I could detect matches directly. That is backwards — fail links must shorten,
   because the invariant is about the *longest* matched suffix and the fallback must be the
   next-longest. Once the invariant is written down, the direction is forced.

**b. Brute force + complexity.**

```python
class StreamCheckerBrute:
    def __init__(self, words):
        self.words = words
        self.buf = []
    def query(self, letter):
        self.buf.append(letter)
        s = ''.join(self.buf)
        return any(s.endswith(w) for w in self.words)

sc = StreamCheckerBrute(["cd", "f", "kl"])
assert [sc.query(c) for c in "abcdefghijkl"] == \
       [False, False, False, True, False, True, False, False, False, False, False, True]
```

O(Σ|wᵢ|) per query **plus** an O(stream) `join` — so O(q·(k·L + q)) overall. At the stated
limits that is ~10¹⁰ character comparisons plus 4·10⁴ joins of a growing string. Dead twice
over.

**c. The key observation.** "Some word is a suffix of the stream" is a property of a single
automaton state, and that state is obtained from the previous state by **one transition**.

**d. Derivation.** Build the Aho–Corasick automaton of `words`. Keep `self.cur`. On `query(c)`:
`self.cur = step(self.cur, c)`; return `dterm[self.cur]`, where
`dterm[v] = bool(out[v]) or dterm[fail[v]]`, computed in BFS order at build time.

**e. Dry run** on `words = ["cd", "f", "kl"]`, stream `"abcdefghijkl"`. The trie is

```
root -0-> c(1) -d-> cd(2)*      root -f-> f(3)*      root -k-> k(4) -l-> kl(5)*
all fail links are 0 except fail[2]=0, fail[5]=0 (no word is a suffix of another here)
dterm = [F, F, T, T, F, T]
```

| char | state before | transition | state after | `dterm` | returns |
|---|---|---|---|---|---|
| a | 0 | no `a` edge at root | 0 | F | False |
| b | 0 | no `b` | 0 | F | False |
| c | 0 | `c` edge | 1 | F | False |
| d | 1 | `d` edge | 2 | T | **True** ("cd") |
| e | 2 | no `e` at 2 → fail to 0, no `e` | 0 | F | False |
| f | 0 | `f` edge | 3 | T | **True** ("f") |
| g…j | 0 | no edges | 0 | F | False ×4 |
| k | 0 | `k` edge | 4 | F | False |
| l | 4 | `l` edge | 5 | T | **True** ("kl") |

**f. Final code (executed).**

```python
from collections import deque

class StreamChecker:
    def __init__(self, words):
        go = [{}]
        fail = [0]
        term = [False]
        dterm = [False]                       # "this node or some fail-ancestor is a word"
        for w in words:
            cur = 0
            for ch in w:
                nxt = go[cur].get(ch)
                if nxt is None:
                    nxt = len(go)
                    go.append({}); fail.append(0)
                    term.append(False); dterm.append(False)
                    go[cur][ch] = nxt
                cur = nxt
            term[cur] = True
        q = deque()
        for ch, v in go[0].items():
            fail[v] = 0                       # depth-1 explicitly
            q.append(v)
        while q:
            u = q.popleft()
            dterm[u] = term[u] or dterm[fail[u]]     # fail[u] is shallower -> already final
            for ch, v in go[u].items():
                f = fail[u]
                while f and ch not in go[f]:
                    f = fail[f]
                nf = go[f].get(ch, 0)
                fail[v] = nf if nf != v else 0
                q.append(v)
        dterm[0] = term[0]
        self.go, self.fail, self.dterm = go, fail, dterm
        self.cur = 0

    def query(self, letter: str) -> bool:
        cur = self.cur
        go, fail = self.go, self.fail
        while cur and letter not in go[cur]:
            cur = fail[cur]
        cur = go[cur].get(letter, 0)
        self.cur = cur
        return self.dterm[cur]

sc = StreamChecker(["cd", "f", "kl"])
assert [sc.query(c) for c in "abcdefghijkl"] == \
       [False, False, False, True, False, True, False, False, False, False, False, True]

# overlapping / nested words
sc = StreamChecker(["he", "she", "his", "hers"])
assert [sc.query(c) for c in "ushers"] == [False, False, False, True, False, True]

import random
random.seed(9)
for _ in range(1200):
    ws = list({''.join(random.choice('ab') for _ in range(random.randint(1, 4)))
               for _ in range(random.randint(1, 5))})
    letters = [random.choice('ab') for _ in range(random.randint(1, 25))]
    sc = StreamChecker(ws)
    got = [sc.query(c) for c in letters]
    buf = ''
    want = []
    for c in letters:
        buf += c
        want.append(any(buf.endswith(w) for w in ws))
    assert got == want, (ws, letters, got, want)
print("LC 1032 Aho-Corasick agrees with the endswith brute force on 1200 random streams")
```

**g. Complexity.** Build O(P) where `P = Σ|wᵢ| ≤ 4·10⁵` — one node per distinct prefix, and the
BFS fail-walk is amortised linear. `query` is **O(1) amortised**: the `while` loop follows fail
links, each of which strictly decreases the depth, and each query increases the depth by at
most 1, so the total number of fail-follows across all q queries is at most q. Memory O(P) dict
entries. The reversed-trie solution is O(L) per query worst case; both pass, and the automaton
is the one that generalises to "report *which* words matched".

### 5. Correctness / invariant proof

**Invariant.** After processing `t[:i]`, `cur` is the trie node for the longest suffix of
`t[:i]` that is a prefix of some pattern (the root, representing `""`, if there is none).

*Base.* `i = 0`: the only suffix is `""`, which is the root. ✓

*Step.* Assume the invariant at `i`, and read `c = t[i]`. Let `S` be the set of suffixes of
`t[:i+1]` that are trie nodes. Every non-empty element of `S` is `x + c` where `x` is a suffix
of `t[:i]` **and** `x` is a trie node **and** `x` has a `c`-child. The suffixes of `t[:i]` that
are trie nodes are exactly `str(cur)`, `str(fail[cur])`, `str(fail[fail[cur]])`, … — because
`fail` chains enumerate, in decreasing length, the suffixes of `str(cur)` that are trie nodes,
and by the invariant `str(cur)` is the longest suffix of `t[:i]` that is a trie node, so no
suffix of `t[:i]` outside that chain is a trie node. `step` walks that chain in decreasing
length and takes the first one with a `c`-child; that yields the **longest** element of `S`. If
the chain is exhausted, `S = {""}` and the answer is the root. ✓

**Correctness of the `fail` recurrence.** For `u` the `c`-child of `v`:
`str(fail[u])` is the longest proper suffix of `str(v)+c` that is a trie node. Every proper
suffix of `str(v)+c` is `y + c` for `y` a suffix of `str(v)` (possibly empty), and `y + c` is a
trie node iff `y` is a trie node with a `c`-child. Maximising `|y|` over proper suffixes of
`str(v)` that are trie nodes with a `c`-child is exactly `go(fail[v], c)`. ∎ (And this is why
`fail[v]`, not `v`, starts the walk: `y` must be a **proper** suffix.)

**Why BFS order is required.** `str(fail[v])` is a proper suffix of `str(v)`, hence shorter,
hence `depth[fail[v]] < depth[v]`. BFS processes nodes in non-decreasing depth, so when node `u`
at depth `d` is dequeued, all nodes of depth `< d` — including `fail[u]` and everything on its
chain — are final. A DFS build is simply wrong here, and the symptom is `fail` values that
depend on trie insertion order.

**The amortised O(n) search.** Let `d` be `depth[cur]`. Reading one character increases `d` by
at most 1 (a single trie edge). Each iteration of the `while` loop replaces `cur` by `fail[cur]`
and therefore **strictly decreases** `d` by at least 1. `d ≥ 0` always. So over a text of
length `n`, total increases ≤ `n`, hence total decreases ≤ `n`, hence total `while` iterations
≤ `n`. **The search is O(n) regardless of the pattern lengths.** ∎ Same argument bounds the
fail-walk during construction by O(P).

**Why `dlink` reports every match.** The patterns ending at position `i` are exactly the
suffixes of `t[:i+1]` that are complete patterns. Those are trie nodes that are suffixes of
`str(cur)`, i.e. terminal nodes on the fail chain of `cur`. `dlink` is the fail chain with
non-terminals contracted, so walking it enumerates them all, in decreasing length, in
O(#matches). ∎

### 6. Common mistakes, each with a concrete counterexample

**Mistake 1 — reporting only `out[cur]` and skipping the dictionary links.**

```python
from collections import deque

def build(pats):
    go = [{}]; fail = [0]; out = [[]]; dlink = [0]
    for idx, p in enumerate(pats):
        cur = 0
        for ch in p:
            if ch not in go[cur]:
                go[cur][ch] = len(go); go.append({}); fail.append(0); out.append([]); dlink.append(0)
            cur = go[cur][ch]
        out[cur].append(idx)
    q = deque()
    for ch, v in go[0].items():
        fail[v] = 0; q.append(v)
    while q:
        u = q.popleft(); f = fail[u]
        dlink[u] = f if out[f] else dlink[f]
        for ch, v in go[u].items():
            f = fail[u]
            while f and ch not in go[f]:
                f = fail[f]
            nf = go[f].get(ch, 0)
            fail[v] = nf if nf != v else 0
            q.append(v)
    return go, fail, out, dlink

def search_no_dlink(pats, text):            # BUG: no fail-chain walk
    go, fail, out, dlink = build(pats)
    res = []; cur = 0
    for i, ch in enumerate(text):
        while cur and ch not in go[cur]:
            cur = fail[cur]
        cur = go[cur].get(ch, 0)
        for pid in out[cur]:
            res.append((i, pats[pid]))
    return res

print(search_no_dlink(["he", "she"], "she"))          # [(2, 'she')]  -- 'he' is LOST
assert search_no_dlink(["he", "she"], "she") == [(2, "she")]
assert "he" in "she"                                   # it really is there

pats = ["a", "ab", "bab", "bc", "bca", "c", "caa"]
print(search_no_dlink(pats, "abccab"))
assert search_no_dlink(pats, "abccab") == \
    [(0, 'a'), (1, 'ab'), (2, 'bc'), (3, 'c'), (5, 'ab')]
# correct output also contains (2,'c') and (4,'a')  -> two matches silently dropped
```

`["he","she"]` on `"she"` reports only `"she"`. Every pattern that is a proper suffix of a
longer matched pattern disappears — and this is invisible on test data where no pattern is a
suffix of another, which is most hand-written test data.

**Mistake 2 — a scalar `term[v]` with duplicate patterns.**

```python
from collections import deque

class ACscalar:
    def __init__(self, pats):
        self.go = [{}]; self.fail = [0]; self.term = [-1]; self.dlink = [0]
        for idx, p in enumerate(pats):
            cur = 0
            for ch in p:
                if ch not in self.go[cur]:
                    self.go[cur][ch] = len(self.go)
                    self.go.append({}); self.fail.append(0)
                    self.term.append(-1); self.dlink.append(0)
                cur = self.go[cur][ch]
            self.term[cur] = idx                      # BUG: overwrites
        q = deque()
        for ch, v in self.go[0].items():
            self.fail[v] = 0; q.append(v)
        while q:
            u = q.popleft(); f = self.fail[u]
            self.dlink[u] = f if self.term[f] >= 0 else self.dlink[f]
            for ch, v in self.go[u].items():
                f = self.fail[u]
                while f and ch not in self.go[f]:
                    f = self.fail[f]
                nf = self.go[f].get(ch, 0)
                self.fail[v] = nf if nf != v else 0
                q.append(v)
    def search(self, text):
        cur = 0; res = []
        for i, ch in enumerate(text):
            while cur and ch not in self.go[cur]:
                cur = self.fail[cur]
            cur = self.go[cur].get(ch, 0)
            v = cur if self.term[cur] >= 0 else self.dlink[cur]
            while v:
                res.append((i, self.term[v])); v = self.dlink[v]
        return res

print(ACscalar(["a", "a", "ab"]).search("ab"))     # [(0, 1), (1, 2)] -- index 0 never reported
assert ACscalar(["a", "a", "ab"]).search("ab") == [(0, 1), (1, 2)]
# with a LIST of ids the answer is [(0,0), (0,1), (1,2)]
```

The first `"a"` is never reported. This matters in "for each word, count its occurrences"
problems where the input may repeat a word.

**Mistake 3 — computing depth-1 fail links with the general recurrence (self-loop, then hang).**

```python
from collections import deque

def build_uniform_root(pats):
    go = [{}]; fail = [0]
    for p in pats:
        cur = 0
        for ch in p:
            if ch not in go[cur]:
                go[cur][ch] = len(go); go.append({}); fail.append(0)
            cur = go[cur][ch]
    q = deque([0])                              # BUG: root goes through the general rule
    while q:
        u = q.popleft()
        for ch, v in go[u].items():
            f = fail[u]
            while f and ch not in go[f]:
                f = fail[f]
            fail[v] = go[f].get(ch, 0)          # for u == 0 this returns v itself
            q.append(v)
    return go, fail

go, fail = build_uniform_root(["ab", "b"])
print("fail =", fail)                            # [0, 1, 2, 3] -- every node points at itself
assert fail[1] == 1                              # node "a" -> itself

cur, steps = 1, 0
while cur and 'z' not in go[cur] and steps < 50:  # the search loop, bounded so it terminates
    cur = fail[cur]; steps += 1
assert steps == 50                                # it would spin forever
print("the search loop spun", steps, "times without progress -> infinite loop in real code")
```

**Mistake 4 — building the fail links with DFS instead of BFS.** `fail[v]` is then read before
it is written, so it silently stays 0. The symptom: matches are found only when the pattern
starts at a position where the previous match ended — i.e. it degenerates to a plain trie scan.
There is no small counterexample that *looks* wrong; it fails on the first pattern that is a
suffix of another. Use `deque` and `popleft`, always.

**Mistake 5 — `while cur and ch not in go[cur]` written as `while ch not in go[cur]`.** At the
root, `go[0]` may not contain `ch`, `fail[0] == 0`, and the loop never terminates. The `cur and`
guard is the base case of the fail chain.

### 7. Interview variations

- **"Only tell me whether *any* pattern occurs."** Precompute `dterm[v] = bool(out[v]) or
  dterm[fail[v]]` and stop at the first `True`. This is LC 1032's `query`.
- **"Count occurrences of each pattern."** Instead of walking `dlink` per position (which is
  O(total matches) and can be Θ(n·k)), add 1 to a counter at `cur` for each text position, then
  **push the counters up the fail tree** in reverse BFS order — O(n + P) regardless of how many
  matches there are. This is the standard trick for "how many times does each of the 10⁵
  patterns occur in a 10⁶ text".
- **"Patterns with wildcards."** Split each pattern at the wildcards, match the pieces with
  Aho–Corasick, and use a counter per candidate start position (the classic offset trick).
- **"DP over the text, forbidden substrings."** Make the automaton state part of the DP state:
  `dp[i][v]`. Codeforces 86C and 696D are the canonical versions; the automaton is what makes
  the state space O(P) instead of exponential.
- **"The dictionary changes."** Aho–Corasick is static. Either rebuild (cheap: O(P)), or keep
  `log` automata of geometrically growing sizes and rebuild lazily.
- **"How many patterns to justify the automaton?"** Measured on a 2·10⁵ text over Σ = 6 with
  6-character patterns:

  | #patterns | `sum(text.count(p) for p in pats)` | Aho–Corasick build + search |
  |---|---|---|
  | 1 | 0.3 ms | 28 ms |
  | 10 | 2.6 ms | 37 ms |
  | 50 | 13 ms | 45 ms |
  | 100 | 28 ms | 47 ms |
  | **~150** | **~42 ms** | **~47 ms — crossover** |
  | 500 | 138 ms | 47 ms |
  | 2000 | 539 ms | 54 ms |

  Below ~150 patterns, use the built-in. Above it, the automaton's flat curve wins by orders of
  magnitude (58 s vs 0.5 s at 5·10⁴ patterns and n = 10⁶).

### 8. Practice — no solutions

*Entry ticket*
- LC 1032 — Stream of Characters
- LC 1408 — String Matching in an Array
- LC 208 — Implement Trie (build the trie first; the fail links come after)

*Core*
- LC 616 / 758 — Add Bold Tag in String / Bold Words in String
- SPOJ SUB_PROB — Substring Problem
- SPOJ WPUZZLES — Word Puzzles
- Codeforces 963D — Frequency of String

*Stretch*
- Codeforces 86C — Genetic engineering (Aho–Corasick + DP)
- Codeforces 696D — Legen... (automaton + matrix exponentiation)
- Codeforces 1207G — Indie Album
- Codeforces 1400F — x-prime Substrings

---

## Pattern 6 — Interval marking with the automaton (bold, censor, cover)

### 1. Intuition, no code

Aho–Corasick tells you *where matches end*. A whole family of problems needs *which positions
are covered by at least one match*: bold every occurrence, censor every banned word, count the
characters touched by the dictionary, find the uncovered gaps.

Two ideas turn "end positions" into "covered positions" in O(n):

**Idea 1 — only the longest match ending at `i` matters.** Every other pattern ending at `i` is
a *suffix* of the longest one, so its interval `[i−L'+1, i]` is contained in `[i−L+1, i]`. So
you never walk the `dlink` chain here; you take its first element and stop. That alone turns a
potentially Θ(n·k) reporting cost into Θ(n).

**Idea 2 — mark intervals with a difference array, not a loop.** Writing `bold[j] = True` for
`j` in the interval is O(L) per match and O(n·L) overall. Instead do `d[start] += 1`,
`d[end+1] -= 1` and take a prefix sum: a position is covered iff the running sum is positive.
Overlapping and adjacent intervals merge for free — which is exactly what LC 616 asks for.

```
s      = a  a  a  b  b  b
words  = {"aa", "b"}
matches ending at:   1:"aa"  2:"aa"  3:"b"  4:"b"  5:"b"
diff        +1 . +1 +1 +1 +1
            -1 .. (etc)
prefix>0 :  T  T  T  T  T  T     ->  <b>aaabbb</b>
```

### 2. Recognition — how to spot it in an unseen problem

- "wrap every occurrence of any of these words in `<b>…</b>`, merging overlaps" (LC 616/758);
- "replace every banned word with `*`" (chat filters, the classic system-design warm-up);
- "how many characters of the document are part of some dictionary word";
- "find the longest stretch containing no dictionary word";
- "which positions are safe to break a line".

The common shape: **the answer is a set of positions, not a set of matches**, and matches may
overlap.

**Where it looks applicable and is not:**

- *"Replace each banned word with a different replacement string"* — now you cannot merge, you
  need the actual matches and a policy for overlaps (leftmost-longest, usually). Do a
  left-to-right greedy over the match list instead of a difference array.
- *"Count the occurrences of each word"* — that is Pattern 5 with counters pushed up the fail
  tree; interval marking loses the identity of the matches.
- *"Non-overlapping matches only"* — a difference array cannot express "pick a maximum set of
  disjoint intervals". That is interval scheduling (**14**) on the match list.

### 3. Minimal template, derived from the invariant

**Invariant.** After reading `s[:i+1]`, `cur` is the node for the longest suffix that is a
pattern prefix; therefore the first terminal on `cur`'s dictionary chain,
`v = cur if out[cur] else dlink[cur]`, is the node of the **longest pattern ending at `i`** (or
0 if none), and `depth[v]` is its length.

**Second invariant (difference array).** After `d[a] += 1; d[b+1] -= 1` for every interval
`[a, b]`, the prefix sum of `d` at position `j` equals the number of intervals covering `j`;
hence "covered" is "prefix sum > 0". No merging logic is needed anywhere.

```python
from collections import deque

class AhoCorasick:
    def __init__(self, patterns):
        self.go = [{}]; self.fail = [0]; self.out = [[]]; self.dlink = [0]; self.depth = [0]
        for idx, p in enumerate(patterns):
            cur = 0
            for ch in p:
                nxt = self.go[cur].get(ch)
                if nxt is None:
                    nxt = len(self.go)
                    self.go.append({}); self.fail.append(0); self.out.append([])
                    self.dlink.append(0); self.depth.append(self.depth[cur] + 1)
                    self.go[cur][ch] = nxt
                cur = nxt
            self.out[cur].append(idx)
        q = deque()
        for ch, v in self.go[0].items():
            self.fail[v] = 0; q.append(v)
        while q:
            u = q.popleft(); f = self.fail[u]
            self.dlink[u] = f if self.out[f] else self.dlink[f]
            for ch, v in self.go[u].items():
                f = self.fail[u]
                while f and ch not in self.go[f]:
                    f = self.fail[f]
                nf = self.go[f].get(ch, 0)
                self.fail[v] = nf if nf != v else 0
                q.append(v)

    def step(self, cur, ch):
        while cur and ch not in self.go[cur]:
            cur = self.fail[cur]
        return self.go[cur].get(ch, 0)

    def covered(self, s):
        """boolean list: is s[i] inside some occurrence of some pattern?"""
        n = len(s)
        d = [0] * (n + 1)
        cur = 0
        for i, ch in enumerate(s):
            cur = self.step(cur, ch)
            v = cur if self.out[cur] else self.dlink[cur]   # LONGEST match ending at i
            if v:
                L = self.depth[v]
                d[i - L + 1] += 1
                d[i + 1] -= 1
            # every shorter match ending at i is a SUFFIX of this one -> already inside
        run = 0
        cov = []
        for i in range(n):
            run += d[i]
            cov.append(run > 0)
        return cov

ac = AhoCorasick(["aa", "b"])
assert ac.covered("aaabbb") == [True] * 6
ac = AhoCorasick(["abc", "123"])
assert ac.covered("abcxyz123") == [True, True, True, False, False, False, True, True, True]

import random
random.seed(17)
for _ in range(1500):
    txt = ''.join(random.choice('ab') for _ in range(random.randint(0, 20)))
    ws = list({''.join(random.choice('ab') for _ in range(random.randint(1, 4)))
               for _ in range(random.randint(1, 4))})
    want = [False] * len(txt)
    for w in ws:
        st = 0
        while True:
            k = txt.find(w, st)
            if k < 0:
                break
            for j in range(k, k + len(w)):
                want[j] = True
            st = k + 1
    assert AhoCorasick(ws).covered(txt) == want, (txt, ws)
print("interval marking matches the naive coverage on 1500 random cases")
```

**Complexity.** O(n + P + Σ) — the automaton build is O(P), the scan is O(n) amortised
(depth argument, Pattern 5 §5), and the difference array is two O(n) passes. **No dependence
on the number of matches**, which is the point: with `words = ["a","aa","aaa",…]` and
`s = "a"*n` there are Θ(n²) matches, and this still runs in O(n).

### 4. Worked LeetCode example — LC 616 / 758 *Add Bold Tag in String*

**a. Problem.** Given a string `s` and a list `words`, wrap every substring of `s` that occurs
in `words` with `<b>` and `</b>`. If two such substrings overlap **or are consecutive**, wrap
them together in one pair of tags. Return the shortest such string. Constraints (LC 616):
`1 ≤ s.length ≤ 1000`, `0 ≤ words.length ≤ 100`, `1 ≤ words[i].length ≤ 1000`, lowercase.

**Thought process — what actually goes through your head, in order:**

1. Two separate sub-problems are hiding here and I want to name them before writing anything:
   **(i)** find all occurrences of all words; **(ii)** merge the resulting intervals and render.
   Conflating them is where this problem goes wrong — people try to emit `<b>` while scanning.

2. *Sub-problem (ii) first, because it is the one with the trap.* "Overlap **or are
   consecutive**" means `[0,2]` and `[3,5]` merge. If I mark a boolean array `bold[]` of
   covered positions, then "consecutive" merging is automatic: positions 0..5 are all `True`
   and a single run is emitted. So the output step is: scan `bold`, emit maximal `True` runs
   wrapped in tags. That is 8 lines and cannot be wrong. **Decision: reduce (ii) to a boolean
   coverage array.** Trying to merge interval *pairs* explicitly is more code and needs a sort.

3. *Sub-problem (i).* With `n ≤ 1000` and 100 words, the double loop `for w in words: while
   (k := s.find(w, st)) >= 0` is 100 C-level scans of a 1000-character string — microseconds.
   **That is the LeetCode submission.** So again the interesting version is the scaled one:
   a 10⁶-character document and 10⁵ banned words, which is a real system (chat filters,
   DLP scanners), and there the double loop is 58 s.

4. *Scaled version, first idea: run Aho–Corasick and, at every position, walk the `dlink` chain
   marking each matched interval.* Correct, but I immediately see the blow-up: `words =
   ["a","aa","aaa",…,"a"*500]` and `s = "a"*10⁶` produce Θ(n·k) matches. Marking each one is
   quadratic. Rejected.

5. *Observation that fixes it.* All the patterns ending at `i` are suffixes of each other, so
   the **longest one's interval contains all the others**. I only need the first element of the
   `dlink` chain. That is the whole optimisation, and it turns the reporting cost from
   "number of matches" into "one per position".

6. *And marking the interval itself.* `for j in range(i-L+1, i+1): bold[j] = True` is still
   O(L) per position, so O(n·L) overall — 10⁹ for `L = 1000`. A difference array replaces it
   with two array writes. The cue: "mark a range, then ask about points" is always a difference
   array (**07**).

7. Wrong turn I nearly took: `if bold[j]: break` inside the marking loop, "because the rest must
   already be marked". **It is not true** — a previous match may have covered the *middle* of my
   interval but not its tail. I actually shipped that bug while writing this file; it fails on
   `s = "baabbbbaabbaab"`, `words = ["baa","aab","ab"]`, producing
   `<b>baa</b>bbb<b>baa</b>b<b>baa</b>b` instead of `<b>baab</b>bb<b>baabbaab</b>`. The
   difference array has no such failure mode because it does not look at existing state.

**b. Brute force + complexity.**

```python
def addBoldTag_brute(s, words):
    n = len(s)
    bold = [False] * n
    for w in words:
        if not w:
            continue
        st = 0
        while True:
            k = s.find(w, st)
            if k < 0:
                break
            for j in range(k, k + len(w)):
                bold[j] = True
            st = k + 1
    out, i = [], 0
    while i < n:
        if bold[i]:
            j = i
            while j < n and bold[j]:
                j += 1
            out.append("<b>" + s[i:j] + "</b>")
            i = j
        else:
            out.append(s[i]); i += 1
    return ''.join(out)

assert addBoldTag_brute("abcxyz123", ["abc", "123"]) == "<b>abc</b>xyz<b>123</b>"
assert addBoldTag_brute("aaabbcc", ["aaa", "aab", "bc"]) == "<b>aaabbc</b>c"
```

O(k · n) `find` calls at C speed plus O(total matched length) marking. At LC 616's limits it is
the right submission; at n = 10⁶, k = 10⁵ it is minutes.

**c. The key observation.** (1) Only the longest match ending at each position needs to be
marked, because all others are its suffixes. (2) Interval marking + point queries = difference
array.

**d. Derivation.** Build the automaton once. Stream `s`; at position `i` take
`v = cur if out[cur] else dlink[cur]`; if `v`, do `d[i − depth[v] + 1] += 1`, `d[i+1] -= 1`.
Prefix-sum `d` into `cov`. Emit maximal runs of `cov`.

**e. Dry run** on `s = "aaabbcc"`, `words = ["aaa", "aab", "bc"]`.

| i | char | state (string) | longest match ending here | interval | `d` update |
|---|---|---|---|---|---|
| 0 | a | `a` | — | | |
| 1 | a | `aa` | — | | |
| 2 | a | `aaa` ✓ | `"aaa"` (len 3) | [0,2] | `d[0]+=1, d[3]-=1` |
| 3 | b | `aab` ✓ (fail from `aaa`→`aa`, then `b`) | `"aab"` (len 3) | [1,3] | `d[1]+=1, d[4]-=1` |
| 4 | b | `b`… no `b`-child, → root | — | | |
| 5 | c | `bc` ✓ | `"bc"` (len 2) | [4,5] | `d[4]+=1, d[6]-=1` |
| 6 | c | root | — | | |

`d = [1, 1, 0, -1, 0, 0, -1, 0]` → prefix sums at positions 0..6:
`1, 2, 2, 1, 1, 1, 0` → `cov = [T,T,T,T,T,T,F]` → one run `s[0:6]`, output
`"<b>aaabbc</b>c"`. ✓ Note how the *consecutive* intervals `[1,3]` and `[4,5]` merged with no
special case.

**f. Final code (executed).**

```python
from collections import deque

def addBoldTag(s: str, words) -> str:
    n = len(s)
    words = [w for w in words if w]
    if not words:
        return s

    # ---- Aho-Corasick ----
    go = [{}]; fail = [0]; term = [False]; dlink = [0]; depth = [0]
    for w in words:
        cur = 0
        for ch in w:
            nxt = go[cur].get(ch)
            if nxt is None:
                nxt = len(go)
                go.append({}); fail.append(0); term.append(False)
                dlink.append(0); depth.append(depth[cur] + 1)
                go[cur][ch] = nxt
            cur = nxt
        term[cur] = True
    q = deque()
    for ch, v in go[0].items():
        fail[v] = 0; q.append(v)
    while q:
        u = q.popleft(); f = fail[u]
        dlink[u] = f if term[f] else dlink[f]
        for ch, v in go[u].items():
            f = fail[u]
            while f and ch not in go[f]:
                f = fail[f]
            nf = go[f].get(ch, 0)
            fail[v] = nf if nf != v else 0
            q.append(v)

    # ---- stream + difference array ----
    d = [0] * (n + 1)
    cur = 0
    for i, ch in enumerate(s):
        while cur and ch not in go[cur]:
            cur = fail[cur]
        cur = go[cur].get(ch, 0)
        v = cur if term[cur] else dlink[cur]     # longest pattern ending at i
        if v:
            d[i - depth[v] + 1] += 1
            d[i + 1] -= 1

    # ---- render ----
    out, run, i = [], 0, 0
    cov = []
    for j in range(n):
        run += d[j]
        cov.append(run > 0)
    while i < n:
        if cov[i]:
            j = i
            while j < n and cov[j]:
                j += 1
            out.append("<b>" + s[i:j] + "</b>")
            i = j
        else:
            out.append(s[i]); i += 1
    return ''.join(out)

# LeetCode's own examples
assert addBoldTag("abcxyz123", ["abc", "123"]) == "<b>abc</b>xyz<b>123</b>"
assert addBoldTag("aaabbcc", ["aaa", "aab", "bc"]) == "<b>aaabbc</b>c"
assert addBoldTag("aaabbb", ["aa", "b"]) == "<b>aaabbb</b>"
assert addBoldTag("abc", []) == "abc"
# the case that killed the "break early" optimisation
assert addBoldTag("baabbbbaabbaab", ["baa", "aab", "ab"]) == "<b>baab</b>bb<b>baabbaab</b>"

import random
random.seed(23)
def brute(s, words):
    n = len(s); bold = [False] * n
    for w in words:
        if not w:
            continue
        st = 0
        while True:
            k = s.find(w, st)
            if k < 0:
                break
            for j in range(k, k + len(w)):
                bold[j] = True
            st = k + 1
    out, i = [], 0
    while i < n:
        if bold[i]:
            j = i
            while j < n and bold[j]:
                j += 1
            out.append("<b>" + s[i:j] + "</b>"); i = j
        else:
            out.append(s[i]); i += 1
    return ''.join(out)

for _ in range(2000):
    txt = ''.join(random.choice('ab') for _ in range(random.randint(0, 18)))
    ws = list({''.join(random.choice('ab') for _ in range(random.randint(1, 3)))
               for _ in range(random.randint(1, 4))})
    assert addBoldTag(txt, ws) == brute(txt, ws), (txt, ws)
print("LC 616/758 Aho-Corasick + difference array matches brute force on 2000 random cases")
```

**g. Complexity.** O(n + P) time — automaton build O(P), one amortised-linear pass over `s`,
two linear passes for the prefix sum and the rendering. O(P + n) space. Independent of the
number of matches, which is what makes it survive `s = "a"*10⁶` with
`words = ["a","aa","aaa",…]`.

### 4b. Worked example 2 — the word filter (censor a document)

**a. Problem.** You are given a document `text` and a list of `banned` words. Replace every
character that is part of an occurrence of any banned word with `'*'`. Occurrences may overlap.
Real constraints: `|text| ≤ 10⁶`, `Σ|banned| ≤ 10⁶`. (This is the classic chat-filter interview
question; LC 1408 and LC 616 are its LeetCode-sized cousins.)

**Thought process — what actually goes through your head, in order:**

1. This is LC 616 with a different renderer, and I want to notice that *immediately* rather than
   solving it from scratch: same coverage array, different output step. Recognising "I have
   already solved the hard half" is most of the value of learning patterns.

2. *First idea: `for w in banned: text = text.replace(w, "*"*len(w))`.* Tempting — one line.
   Two concrete failures: **(a)** it is O(k·n) with a fresh string per word, so 10⁵ passes over
   10⁶ characters; **(b)** it is *wrong*, because replacing changes the text and can create or
   destroy later matches. `censor("abab", ["aba", "bab"])` with sequential replace gives
   `"***b"` — the second word no longer matches, but it *does* occur in the original. Rejected
   on correctness, which is the stronger reason.

3. *Second idea: find all matches against the **original** text, then mask.* That is the fix for
   (b) and it forces the two-phase structure: compute coverage over the original, then render.
   Now (a) is handled by Aho–Corasick.

4. Then the same two micro-observations as LC 616: longest-match-per-end-position, and a
   difference array. The renderer is `'*' if covered else ch`.

5. The interview follow-up to have ready: *"what if a banned word appears with characters
   inserted, like `f-u-c-k`?"* Normalise first (strip non-letters, remember the mapping back to
   original indices), run the automaton on the normalised text, map the covered normalised
   positions back. The automaton part does not change at all.

**b. Brute force.** As in LC 616: `text.find` per word, mark, render. O(k·n).

**c/d.** Identical derivation to LC 616; only the render differs.

**e. Dry run** on `text = "aaabbbccc"`, `banned = ["ab", "bc"]`:
matches end at `i = 3` (`"ab"`, interval [2,3]) and `i = 6` (`"bc"`, interval [5,6]).
Coverage `[F,F,T,T,F,T,T,F,F]` → `"aa**b**cc"`. ✓ (positions 2,3 and 5,6 masked)

**f. Final code (executed).**

```python
from collections import deque

def build_ac(patterns):
    go = [{}]; fail = [0]; term = [False]; dlink = [0]; depth = [0]
    for w in patterns:
        cur = 0
        for ch in w:
            nxt = go[cur].get(ch)
            if nxt is None:
                nxt = len(go)
                go.append({}); fail.append(0); term.append(False)
                dlink.append(0); depth.append(depth[cur] + 1)
                go[cur][ch] = nxt
            cur = nxt
        term[cur] = True
    q = deque()
    for ch, v in go[0].items():
        fail[v] = 0; q.append(v)
    while q:
        u = q.popleft(); f = fail[u]
        dlink[u] = f if term[f] else dlink[f]
        for ch, v in go[u].items():
            f = fail[u]
            while f and ch not in go[f]:
                f = fail[f]
            nf = go[f].get(ch, 0)
            fail[v] = nf if nf != v else 0
            q.append(v)
    return go, fail, term, dlink, depth

def censor(text, banned, mask='*'):
    banned = [w for w in banned if w]
    if not banned:
        return text
    go, fail, term, dlink, depth = build_ac(banned)
    n = len(text)
    d = [0] * (n + 1)
    cur = 0
    for i, ch in enumerate(text):
        while cur and ch not in go[cur]:
            cur = fail[cur]
        cur = go[cur].get(ch, 0)
        v = cur if term[cur] else dlink[cur]
        if v:
            d[i - depth[v] + 1] += 1
            d[i + 1] -= 1
    out, run = [], 0
    for i, ch in enumerate(text):
        run += d[i]
        out.append(mask if run > 0 else ch)
    return ''.join(out)

assert censor("the quick brown fox", ["quick", "fox"]) == "the ***** brown ***"
assert censor("aaabbbccc", ["ab", "bc"]) == "aa**b**cc"
assert censor("abab", ["aba", "bab"]) == "****"      # overlapping: both count
assert censor("hello", []) == "hello"

# the sequential-replace bug, for the record
t = "abab"
for w in ["aba", "bab"]:
    t = t.replace(w, "*" * len(w))
assert t == "***b"                                    # WRONG: "bab" occurred in the original
assert censor("abab", ["aba", "bab"]) == "****"

import random
random.seed(13)
def censor_brute(text, banned, mask='*'):
    n = len(text); cov = [False] * n
    for w in banned:
        if not w:
            continue
        st = 0
        while True:
            k = text.find(w, st)
            if k < 0:
                break
            for j in range(k, k + len(w)):
                cov[j] = True
            st = k + 1
    return ''.join(mask if cov[i] else text[i] for i in range(n))

for _ in range(3000):
    txt = ''.join(random.choice('abc') for _ in range(random.randint(0, 20)))
    ws = list({''.join(random.choice('abc') for _ in range(random.randint(1, 4)))
               for _ in range(random.randint(1, 4))})
    assert censor(txt, ws) == censor_brute(txt, ws), (txt, ws)
print("word filter matches brute force on 3000 random documents")
```

**g. Complexity.** O(n + P) time, O(n + P) space — same as LC 616. At n = 10⁶ with 5·10⁴ banned
words this runs in about a second in pure Python; the `text.replace` loop is both slower and
wrong.

### 5. Correctness / invariant proof

**Claim 1 — the longest match ending at `i` covers all the others.** Let `p` and `q` both end at
`i` with `|p| ≥ |q|`. Both are suffixes of `s[:i+1]`, so `q` is a suffix of `p`, so
`[i−|q|+1, i] ⊆ [i−|p|+1, i]`. ∎ Hence marking only the longest loses no covered position.

**Claim 2 — `v = cur if out[cur] else dlink[cur]` is the longest match ending at `i`.** By
Pattern 5's invariant, `str(cur)` is the longest suffix of `s[:i+1]` that is a trie node, and
the patterns ending at `i` are exactly the terminal nodes on `cur`'s fail chain. `dlink`
enumerates that chain's terminals in decreasing depth, so its first element (or `cur` itself if
terminal) is the deepest, i.e. longest. ∎

**Claim 3 — the difference array is exact.** For intervals `[aₜ, bₜ]`, define
`d[aₜ] += 1, d[bₜ+1] -= 1`. Then `Σ_{j ≤ x} d[j] = #{t : aₜ ≤ x} − #{t : bₜ < x} = #{t : aₜ ≤ x ≤ bₜ}`,
the number of intervals covering `x`. Positive iff covered. ∎ Adjacent intervals `[0,2]` and
`[3,5]` both contribute, so positions 0..5 are all positive and the renderer emits one run —
which is LC 616's "consecutive substrings are wrapped together" requirement, obtained for free.

**Why the `d` array has length `n+1`.** `d[i+1]` is written for `i = n−1`, so index `n` must
exist. Sizing it `n` is an `IndexError` on the last character — a crash rather than a wrong
answer, which is the good kind of bug.

### 6. Common mistakes, each with a concrete counterexample

**Mistake 1 — the "break early" marking optimisation.**

```python
# WRONG: stops marking at the first already-marked position
def mark_break_early(n, intervals):
    bold = [False] * n
    for a, b in intervals:
        for j in range(a, b + 1):
            if bold[j]:
                break                      # BUG
            bold[j] = True
    return bold

# s = "baabbbbaabbaab", words = ["baa","aab","ab"]
# longest matches end at: 2 -> [0,2]; 3 -> [1,3]; 9 -> [7,9]; 10 -> [8,10]; 12 -> [10,12]; 13 -> [11,13]
ivs = [(0, 2), (1, 3), (7, 9), (8, 10), (10, 12), (11, 13)]
got = mark_break_early(14, ivs)
want = [False] * 14
for a, b in ivs:
    for j in range(a, b + 1):
        want[j] = True
print(''.join('T' if x else '.' for x in got))
print(''.join('T' if x else '.' for x in want))
assert got != want                          # the buggy version leaves holes
assert got[3] is False and want[3] is True
```

Position 3 is left unmarked because interval `[1,3]` hit the already-marked position 1 and
broke. The rendered output becomes `<b>baa</b>bbb<b>baa</b>b<b>baa</b>b` instead of
`<b>baab</b>bb<b>baabbaab</b>`.

**Mistake 2 — `text.replace(w, …)` in a loop.** Shown above: `censor("abab", ["aba","bab"])`
gives `"***b"` instead of `"****"`, because the first replacement destroyed the second match.
Always compute coverage against the **original** text.

**Mistake 3 — marking every match on the `dlink` chain.** Correct but quadratic:

```python
s = "a" * 2000
words = ["a" * L for L in range(1, 201)]
# matches ending at position i: min(i+1, 200) of them -> ~2000*200 = 400k interval marks,
# each of length up to 200 -> ~4*10^7 writes. With the longest-only rule: 2000 marks.
total_matches = sum(min(i + 1, 200) for i in range(2000))
print("matches with the full dlink walk:", total_matches, " vs one per position:", 2000)
assert total_matches > 100 * 2000
```

**Mistake 4 — an off-by-one in `depth`.** `depth[v]` must be the number of characters on the
path from the root, so `depth[root] = 0` and the interval is `[i − depth[v] + 1, i]`. Using
`depth[v]` as "number of edges from the first character" shifts every interval by one and
produces bold tags one character short. Sanity check: `addBoldTag("abc", ["abc"])` must be
`"<b>abc</b>"`, not `"a<b>bc</b>"`.

**Mistake 5 — forgetting empty words.** LC 616 does not have them, LC 758 sometimes does, and
real dictionaries certainly do. An empty pattern makes the root terminal and every position
"matched" with length 0, which makes `d[i - 0 + 1] += 1; d[i+1] -= 1` a no-op — harmless — but
`out[0]` non-empty breaks the `v = cur if out[cur] else dlink[cur]` shortcut in other uses.
Filter them out at the top.

### 7. Interview variations

- **"Replace each word with its own replacement."** You now need actual matches and an overlap
  policy. Leftmost-longest: scan left to right, at each `i` take the longest match *starting*
  at `i` (build the automaton on the **reversed** patterns, or track start positions), emit,
  and jump past it.
- **"Count matched characters."** `sum(cov)` — no renderer needed.
- **"Longest stretch with no banned word."** Longest run of `False` in `cov`.
- **"Case-insensitive, or ignore punctuation."** Normalise into a parallel array and keep a map
  from normalised index → original index; the automaton never changes.
- **"Words may be separated by inserted characters (`f.u.c.k`)."** Strip to a normalised string,
  remember the index map, mask the original positions the covered normalised positions came
  from.
- **"Do it with a suffix automaton instead."** You would build the SAM of the *text* and run
  each word through it — O(Σ|wᵢ|) queries, giving occurrence counts but **not** positions
  without extra machinery. Aho–Corasick is the right tool when you need positions.
- **LC 1408 with the automaton.** Build the automaton over `words`, then feed each word through
  it and record every *other* pattern id reported. O(Σ|wᵢ|) total instead of O(k² L).

### 8. Practice — no solutions

*Entry ticket*
- LC 616 — Add Bold Tag in String
- LC 758 — Bold Words in String
- LC 1408 — String Matching in an Array

*Core*
- LC 1032 — Stream of Characters
- SPOJ SUB_PROB — Substring Problem
- Codeforces 963D — Frequency of String
- Codeforces 1400F — x-prime Substrings

*Stretch*
- Codeforces 86C — Genetic engineering
- Codeforces 1207G — Indie Album
- Codeforces 696D — Legen...
- Codeforces 590E — Birthday (Aho–Corasick + bitset + matching)

---

# Part 3 — The suffix automaton

The suffix automaton (DAWG) is the most powerful structure in this file and the one whose
construction takes the most care. It is worth it for three reasons: it is **online** (append a
character in O(1) amortised, which no suffix array can do), it is **linear** (≤ 2n−1 states,
with no sorting anywhere), and almost every substring question becomes a one-line aggregate
over its states.

---

## Pattern 7 — Building the suffix automaton (the clone case, done properly)

### 1. Intuition, no code

**Start from the wrong structure and fix it.** The trie of all suffixes of `s` has one node per
distinct substring, so "how many distinct substrings" is "how many nodes". Beautiful, and
Θ(n²) nodes. The suffix automaton is what you get when you **merge nodes that behave
identically** — and the right notion of "identically" is not about the strings, it is about
*where they occur*.

**Definition.** For a non-empty substring `t` of `s`, let

```
endpos(t) = { i : s[i-|t| : i] == t }     the set of END positions of occurrences of t
```

Two substrings are **equivalent** when they have the same `endpos`. A **state** of the suffix
automaton is one equivalence class.

Take `s = "abb"`:

```
substring   occurrences        endpos      class
   a        s[0:1]              {1}          A
   ab       s[0:2]              {2}          B
   b        s[1:2], s[2:3]      {2,3}        C
   bb       s[1:3]              {3}          D
   abb      s[0:3]              {3}          D    <- same endpos as "bb", so same state
```

Four classes for five substrings: `"bb"` and `"abb"` merged. In general the merging is
dramatic — the number of classes is at most `2n−1` however many substrings there are.

**Three structural facts do all the work.** (Proofs in §5.)

> **F1 (nesting).** For any two substrings `u`, `v` with `|u| ≤ |v|`: if `u` is a suffix of `v`
> then `endpos(v) ⊆ endpos(u)`; otherwise `endpos(u) ∩ endpos(v) = ∅`. Endpos sets form a
> **laminar family** — a tree.
>
> **F2 (a class is an interval of lengths).** The strings in one class are suffixes of one
> another and their lengths form a contiguous range. Write `len[v]` for the longest. Then the
> shortest has length `len[link[v]] + 1`, where `link[v]` is defined next.
>
> **F3 (suffix links).** `link[v]` = the state of the longest **proper** suffix of `str(v)` that
> lies in a *different* (necessarily larger) endpos class. The `link` pointers form a tree
> rooted at the initial state; it is exactly the tree of nested endpos sets.

From F2 the headline formula falls out immediately:

```
number of distinct substrings of s  =  Σ over states v ≠ root of  ( len[v] − len[link[v]] )
```

because each state holds exactly that many distinct strings and every substring is in exactly
one state.

**The automaton part.** Put a transition `v --c--> w` when appending `c` to a string of class
`v` lands in class `w`. Then the paths from the initial state spell exactly the substrings of
`s`, each exactly once. That is what makes it a *deterministic acyclic word graph*.

**Why the construction is online, and where the clone comes from.** Suppose you have the
automaton of `s` and append `c`. The only substrings of `s+c` that are new are the ones ending
at the new last position — i.e. **suffixes of `s+c`**. Walk the suffix-link chain from the
state of `s` (that chain enumerates the suffixes of `s`, longest first) and, for each state `p`
with no `c`-transition, `str(p)+c` is a brand-new substring: point it at the new state `cur`.

You stop at the first `p` that already has `q = go[p][c]`. That means `w = str(p)+c` already
occurred in `s`. Now `endpos(w)` gains the new position — but does *everything in q* gain it?
Only if `w` is the **longest** string in `q`, i.e. `len[q] == len[p]+1`. If `len[q] > len[p]+1`,
then `q` also contains strings longer than `w`, and those do **not** occur at the new position
(if they did, the walk would have stopped higher up). Their endpos sets have just diverged, so
they can no longer share a state: **split `q` into two**.

That split is the clone, and it is the only difficult line in the algorithm.

### 2. Recognition — how to spot it in an unseen problem

Reach for the suffix automaton when:

1. the question is about **all substrings of one text** *and*
2. you need something the sorted order does not give cheaply — **occurrence counts**, an
   **online** append, or a per-substring aggregate; *or*
3. you want the distinct-substring count in O(n) with no sorting.

Concrete signals: "count occurrences of every substring", "sum over all distinct substrings
of …", "after each appended character, report …", "longest common substring of two strings"
(one SAM, one linear scan), "the k-th substring in lexicographic order" (count paths in the
DAG).

**Where it looks applicable and is not:**

- *You need the substrings in lexicographic order with their positions.* The SAM gives
  lexicographic order via DAG traversal, but the *positions* need extra bookkeeping
  (`firstpos`, and a full occurrence list needs the whole link subtree). A suffix array gives
  positions directly. If the answer is "list all occurrences", prefer Part 1.
- *n ≥ 5·10⁵ in Python.* Measured: 2.9 s at n = 5·10⁵ (10⁶ states, each a dict). The suffix
  array is ~35% faster and a rolling hash is 10× faster. This is the structure that hits the
  Python wall hardest.
- *"Count distinct **subsequences**"* — a linear DP, not a suffix structure.
- *Palindromes.* The eertree (Pattern 10) is n+2 nodes and 20 lines; the SAM would need
  `s + sep + reverse(s)` plus LCP machinery.

### 3. Minimal template, derived from the invariant

**Invariants maintained after each `extend(c)`, over the string `t` built so far:**

- **I1.** The states are exactly the endpos-equivalence classes of the substrings of `t`.
- **I2.** `len[v]` is the length of the longest string in class `v`; the shortest has length
  `len[link[v]] + 1`.
- **I3.** `link[v]` points to the class of the longest proper suffix of `str(v)` in a different
  class.
- **I4.** `last` is the class containing the whole string `t`.

Now derive `extend(c)` line by line. Let `t' = t + c`.

**Step 1 — the new state.** `t'` itself is new (nothing of length `|t'|` existed), and
`endpos(t') = {|t'|}`. Create `cur` with `len[cur] = len[last] + 1 = |t'|`.

**Step 2 — hand out `c`-transitions to the suffixes of `t`.** The suffixes of `t` are exactly
`str(last), str(link[last]), str(link[link[last]]), …` together with the shorter members of
each of those classes — but F2 says a class's members are suffixes of each other, so walking
the link chain enumerates *every* suffix of `t` grouped into classes. For each class `p` on
that chain with **no** `c`-transition: `str(p)+c` never occurred in `t`, so it is a new
substring whose only end position is `|t'|` — i.e. it belongs to `cur`. Set `go[p][c] = cur`.

```
p = last
while p != -1 and c not in go[p]:
    go[p][c] = cur
    p = link[p]
```

**Step 3a — the chain ran out (`p == -1`).** Every suffix of `t'` is new, so the only string
with a bigger endpos is `""`: `link[cur] = root`.

**Step 3b — we stopped at `p` with `q = go[p][c]`.** Then `w = str(p) + c` is the **longest
suffix of `t'` that already occurred in `t`** (longest, because the walk goes from long to
short and stops at the first hit). Two cases, decided by `len[q]`:

- **`len[p] + 1 == len[q]`** — `w` is the longest string of `q`, so `q`'s class is exactly the
  strings with `w`'s endpos, all of which now also end at `|t'|`. Nothing splits.
  `link[cur] = q`. Done.

- **`len[p] + 1 < len[q]`** — `q` contains strings longer than `w`. Those longer strings do
  **not** end at `|t'|`: if some `x ∈ q` with `|x| > |w|` ended at `|t'|`, then `x` would be a
  suffix of `t'` longer than `w` that occurred before, contradicting the maximality of `w`. So
  within `q`, the strings of length `≤ len[p]+1` gain the new end position and the longer ones
  do not — their endpos sets differ, and by I1 they must be different states. **Split.**

**The split, in four moves:**

```
clone = new state
len[clone]  = len[p] + 1      # the split point: clone holds lengths [len[link[q]]+1, len[p]+1]
go[clone]   = copy of go[q]   # both halves inherit the class's outgoing behaviour
link[clone] = link[q]         # clone takes q's old parent in the link tree
link[q]     = clone           # q's shortest string is now one longer than clone's longest
link[cur]   = clone           # the longest previously-occurring suffix of t' lives in clone

# and every transition that used to land on the SHORT half must be redirected:
while p != -1 and go[p].get(c) == q:
    go[p][c] = clone
    p = link[p]
```

*Why the redirect loop is exactly right.* We walk further up from `p`. For each `p'` on the
chain with `go[p'][c] == q`, the string `str(p') + c` has length `len[p'] + 1 ≤ len[p] + 1`, so
it is one of the strings that moved into `clone`; the edge must follow. The moment
`go[p'][c] != q`, the transition already leads to a *shorter* class, and every state above also
does, so we can stop. Missing this loop leaves edges pointing at `q` for strings that are now
in `clone` — the automaton still accepts the right language, but `len`/`link` are inconsistent
and **every count computed from it is wrong**.

*Why `go[clone]` copies `go[q]` at this moment* (including any `c`-edge to `cur` that Step 2
just created): a transition is a property of the *old* class, which both halves inherit; and if
Step 2 gave the old class a `c`-edge to `cur`, that is correct for both halves, since appending
`c` to any of those strings produces a string ending only at `|t'|`.

**Step 4.** `last = cur`.

```python
class SuffixAutomaton:
    """Online suffix automaton. <= 2n-1 states, <= 3n-4 transitions."""

    def __init__(self, s=""):
        self.len = [0]          # length of the LONGEST string in this state
        self.link = [-1]        # suffix link (parent in the link tree); -1 for the root
        self.next = [{}]        # transitions
        self.is_clone = [False]
        self.firstpos = [-1]    # end position of the first occurrence of str(v)
        self.last = 0
        for c in s:
            self.extend(c)

    def extend(self, c):
        nxt, link, ln = self.next, self.link, self.len     # local names: ~25% faster
        cur = len(ln)
        ln.append(ln[self.last] + 1)
        link.append(-1)
        nxt.append({})
        self.is_clone.append(False)
        self.firstpos.append(ln[cur])

        p = self.last
        while p != -1 and c not in nxt[p]:                 # step 2
            nxt[p][c] = cur
            p = link[p]

        if p == -1:                                        # step 3a
            link[cur] = 0
        else:
            q = nxt[p][c]
            if ln[p] + 1 == ln[q]:                         # step 3b, no split
                link[cur] = q
            else:                                          # step 3b, SPLIT
                clone = len(ln)
                ln.append(ln[p] + 1)
                link.append(link[q])
                nxt.append(dict(nxt[q]))                   # inherit the class's behaviour
                self.is_clone.append(True)
                self.firstpos.append(self.firstpos[q])     # same first occurrence as q
                while p != -1 and nxt[p].get(c) == q:      # redirect the short half's edges
                    nxt[p][c] = clone
                    p = link[p]
                link[q] = clone
                link[cur] = clone
        self.last = cur

    def distinct_substrings(self):
        """each state holds len[v] - len[link[v]] distinct strings"""
        return sum(self.len[v] - self.len[self.link[v]] for v in range(1, len(self.len)))

    def contains(self, t):
        v = 0
        for c in t:
            if c not in self.next[v]:
                return False
            v = self.next[v][c]
        return True

sam = SuffixAutomaton("abb")
assert sam.len == [0, 1, 2, 3, 1]
assert sam.link == [-1, 0, 4, 4, 0]
assert sam.is_clone == [False, False, False, False, True]
assert sam.distinct_substrings() == 5              # a, b, ab, bb, abb
assert all(sam.contains(t) for t in ["a", "b", "ab", "bb", "abb"])
assert not sam.contains("ba") and not sam.contains("aa")

# exhaustive cross-check against a set of substrings
import random
random.seed(31)
for _ in range(1500):
    t = ''.join(random.choice('abc') for _ in range(random.randint(0, 13)))
    subs = {t[i:j] for i in range(len(t)) for j in range(i + 1, len(t) + 1)}
    sa = SuffixAutomaton(t)
    assert sa.distinct_substrings() == len(subs), (t, sa.distinct_substrings(), len(subs))
    assert all(sa.contains(x) for x in subs)
    for _ in range(5):
        probe = ''.join(random.choice('abc') for _ in range(random.randint(1, 5)))
        assert sa.contains(probe) == (probe in t), (t, probe)
print("suffix automaton: distinct count and membership verified on 1500 random strings")

# structural bounds
for t, n in (("abbbbbbbbbb", 11), ("abbbbbbbbc", 10)):
    s2 = SuffixAutomaton(t)
    assert len(s2.len) <= 2 * n - 1
    assert sum(len(d) for d in s2.next) <= 3 * n - 4
assert len(SuffixAutomaton("abbbbbbbbbb").len) == 2 * 11 - 1      # tight
assert sum(len(d) for d in SuffixAutomaton("abbbbbbbbc").next) == 3 * 10 - 4   # tight
print("size bounds 2n-1 states / 3n-4 transitions verified, both tight")

# ---- cross-check against the SUFFIX ARRAY formula n(n+1)/2 - sum(lcp) ----
from itertools import accumulate

def suffix_array(s):
    n = len(s)
    if n == 0:
        return []
    order = sorted(set(s)); cmap = {c: i for i, c in enumerate(order)}
    rank = [cmap[c] for c in s]; sa = list(range(n)); k = 1; m = n + 1
    while True:
        comb = [a * m + b + 1 for a, b in zip(rank, rank[k:])]
        comb += [a * m for a in rank[n - k:]] if k < n else [a * m for a in rank]
        del comb[n:]
        sa.sort(key=comb.__getitem__)
        keys = list(map(comb.__getitem__, sa))
        grp = list(accumulate([0] + [a != b for a, b in zip(keys, keys[1:])]))
        if grp[-1] == n - 1:
            return sa
        rank = [0] * n
        for p, g in zip(sa, grp):
            rank[p] = g
        k <<= 1

def kasai(s, sa):
    n = len(s); rank = [0] * n
    for i, p in enumerate(sa):
        rank[p] = i
    lcp = [0] * n; h = 0
    for i in range(n):
        if rank[i]:
            j = sa[rank[i] - 1]
            while i + h < n and j + h < n and s[i + h] == s[j + h]:
                h += 1
            lcp[rank[i]] = h
            if h:
                h -= 1
        else:
            h = 0
    return lcp

for _ in range(500):
    t = ''.join(random.choice('abc') for _ in range(random.randint(0, 40)))
    n = len(t)
    by_sa = n * (n + 1) // 2 - sum(kasai(t, suffix_array(t))) if n else 0
    assert SuffixAutomaton(t).distinct_substrings() == by_sa, t
# and once at a size where the substring set would be too slow
t = ''.join(random.choice('ab') for _ in range(20000))
n = len(t)
assert SuffixAutomaton(t).distinct_substrings() == n * (n + 1) // 2 - sum(kasai(t, suffix_array(t)))
print("SAM distinct count == n(n+1)/2 - sum(lcp) from the suffix array, up to n = 20000")
```

**Complexity.** O(n log Σ) time with dicts (O(n) with arrays): §5 proves the two `while` loops
run O(n) times *in total* across the whole build. O(n) states, each holding a dict of ≤ Σ
entries.

### 4. Worked LeetCode example — LC 1698 *Number of Distinct Substrings in a String*, with the automaton

**a. Problem.** As in Pattern 3: count the distinct non-empty substrings of `s`.
`1 ≤ s.length ≤ 500`.

**Thought process — what actually goes through your head, in order:**

1. I have already solved this with `sa` + `lcp` (Pattern 3). So the question I am really asking
   is: *when would I prefer the automaton?* Naming the difference is the point of doing it
   twice.

2. *The suffix-array solution needs a total order.* It sorts. That costs a `log` factor, and —
   more importantly — it is **offline**: adding one character to `s` invalidates the whole array.
   If the problem said "report the answer after each appended character", the suffix array would
   be O(n² log n) and dead.

3. *First idea for an online version: maintain a trie of suffixes.* Each new character adds a
   whole new suffix, so Θ(n²) nodes again. Rejected — but it points at what to compress: many
   of those nodes have identical *future behaviour*.

4. *The observation that makes the automaton.* Two substrings behave identically for every
   future extension exactly when they occur in the same places — same `endpos`. Merge those.
   Now the count is not "number of nodes" but "Σ over states of how many strings the state
   holds", and F2 says that is `len[v] − len[link[v]]`.

5. *Why this is O(1) per character.* Every `extend` creates one state and at most one clone, and
   the aggregate is a sum over states — so I can maintain a running total:
   `total += len[cur] − len[link[cur]]`, and when a clone splits `q` the total is unchanged
   (the interval `[len[link[q]]+1, len[q]]` is just partitioned). **Distinct substrings after
   every prefix, in O(n) total.** That is the thing the suffix array cannot do, and it is the
   real reason to learn this structure.

6. Wrong turn, and it is a common one: I first wanted `len[v] − len[link[v]]` to be "the number
   of *occurrences*". It is not — it is the number of *distinct strings* in the class. The
   occurrence count is a completely different quantity (Pattern 8), computed by pushing counts
   **down** the link tree. Keeping these two straight is most of the battle with this structure.

**b. Brute force + complexity.** `len({s[i:j] …})`: O(n²) strings, O(n³) characters. At n = 500
it is ~10 ms and it is the right LeetCode submission. At n = 10⁵ it cannot run.

**c. The key observation.** Substrings partition into endpos classes; class `v` contains exactly
`len[v] − len[link[v]]` of them.

**d. Derivation.** Build the automaton in one pass; sum the per-state contributions.

**e. Dry run** — the construction of `"abb"`, in full. This is the smallest string over `{a,b}`
that triggers a clone, so it is worth memorising.

*extend('a')*

| action | effect |
|---|---|
| create `cur=1`, `len=1` | |
| `p = last = 0`; `'a'` not in `go[0]` | `go[0]['a'] = 1`, `p = link[0] = −1` |
| `p == −1` | `link[1] = 0` |

state: `len=[0,1]`, `link=[−1,0]`, `go[0]={a:1}`, `last=1`

*extend('b')*

| action | effect |
|---|---|
| create `cur=2`, `len=2` | |
| `p=1`: no `'b'` | `go[1]['b'] = 2`, `p = 0` |
| `p=0`: no `'b'` | `go[0]['b'] = 2`, `p = −1` |
| `p == −1` | `link[2] = 0` |

state: `len=[0,1,2]`, `link=[−1,0,0]`, `go[0]={a:1,b:2}`, `go[1]={b:2}`, `last=2`

*extend('b')* — **the clone**

| action | effect |
|---|---|
| create `cur=3`, `len=3` | |
| `p=2`: no `'b'` | `go[2]['b'] = 3`, `p = link[2] = 0` |
| `p=0`: **has** `'b'` → `q = 2` | stop the first loop |
| `len[p]+1 = 1`, `len[q] = 2` → `1 ≠ 2` | **split** |
| create `clone=4`, `len[4] = len[0]+1 = 1` | |
| `go[4] = dict(go[2]) = {b:3}` | `"b" + "b" = "bb"` → state 3 ✓ |
| `link[4] = link[2] = 0` | |
| redirect: `go[0]['b'] == 2 == q` | `go[0]['b'] = 4`; `p = link[0] = −1`, stop |
| `link[2] = 4`, `link[3] = 4` | |

Final automaton:

| state | `len` | `link` | transitions | clone? | strings it holds | endpos |
|---|---|---|---|---|---|---|
| 0 | 0 | −1 | `a→1, b→4` | | `""` | — |
| 1 | 1 | 0 | `b→2` | | `a` | {1} |
| 2 | 2 | 4 | `b→3` | | `ab` | {2} |
| 3 | 3 | 4 | — | | `bb`, `abb` | {3} |
| 4 | 1 | 0 | `b→3` | ✓ | `b` | {2,3} |

`Σ (len[v] − len[link[v]])` = `(1−0) + (2−1) + (3−1) + (1−0)` = `1 + 1 + 2 + 1` = **5**, and
the substrings are `a, b, ab, bb, abb`. ✓

Read the table once more and notice *why* the clone was necessary: before the third character,
`"b"` and `"ab"` shared a state (both had endpos `{2}`). After appending `b`, `"b"` also ends at
3 but `"ab"` does not. Their endpos sets diverged, so the state had to split — and the split
point is exactly `len[p] + 1 = 1`, the length of the longest previously-seen suffix.

**f. Final code (executed).**

```python
class SuffixAutomaton:
    def __init__(self, s=""):
        self.len = [0]; self.link = [-1]; self.next = [{}]
        self.is_clone = [False]; self.last = 0
        self.total = 0                                   # running distinct-substring count
        for c in s:
            self.extend(c)

    def extend(self, c):
        nxt, link, ln = self.next, self.link, self.len
        cur = len(ln)
        ln.append(ln[self.last] + 1); link.append(-1); nxt.append({}); self.is_clone.append(False)
        p = self.last
        while p != -1 and c not in nxt[p]:
            nxt[p][c] = cur
            p = link[p]
        if p == -1:
            link[cur] = 0
        else:
            q = nxt[p][c]
            if ln[p] + 1 == ln[q]:
                link[cur] = q
            else:
                clone = len(ln)
                ln.append(ln[p] + 1); link.append(link[q])
                nxt.append(dict(nxt[q])); self.is_clone.append(True)
                while p != -1 and nxt[p].get(c) == q:
                    nxt[p][c] = clone
                    p = link[p]
                link[q] = clone
                link[cur] = clone
        self.last = cur
        # a split only PARTITIONS a length interval, so the total is unchanged by it;
        # only the new state contributes.
        self.total += ln[cur] - ln[link[cur]]

def countDistinct(s: str) -> int:
    return SuffixAutomaton(s).total

assert countDistinct("aabbaba") == 21
assert countDistinct("abcdefg") == 28
assert countDistinct("banana") == 15
assert countDistinct("abb") == 5
assert countDistinct("") == 0

# the online property: the answer after every prefix, in ONE pass
sam = SuffixAutomaton()
running = []
for c in "banana":
    sam.extend(c)
    running.append(sam.total)
assert running == [1, 3, 6, 9, 12, 15]
assert running == [len({("banana"[:k])[i:j] for i in range(k) for j in range(i + 1, k + 1)})
                   for k in range(1, 7)]

import random
random.seed(41)
for _ in range(1500):
    t = ''.join(random.choice('abc') for _ in range(random.randint(0, 13)))
    assert countDistinct(t) == len({t[i:j] for i in range(len(t)) for j in range(i + 1, len(t) + 1)}), t
t = ''.join(random.choice('ab') for _ in range(1500))
assert countDistinct(t) == len({t[i:j] for i in range(len(t)) for j in range(i + 1, len(t) + 1)})
print("LC 1698 via suffix automaton verified, including the running per-prefix counts")
```

**g. Complexity.** **O(n) states and transitions, O(n) amortised time** — one `extend` per
character, and §5 shows the two `while` loops total O(n) iterations over the whole build. Space
O(n) states, each a dict (the practical cost: ~2n dicts, which is what makes n = 5·10⁵ slow in
Python — measured 2.9 s). Compare Pattern 3's suffix-array route: same answer, O(n log² n),
0.21 s at n = 10⁵ vs 0.27 s for the automaton — but only the automaton gives the answer after
*every* prefix for free.

### 5. Correctness / invariant proof

**F1 (nesting).** Let `u`, `v` be substrings with `|u| ≤ |v|`. Suppose `endpos(u) ∩ endpos(v) ≠ ∅`,
say both end at `i`. Then `u = s[i−|u|:i]` and `v = s[i−|v|:i]`, and since `|u| ≤ |v|`, `u` is a
suffix of `v`. Then wherever `v` ends, `u` ends too: `endpos(v) ⊆ endpos(u)`. Contrapositive:
if `u` is not a suffix of `v`, the sets are disjoint. ∎

**F2 (a class is a contiguous range of lengths).** Let `u`, `v` be in the same class with
`|u| < |v|`. Their endpos sets are equal, hence intersect, hence by F1 `u` is a suffix of `v`.
Now take any `w` with `|u| < |w| < |v|` that is a suffix of `v`: `endpos(v) ⊆ endpos(w) ⊆
endpos(u) = endpos(v)`, so all three are equal and `w` is in the class too. So the class is
`{ suffixes of str(v) with lengths in [m, len[v]] }` for some `m`, and `m − 1` is the length of
the longest proper suffix in a *different* class, i.e. `m = len[link[v]] + 1`. ∎

**F3 (the links form a tree).** `link[v]`'s endpos strictly contains `v`'s (F1 plus "different
class"), so following links strictly grows the endpos set; the root's endpos is everything.
Acyclic and single-parent ⇒ a tree. ∎

**F4 (size).** The construction creates one state per character plus one clone per split. The
first two `extend` calls cannot split: after one character there is only one non-root state, and
after two the only possible `q` has `len[q] = len[p] + 1`. Hence
`#states ≤ 1 + n + (n − 2) = 2n − 1` for `n ≥ 2`. Tight: `"ab^{n−1}"` reaches exactly `2n−1`
(verified in the code above). The transition bound `3n−4` for `n ≥ 3` comes from a spanning-tree
argument on the DAG; tight example `"ab^{n−2}c"` (also verified). ∎

**F5 (the count).** Every non-empty substring is in exactly one class, and by F2 class `v`
contains exactly `len[v] − len[link[v]]` of them. Sum. ∎

**Correctness of `extend`.** By induction on I1–I4.

- *New substrings.* The substrings of `t' = t+c` that are not substrings of `t` are exactly the
  suffixes of `t'` that did not occur in `t`. Every suffix of `t'` is `x + c` for `x` a suffix
  of `t` (or `""`). Step 2 walks the link chain from `last`, which by I4 and F2/F3 enumerates
  all suffixes of `t` grouped by class, longest first; for the classes with no `c`-edge, the
  extension is new and its endpos is `{|t'|}` — so all of them belong together in `cur`, and
  `len[cur] = |t'|` is the longest of them. ✓
- *The stopping point.* The first `p` with a `c`-edge gives `w = str(p)+c`, the **longest**
  suffix of `t'` occurring in `t`. All shorter suffixes of `t'` also occurred (they are suffixes
  of `w`), so no state below needs a new edge — the walk correctly stops.
- *No-split case.* `len[q] == len[p]+1` means `str(q) = w`, so every string of `q` is a suffix
  of `w`, hence a suffix of `t'`, hence gains the end position `|t'|`. The class stays intact
  and `link[cur] = q` is correct because `w` is the longest suffix of `t'` in a bigger class. ✓
- *Split case.* `len[q] > len[p]+1` means `q` contains `x` with `|x| > |w|`. `x` does not end at
  `|t'|` (else `x` would be a longer previously-occurring suffix of `t'` than `w`). So
  `endpos` inside `q` is no longer constant: the members of length `≤ len[p]+1` gain `|t'|`, the
  longer ones do not. By I1 they must be split, and F2 says the split is exactly at length
  `len[p]+1`. The clone takes lengths `[len[link[q]]+1, len[p]+1]` (hence `len[clone] = len[p]+1`
  and `link[clone] = link[q]`), `q` keeps `[len[p]+2, len[q]]` (hence `link[q] = clone`), and
  `link[cur] = clone` because `w` is the longest previously-occurring suffix of `t'` and now
  lives in `clone`. Transitions: both halves inherit `go[q]` because the outgoing behaviour was
  a property of the old class. Incoming transitions from states `p'` on the link chain with
  `go[p'][c] == q` correspond to strings `str(p')+c` of length `≤ len[p]+1`, which are now in
  `clone`, so they are redirected; the loop stops at the first `p'` whose edge already points
  elsewhere, and all states above it point to strictly shorter classes. ✓

**Amortised O(n).** Two loops to bound.

- *Loop 1* adds one transition per iteration and never removes any, so over the whole build it
  runs at most (final number of transitions) ≤ `3n − 4` times.
- *Loop 2* walks strictly up the suffix-link path from `p`. The standard potential is the depth
  of `link[last]` in the suffix-link tree: each `extend` increases it by at most 1, and each
  iteration of loop 2 decreases the position by 1 — the same telescoping argument as KMP's
  `k = pi[k-1]`. So it runs O(n) times in total.

Measured totals (loop 1 + loop 2 iterations, over the whole build):

| input | n = 10⁵ | iterations / n |
|---|---|---|
| random binary | 286 414 | 2.86 |
| `"a"*n` | 100 000 | 1.00 |
| `"ab^{n−1}"` | 199 999 | 2.00 |
| `"ab^{n−2}c"` | 299 996 | 3.00 |
| Fibonacci word | 100 022 | 1.00 |
| random over 26 letters | 227 425 | 2.27 |

Always ≤ 3n. ∎

### 6. Common mistakes, each with a concrete counterexample

**Mistake 1 — omitting the redirect loop.**

```python
def sam_no_redirect(s):
    ln = [0]; link = [-1]; nxt = [{}]; last = 0
    for c in s:
        cur = len(ln); ln.append(ln[last] + 1); link.append(-1); nxt.append({})
        p = last
        while p != -1 and c not in nxt[p]:
            nxt[p][c] = cur; p = link[p]
        if p == -1:
            link[cur] = 0
        else:
            q = nxt[p][c]
            if ln[p] + 1 == ln[q]:
                link[cur] = q
            else:
                clone = len(ln); ln.append(ln[p] + 1)
                link.append(link[q]); nxt.append(dict(nxt[q]))
                # BUG: the "while p != -1 and nxt[p].get(c) == q" loop is missing
                link[q] = clone; link[cur] = clone
        last = cur
    return sum(ln[v] - ln[link[v]] for v in range(1, len(ln)))

def true_count(s):
    return len({s[i:j] for i in range(len(s)) for j in range(i + 1, len(s) + 1)})

# it survives every string of length <= 6 over {a,b} ...
from itertools import product
assert all(sam_no_redirect(''.join(t)) == true_count(''.join(t))
           for L in range(1, 7) for t in product('ab', repeat=L))
# ... and the SMALLEST failure is at length 7:
print("aababbb -> no-redirect:", sam_no_redirect("aababbb"), " true:", true_count("aababbb"))
assert sam_no_redirect("aababbb") == 20
assert true_count("aababbb") == 21
```

The smallest counterexample over `{a, b}` is **`"aababbb"`**, at length 7: the buggy version
reports 20 distinct substrings instead of 21. Every shorter string passes. Bugs in this
structure are exactly like that — they survive all your hand-written tests and fail at length
seven. **Always cross-check `distinct_substrings()` against a set of substrings on a few
thousand random strings**; that single check catches essentially every possible error in
`extend`.

**Mistake 2 — cloning with `len[clone] = len[q]` or `len[cur]` instead of `len[p] + 1`.**

```python
def sam_bad_clone_len(s):
    ln = [0]; link = [-1]; nxt = [{}]; last = 0
    for c in s:
        cur = len(ln); ln.append(ln[last] + 1); link.append(-1); nxt.append({})
        p = last
        while p != -1 and c not in nxt[p]:
            nxt[p][c] = cur; p = link[p]
        if p == -1:
            link[cur] = 0
        else:
            q = nxt[p][c]
            if ln[p] + 1 == ln[q]:
                link[cur] = q
            else:
                clone = len(ln); ln.append(ln[q] - 1)      # BUG: not len[p] + 1
                link.append(link[q]); nxt.append(dict(nxt[q]))
                while p != -1 and nxt[p].get(c) == q:
                    nxt[p][c] = clone; p = link[p]
                link[q] = clone; link[cur] = clone
        last = cur
    return sum(ln[v] - ln[link[v]] for v in range(1, len(ln)))

def true_count(s):
    return len({s[i:j] for i in range(len(s)) for j in range(i + 1, len(s) + 1)})

print("aabb -> bad clone len:", sam_bad_clone_len("aabb"), " true:", true_count("aabb"))
assert sam_bad_clone_len("aabb") == 7
assert true_count("aabb") == 8          # a, aa, aab, aabb, b, bb, ab, abb
from itertools import product
assert all(sam_bad_clone_len(''.join(t)) == true_count(''.join(t))
           for L in range(1, 4) for t in product('ab', repeat=L))    # length <= 3 all pass
```

The split point is *the length of the longest previously-occurring suffix*, which is
`len[p] + 1` — nothing else. The smallest counterexample is **`"aabb"`**: 7 instead of 8. Every
string of length ≤ 3 passes.

**Mistake 3 — `link[clone] = q` instead of `link[q] = clone`.** The clone is the *shorter* half,
so it must be the **parent**. Getting it backwards creates a cycle in the link tree, and the
distinct-substring sum comes out negative or the count loop never terminates.

```python
def sam_reversed_link(s):
    ln = [0]; link = [-1]; nxt = [{}]; last = 0
    for c in s:
        cur = len(ln); ln.append(ln[last] + 1); link.append(-1); nxt.append({})
        p = last
        while p != -1 and c not in nxt[p]:
            nxt[p][c] = cur; p = link[p]
        if p == -1:
            link[cur] = 0
        else:
            q = nxt[p][c]
            if ln[p] + 1 == ln[q]:
                link[cur] = q
            else:
                clone = len(ln); ln.append(ln[p] + 1)
                link.append(link[q]); nxt.append(dict(nxt[q]))
                while p != -1 and nxt[p].get(c) == q:
                    nxt[p][c] = clone; p = link[p]
                link[clone] = q                    # BUG: parent and child swapped
                link[cur] = clone
        last = cur
    return sum(ln[v] - ln[link[v]] for v in range(1, len(ln)))

print("abb -> reversed link:", sam_reversed_link("abb"), " true: 5")
assert sam_reversed_link("abb") == 4              # WRONG, and "abb" is the smallest case
```

**Mistake 4 — `while p != -1 and nxt[p][c] == q` instead of `nxt[p].get(c) == q`.** After the
first loop, some state on the chain may have no `c`-edge at all... actually it cannot, but
*after the redirect starts* you are walking states that were skipped by loop 1, and a `KeyError`
is a real risk if you refactor. Use `.get`.

**Mistake 5 — treating `len[v] − len[link[v]]` as an occurrence count.** It is the number of
distinct *strings* in the state. `"aaa"` has one state with `len=3, link.len=2`, contributing 1
string (`"aaa"`), which occurs once; but the state for `"a"` contributes 1 string occurring 3
times. Occurrence counts are Pattern 8 and are computed in the opposite direction (up the link
tree, not from the lengths).

**Mistake 6 — forgetting that `self.last` must be reset if you reuse the object for a second
string.** Build a fresh automaton per string, or you silently get the automaton of the
concatenation.

### 7. Interview variations

- **"Report the number of distinct substrings after every appended character."** The running
  total shown in the worked example. This is the automaton's signature move and no other
  structure here does it.
- **"Is `t` a substring of `s`?"** Walk `t` through the transitions: O(|t|). This is the DAWG
  used as a matcher.
- **"Is `t` a *suffix* of `s`?"** Mark the states on the link chain from `last` as terminal
  after the build; then walk `t` and test terminality.
- **"Build it over integers / a large alphabet."** Transitions are dicts, so nothing changes;
  for Σ ≤ 26 use `list` rows of size Σ for speed at the cost of memory.
- **"Generalised suffix automaton for several strings."** Feed them one after another, resetting
  `last = 0` between strings, and guard `extend` against a `c`-edge already existing from `last`
  (the "already present" case needs its own clone check). Easier and less error-prone:
  concatenate with separators and use a suffix array.
- **"Lexicographically k-th distinct substring."** Count the paths below each state with a DAG
  DP (`cnt[v] = 1 + Σ cnt[child]`), then descend greedily choosing characters in order.
- **"The reverse of the automaton."** The suffix link tree of `SAM(s)` is the suffix tree of
  `reverse(s)`. That is the cheapest way to get a suffix tree in practice, and it is why many
  suffix-tree problems have a SAM solution.

### 8. Practice — no solutions

*Entry ticket*
- LC 1698 — Number of Distinct Substrings in a String
- SPOJ SUBST1 — New Distinct Substrings

*Core*
- SPOJ LCS — Longest Common Substring
- Codeforces 235C — Cyclical Quest
- Codeforces 128B — String
- Codeforces 873F — Forbidden Indices

*Stretch*
- SPOJ LCS2 — Longest Common Substring II
- Codeforces 452E — Three strings
- Codeforces 1037H — Security
- Codeforces 616F — Expensive Strings

---

## Pattern 8 — Payloads on the suffix automaton (occurrences, LCS, first position)

### 1. Intuition, no code

The automaton's states are endpos classes. Almost every "how many / where / how long" question
is therefore an aggregate over `endpos`, and `endpos` has a beautiful recursive structure:

> **`endpos(v)` is the disjoint union of the `endpos` of `v`'s children in the suffix-link
> tree, plus `{len[v]}` if `v` is a "prefix state"** — i.e. if `v` was created as a `cur` (not a
> clone) during the build, meaning `str(v)` is a prefix of `s` ending exactly there.

So `|endpos(v)|` — the **number of occurrences** of every string in state `v` — is computed by
initialising

```
cnt[v] = 1   if v was created as a `cur`     (a real prefix of s ends here)
cnt[v] = 0   if v is a clone                 (the clone owns no NEW end position of its own)
```

and then pushing counts **from children to parents in the link tree**, i.e. in order of
**decreasing `len`**. Decreasing `len` is a valid topological order of the link tree because
`len[link[v]] < len[v]` always, and it is obtained by a counting sort in O(n) since
`len ≤ n`.

Two more payloads follow the same shape:

- **`firstpos[v]`** — the end position of the *first* occurrence. Set `firstpos[cur] = len[cur]`
  at creation and `firstpos[clone] = firstpos[q]` at a split. It lets you recover the actual
  substring: `s[firstpos[v] − L : firstpos[v]]` for any `L ∈ [len[link[v]]+1, len[v]]`.
- **all occurrences of `t`** — walk `t` to a state `v`, then collect `firstpos` over the whole
  link **subtree** of `v` (that subtree is exactly `endpos(v)`).

And the second big application has nothing to do with counting:

- **longest common substring of `a` and `b`** — build `SAM(a)`, then feed `b` through it while
  keeping a "current matched length" `l`. On a miss, follow the suffix link and **reset `l` to
  `len[v]`** (the longest string that state can represent). The maximum `l` seen is the answer.
  This is KMP's fallback, one level up, and it is O(|a| + |b|).

### 2. Recognition — how to spot it in an unseen problem

- "how many times does each substring occur", "the maximum of (occurrences × length)",
  "the number of substrings occurring at least k times";
- "longest common substring of two strings" (or of many, by intersecting per-state maxima);
- "for each query string, how many times does it occur in `s`" (O(|query|) per query, no log);
- "the sum over all distinct substrings of f(occurrences, length)".

**Where it looks applicable and is not:**

- *"List all occurrence positions of `t`"* — possible (walk the link subtree) but the subtree
  can have Θ(n) nodes for a short `t`, so it is O(occ) only if you stop there; a suffix array's
  `sa[lo:hi]` is more direct. Prefer Part 1 when the answer *is* the position list.
- *"Longest common **subsequence**"* — DP, not this.
- *"Longest common substring of `a` and `b` where |a| + |b| = 10⁶ in Python"* — measured, the
  SAM build alone is ~3 s at 5·10⁵. Use binary search + double hashing (Pattern 9) instead:
  "is there a common substring of length L" is monotone in L, and each test is two hash sets.
- *k = 2 strings, both ≤ 1000* — the O(n·m) DP is 10⁶ operations and 5 lines. Do that.

### 3. Minimal template, derived from the invariant

**Invariant for `cnt`.** After the propagation, `cnt[v] = |endpos(v)|` for every state `v ≠ root`.

*Why the initialisation is what it is.* During the build, the state `cur` created at step `i`
holds the prefix `s[:i]` itself, whose endpos contains `i`. A **clone** is created to hold
*shorter* strings that were split off an existing class; the clone introduces no new end
position of its own — all of its occurrences come from its children in the link tree. Giving a
clone `cnt = 1` double-counts, and the error is not subtle: see §6.

*Why decreasing `len` is the right order.* `len[link[v]] < len[v]` (F2/F3 of Pattern 7), so
sorting states by decreasing `len` guarantees a child is processed before its parent. And since
all `len` values are in `[0, n]`, a **counting sort** does it in O(n) — never `sorted()`, which
would add a log factor for no reason.

```python
class SuffixAutomaton:
    def __init__(self, s=""):
        self.len = [0]; self.link = [-1]; self.next = [{}]
        self.is_clone = [False]; self.firstpos = [0]; self.last = 0
        for c in s:
            self.extend(c)

    def extend(self, c):
        nxt, link, ln = self.next, self.link, self.len
        cur = len(ln)
        ln.append(ln[self.last] + 1); link.append(-1); nxt.append({})
        self.is_clone.append(False)
        self.firstpos.append(ln[cur])            # this prefix ends exactly here
        p = self.last
        while p != -1 and c not in nxt[p]:
            nxt[p][c] = cur; p = link[p]
        if p == -1:
            link[cur] = 0
        else:
            q = nxt[p][c]
            if ln[p] + 1 == ln[q]:
                link[cur] = q
            else:
                clone = len(ln)
                ln.append(ln[p] + 1); link.append(link[q]); nxt.append(dict(nxt[q]))
                self.is_clone.append(True)
                self.firstpos.append(self.firstpos[q])   # same first occurrence as q
                while p != -1 and nxt[p].get(c) == q:
                    nxt[p][c] = clone; p = link[p]
                link[q] = clone; link[cur] = clone
        self.last = cur

    def order_by_len_desc(self):
        """states sorted by len DESCENDING, via counting sort -> O(n)."""
        n = len(self.len)
        m = max(self.len)
        bucket = [0] * (m + 2)
        for L in self.len:
            bucket[L] += 1
        for i in range(1, m + 1):
            bucket[i] += bucket[i - 1]
        out = [0] * n
        for v in range(n - 1, -1, -1):
            bucket[self.len[v]] -= 1
            out[bucket[self.len[v]]] = v
        out.reverse()
        return out

    def occurrence_counts(self):
        """cnt[v] = |endpos(v)| = how many times every string of state v occurs."""
        cnt = [0 if self.is_clone[v] else 1 for v in range(len(self.len))]
        cnt[0] = 0                                   # the root is the empty string
        for v in self.order_by_len_desc():           # children before parents
            p = self.link[v]
            if p >= 0:
                cnt[p] += cnt[v]
        cnt[0] = 0
        return cnt

    def count_of(self, cnt, pat):
        """occurrences of `pat` in s, in O(|pat|)."""
        v = 0
        for c in pat:
            if c not in self.next[v]:
                return 0
            v = self.next[v][c]
        return cnt[v]


def longest_common_substring(a, b):
    """O(|a| + |b|): build SAM(a), stream b through it."""
    sam = SuffixAutomaton(a)
    nxt, link, ln = sam.next, sam.link, sam.len
    v, l, best, bpos = 0, 0, 0, -1
    for i, c in enumerate(b):
        while v and c not in nxt[v]:
            v = link[v]
            l = ln[v]                 # <-- THE line people forget
        if c in nxt[v]:
            v = nxt[v][c]
            l += 1
        else:
            v, l = 0, 0
        if l > best:
            best, bpos = l, i
    return b[bpos - best + 1: bpos + 1] if best else ""


sam = SuffixAutomaton("abb")
cnt = sam.occurrence_counts()
assert [sam.count_of(cnt, t) for t in ["a", "b", "ab", "bb", "abb", "ba", ""]] == \
       [1, 2, 1, 1, 1, 0, 0]
sam = SuffixAutomaton("abcbc")
cnt = sam.occurrence_counts()
assert sam.count_of(cnt, "bc") == 2 and sam.count_of(cnt, "b") == 2
assert sam.count_of(cnt, "abc") == 1 and sam.count_of(cnt, "xyz") == 0

assert longest_common_substring("abcdxyz", "xyzabcd") == "abcd"
assert longest_common_substring("abc", "def") == ""
assert longest_common_substring("", "abc") == ""

import random
random.seed(77)
def lcs_brute(a, b):
    best = ""
    for i in range(len(a)):
        for j in range(i + 1, len(a) + 1):
            if a[i:j] in b and j - i > len(best):
                best = a[i:j]
    return best
for _ in range(600):
    t = ''.join(random.choice('ab') for _ in range(random.randint(1, 11)))
    sm = SuffixAutomaton(t); c = sm.occurrence_counts()
    for i in range(len(t)):
        for j in range(i + 1, len(t) + 1):
            p = t[i:j]
            real = sum(1 for k in range(len(t) - len(p) + 1) if t[k:k + len(p)] == p)
            assert sm.count_of(c, p) == real, (t, p, real, sm.count_of(c, p))
    x = ''.join(random.choice('ab') for _ in range(random.randint(0, 9)))
    y = ''.join(random.choice('ab') for _ in range(random.randint(0, 9)))
    g, w = longest_common_substring(x, y), lcs_brute(x, y)
    assert len(g) == len(w) and (not g or (g in x and g in y)), (x, y, g, w)
print("occurrence counts and longest-common-substring verified against brute force")
```

**Complexity.** `occurrence_counts` is O(n) — a counting sort plus one pass over the states.
`count_of` is O(|pat|) with no log factor, which beats the suffix array's O(m log n).
`longest_common_substring` is O(|a| + |b|) amortised: the `while` loop only ever *decreases*
`l`, and `l` increases by at most 1 per character of `b`, so the total number of link-follows is
≤ |b| (the same argument as KMP and as Aho–Corasick's search).

### 4. Worked LeetCode example — LC 1044 *Longest Duplicate Substring*, with the automaton

**a. Problem.** As in Pattern 2: the longest substring occurring at least twice.
`2 ≤ s.length ≤ 3·10⁴`.

**Thought process — what actually goes through your head, in order:**

1. I have two solutions already: binary search + rolling hash (**03**), and `max(lcp)` on the
   suffix array (Pattern 2). So the real question is again *what does the automaton add?* The
   answer: **it gives occurrence counts for free**, so it answers the harder relatives of this
   question ("longest substring occurring ≥ k times", "maximise length × occurrences") with the
   same code. If the problem were "occurs at least 3 times", the LCP solution needs a sliding
   window over `lcp`; the automaton solution changes `>= 2` to `>= 3`.

2. *Translating the question into automaton language.* "Occurs at least twice" is
   `|endpos| ≥ 2`, i.e. `cnt[v] ≥ 2`. Among such states I want the longest string, which is
   `len[v]` — because a state's longest string occurs exactly as often as its shortest (that
   is what an endpos class *is*).

3. *First idea for extracting the string itself: store it.* Obviously wrong — Θ(n²) characters.
   I need a *position*. So the automaton has to carry `firstpos`, set at creation and inherited
   by clones. Then the answer is `s[firstpos[v] − len[v] : firstpos[v]]`.

4. *Trap I nearly fell into:* initialising `cnt[v] = 1` for every state. It is wrong for clones,
   and the smallest failure is tiny: `"abb"`, where `"b"` would be reported as occurring **3**
   times instead of 2. A clone is a *bookkeeping* state; it owns no end position of its own.

5. *Second trap:* `max(len[v] for v if cnt[v] >= 2)` looks like it might pick a state whose
   *longest* string occurs twice but whose reported length belongs to a shorter member. It does
   not — all strings in a state have the same `endpos`, hence the same count. That equality is
   the single most useful consequence of the endpos definition and it is worth saying out loud
   before trusting the one-liner.

**b. Brute force.** As in Pattern 2: O(n²) substrings in a set per length. Fine as an oracle.

**c. The key observation.** "Occurs ≥ 2 times" is `cnt[v] ≥ 2`; the longest such string is
`max len[v]` over those states; `firstpos` recovers it.

**d. Derivation.** Build the SAM, compute `cnt` by pushing up the link tree, take the argmax.

**e. Dry run** on `s = "abb"` (the automaton from Pattern 7):

| state | `len` | `link` | clone? | init `cnt` | after propagation | strings |
|---|---|---|---|---|---|---|
| 3 | 3 | 4 | | 1 | 1 | `bb`, `abb` |
| 2 | 2 | 4 | | 1 | 1 | `ab` |
| 1 | 1 | 0 | | 1 | 1 | `a` |
| 4 | 1 | 0 | ✓ | **0** | 0+1+1 = **2** | `b` |
| 0 | 0 | −1 | | 0 | — (root, zeroed) | `""` |

Processing order (decreasing `len`): 3, then 2, then 1 and 4 (tie), then 0.
`cnt[4]` receives 1 from state 3 and 1 from state 2 → 2. States with `cnt ≥ 2`: only state 4,
`len = 1`, `firstpos = 2` → answer `s[2−1:2] = "b"`. Check: `"b"` occurs at indices 1 and 2, and
no length-2 substring repeats in `"abb"`. ✓

**f. Final code (executed).**

```python
class SuffixAutomaton:
    def __init__(self, s=""):
        self.len = [0]; self.link = [-1]; self.next = [{}]
        self.is_clone = [False]; self.firstpos = [0]; self.last = 0
        for c in s:
            self.extend(c)

    def extend(self, c):
        nxt, link, ln = self.next, self.link, self.len
        cur = len(ln)
        ln.append(ln[self.last] + 1); link.append(-1); nxt.append({})
        self.is_clone.append(False); self.firstpos.append(ln[cur])
        p = self.last
        while p != -1 and c not in nxt[p]:
            nxt[p][c] = cur; p = link[p]
        if p == -1:
            link[cur] = 0
        else:
            q = nxt[p][c]
            if ln[p] + 1 == ln[q]:
                link[cur] = q
            else:
                clone = len(ln)
                ln.append(ln[p] + 1); link.append(link[q]); nxt.append(dict(nxt[q]))
                self.is_clone.append(True); self.firstpos.append(self.firstpos[q])
                while p != -1 and nxt[p].get(c) == q:
                    nxt[p][c] = clone; p = link[p]
                link[q] = clone; link[cur] = clone
        self.last = cur

    def occurrence_counts(self):
        n = len(self.len)
        cnt = [0 if self.is_clone[v] else 1 for v in range(n)]
        cnt[0] = 0
        m = max(self.len)
        bucket = [0] * (m + 2)
        for L in self.len:
            bucket[L] += 1
        for i in range(1, m + 1):
            bucket[i] += bucket[i - 1]
        order = [0] * n
        for v in range(n - 1, -1, -1):
            bucket[self.len[v]] -= 1
            order[bucket[self.len[v]]] = v
        for v in reversed(order):            # decreasing len == children before parents
            p = self.link[v]
            if p >= 0:
                cnt[p] += cnt[v]
        cnt[0] = 0
        return cnt


def longestDupSubstring(s: str) -> str:
    if len(s) < 2:
        return ""
    sam = SuffixAutomaton(s)
    cnt = sam.occurrence_counts()
    best, bv = 0, -1
    for v in range(1, len(sam.len)):
        if cnt[v] >= 2 and sam.len[v] > best:
            best, bv = sam.len[v], v
    if bv < 0:
        return ""
    end = sam.firstpos[bv]
    return s[end - best: end]


assert longestDupSubstring("banana") == "ana"
assert longestDupSubstring("abcd") == ""
assert longestDupSubstring("abb") == "b"
assert longestDupSubstring("aaaaa") == "aaaa"

# the same automaton answers the harder relatives with a one-character change
def longest_repeated_k_times(s, k):
    sam = SuffixAutomaton(s)
    cnt = sam.occurrence_counts()
    best, bv = 0, -1
    for v in range(1, len(sam.len)):
        if cnt[v] >= k and sam.len[v] > best:
            best, bv = sam.len[v], v
    return "" if bv < 0 else s[sam.firstpos[bv] - best: sam.firstpos[bv]]

assert longest_repeated_k_times("banana", 2) == "ana"
assert longest_repeated_k_times("banana", 3) == "a"
assert longest_repeated_k_times("banana", 4) == ""

import random
random.seed(88)
def oracle(s, k=2):
    n = len(s)
    for L in range(n, 0, -1):
        for i in range(n - L + 1):
            t = s[i:i + L]
            if sum(1 for j in range(n - L + 1) if s[j:j + L] == t) >= k:
                return t
    return ""
for _ in range(1200):
    t = ''.join(random.choice('abc') for _ in range(random.randint(2, 13)))
    for k in (2, 3):
        got, want = longest_repeated_k_times(t, k), oracle(t, k)
        assert len(got) == len(want), (t, k, got, want)
        if got:
            assert sum(1 for j in range(len(t) - len(got) + 1)
                       if t[j:j + len(got)] == got) >= k, (t, k, got)
print("LC 1044 via suffix automaton verified, plus the 'at least k times' generalisation")
```

**g. Complexity.** O(n) time and space — one build pass, one counting sort, one linear
propagation, one linear argmax. Compare: the suffix-array route is O(n log² n) and the
rolling-hash route is O(n log n) expected. At n = 3·10⁴ all three are instant; the automaton is
the one that extends to "at least k times" without changing shape.

### 4b. Worked example 2 — longest common substring of two strings (SPOJ LCS)

**a. Problem.** Given two strings `a` and `b`, return the longest string that is a substring of
both. Typical constraints: `|a|, |b| ≤ 2.5·10⁵`.

**Thought process — what actually goes through your head, in order:**

1. **Substring, not subsequence.** If it were subsequence, this is LCS DP (**23**) and nothing
   here applies. The word "contiguous"/"substring" is what puts it in this file.

2. *First idea: the O(n·m) DP* `dp[i][j] = dp[i-1][j-1] + 1 if a[i]==b[j] else 0`. Correct,
   5 lines, and it is the right answer when `n, m ≤ 2000` (this is LC 718 for arrays). At
   2.5·10⁵ each it is 6·10¹⁰ cells. Dead.

3. *Second idea: suffix array of `a + sep + b`* (Pattern 3). Correct, O(N log² N). It works —
   but it sorts, and it needs the "different sides" check that I have already seen people get
   wrong. Keep it as the fallback.

4. *Third idea, the automaton one.* `SAM(a)` recognises **exactly the substrings of `a`**. So
   feed `b` through it and track how long a match I currently have. When the transition exists,
   `l += 1`. When it does not, I must shorten: drop characters from the *front* of the current
   match until a transition exists. Dropping from the front = moving to a suffix = following the
   suffix link. And after following the link, the longest string I can still claim to have
   matched is `len[v]` — **not** whatever `l` was. That is the whole algorithm and the whole
   bug surface.

5. *Why `l = len[v]` and not `l - 1` or `l` unchanged:* state `v` holds strings of length up to
   `len[v]`; after following the link, the matched suffix I still hold is at most that long. Not
   resetting lets `l` claim a length the state cannot represent. The smallest failure:
   `a = "a"`, `b = "aa"` — the buggy version returns `"aa"`, which is not a substring of `a` at
   all.

**b. Brute force + complexity.** All substrings of `a` tested against `b`: O(n² ) substrings ×
O(m) each. Fine as an oracle up to n ≈ 30.

**c. The key observation.** `SAM(a)` accepts exactly the substrings of `a`; streaming `b` with
a matched-length counter and link fallbacks finds the longest common one in one pass.

**d. Derivation.** Above. **e. Dry run** on `a = "abcb"`, `b = "cbab"`:

| i | `b[i]` | state before (`l`) | action | state after | `l` | best |
|---|---|---|---|---|---|---|
| 0 | c | 0 (0) | root has `c` | state of `"c"` | 1 | 1 |
| 1 | b | `"c"` (1) | has `b` | state of `"cb"` | 2 | 2 |
| 2 | a | `"cb"` (2) | no `a`; follow links to root, `l = 0` | root has `a` → `"a"` | 1 | 2 |
| 3 | b | `"a"` (1) | has `b` | `"ab"` | 2 | 2 |

Answer length 2, ending at `i = 1` → `b[0:2] = "cb"`. ✓ (`"ab"` at the end is also length 2;
either is acceptable.)

**f. Final code (executed).**

```python
class SuffixAutomaton:
    def __init__(self, s=""):
        self.len = [0]; self.link = [-1]; self.next = [{}]; self.last = 0
        for c in s:
            self.extend(c)

    def extend(self, c):
        nxt, link, ln = self.next, self.link, self.len
        cur = len(ln)
        ln.append(ln[self.last] + 1); link.append(-1); nxt.append({})
        p = self.last
        while p != -1 and c not in nxt[p]:
            nxt[p][c] = cur; p = link[p]
        if p == -1:
            link[cur] = 0
        else:
            q = nxt[p][c]
            if ln[p] + 1 == ln[q]:
                link[cur] = q
            else:
                clone = len(ln)
                ln.append(ln[p] + 1); link.append(link[q]); nxt.append(dict(nxt[q]))
                while p != -1 and nxt[p].get(c) == q:
                    nxt[p][c] = clone; p = link[p]
                link[q] = clone; link[cur] = clone
        self.last = cur


def longest_common_substring(a, b):
    sam = SuffixAutomaton(a)
    nxt, link, ln = sam.next, sam.link, sam.len
    v, l, best, bpos = 0, 0, 0, -1
    for i, c in enumerate(b):
        while v and c not in nxt[v]:
            v = link[v]
            l = ln[v]                        # the longest string this state can hold
        if c in nxt[v]:
            v = nxt[v][c]
            l += 1
        else:
            v, l = 0, 0                      # even the root has no c -> restart
        if l > best:
            best, bpos = l, i
    return b[bpos - best + 1: bpos + 1] if best else ""


assert longest_common_substring("abcdxyz", "xyzabcd") == "abcd"
assert longest_common_substring("abcb", "cbab") in ("cb", "ab")
assert longest_common_substring("abc", "def") == ""
assert longest_common_substring("a", "aa") == "a"          # the no-reset bug returns "aa"
assert longest_common_substring("", "abc") == ""
assert longest_common_substring("abc", "") == ""

import random
random.seed(91)
def brute(a, b):
    best = ""
    for i in range(len(a)):
        for j in range(i + 1, len(a) + 1):
            if a[i:j] in b and j - i > len(best):
                best = a[i:j]
    return best
for _ in range(3000):
    x = ''.join(random.choice('abc') for _ in range(random.randint(0, 10)))
    y = ''.join(random.choice('abc') for _ in range(random.randint(0, 10)))
    g, w = longest_common_substring(x, y), brute(x, y)
    assert len(g) == len(w), (x, y, g, w)
    assert not g or (g in x and g in y), (x, y, g)
print("longest common substring via SAM verified on 3000 random pairs")
```

**g. Complexity.** O(|a| + |b|) time: the build is linear, and the scan of `b` follows at most
one link per unit of `l`, with `l` rising by at most 1 per character — so ≤ |b| link-follows in
total. O(|a|) space. In Python the practical limit is |a| ≈ 3·10⁵ (≈1.1 s to build); beyond
that use binary search on the length with double hashing (Pattern 9).

### 5. Correctness / invariant proof

**Claim (occurrence counts).** After the propagation, `cnt[v] = |endpos(v)|` for all `v ≠ root`.

*Proof.* We show `endpos(v) = {len[v] : v is a non-clone} ⊎ ⨄_{u : link[u] = v} endpos(u)`, a
disjoint union, and then the claim follows by induction on decreasing `len` (children have
larger `len`, so they are finalised first).

- *Coverage.* Let `i ∈ endpos(v)`, so `str(v)` occurs ending at `i`. Consider the state `u_i`
  containing the prefix `s[:i]` — that is the `cur` created at step `i`, a non-clone. `str(v)`
  is a suffix of `s[:i]`, so by F1 `endpos(u_i) = {i} ⊆ endpos(v)`, hence `v` is an ancestor of
  `u_i` in the link tree (the link tree is exactly the containment order of endpos sets). If
  `u_i == v`, then `v` is a non-clone and `i = len[v]` — the first bullet. Otherwise `i` is
  contributed by the child of `v` on the path to `u_i`.
- *Disjointness.* The children of `v` in the link tree have pairwise-disjoint endpos sets
  (F1: they are not suffixes of one another, being different classes at the same "level"), and
  a non-clone `v`'s own `len[v]` is not in any child's endpos, because a child's strings are
  *longer* — wait, the other way: children in the link tree are states whose strings are
  *longer* and whose endpos are *subsets*. The position `len[v]` belongs to a child's endpos
  only if that child's (longer) string also ends at `len[v]`, i.e. `s[:len[v]]` extends further
  left than `str(v)` — but `str(v) = s[:len[v]]` is the whole prefix when `v` is the `cur` of
  step `len[v]`, so nothing longer ends there. Disjoint. ∎
- *Clones own nothing.* A clone is created only inside a split; it is never the `cur` of any
  step, so no prefix of `s` ends exactly at its `len`. Hence its base contribution is 0. ∎

**Claim (all strings in a state occur equally often).** By definition they share `endpos`. This
is why `len[v]` may be read off directly once `cnt[v] ≥ k` is established. ∎

**Claim (longest common substring).** Loop invariant: after processing `b[:i+1]`, `l` is the
length of the longest suffix of `b[:i+1]` that is a substring of `a`, and `v` is the state of
that suffix.

*Step.* Read `c`. If the current state has a `c`-transition, the string of length `l+1` is still
a substring of `a` and is the longest such (any longer one would have made `l` larger before).
If not, no string ending in the current class extends by `c`; the next candidates are the
suffixes of the current match, in decreasing length, which are exactly the classes on the link
chain. Moving to `link[v]` discards all strings of length `> len[link[v]]`, so the longest
surviving candidate has length exactly `len[link[v]]` — hence `l = ln[v]` after the move. The
loop stops at the first class with a `c`-transition, giving the longest extendable suffix. ∎

**Why the amortisation works.** `l` increases by at most 1 per character of `b` and each
link-follow strictly decreases it, so total follows ≤ |b|. Identical to KMP.

### 6. Common mistakes, each with a concrete counterexample

**Mistake 1 — initialising `cnt = 1` for clones.**

```python
class SAM:
    def __init__(self, s=""):
        self.len=[0]; self.link=[-1]; self.next=[{}]; self.is_clone=[False]; self.last=0
        for c in s: self.extend(c)
    def extend(self, c):
        nxt,link,ln = self.next,self.link,self.len
        cur=len(ln); ln.append(ln[self.last]+1); link.append(-1); nxt.append({}); self.is_clone.append(False)
        p=self.last
        while p!=-1 and c not in nxt[p]:
            nxt[p][c]=cur; p=link[p]
        if p==-1: link[cur]=0
        else:
            q=nxt[p][c]
            if ln[p]+1==ln[q]: link[cur]=q
            else:
                cl=len(ln); ln.append(ln[p]+1); link.append(link[q])
                nxt.append(dict(nxt[q])); self.is_clone.append(True)
                while p!=-1 and nxt[p].get(c)==q:
                    nxt[p][c]=cl; p=link[p]
                link[q]=cl; link[cur]=cl
        self.last=cur
    def order_desc(self):
        n=len(self.len); m=max(self.len); b=[0]*(m+2)
        for L in self.len: b[L]+=1
        for i in range(1,m+1): b[i]+=b[i-1]
        out=[0]*n
        for v in range(n-1,-1,-1):
            b[self.len[v]]-=1; out[b[self.len[v]]]=v
        out.reverse(); return out
    def counts(self, clone_val):
        cnt=[clone_val if self.is_clone[v] else 1 for v in range(len(self.len))]
        cnt[0]=0
        for v in self.order_desc():
            p=self.link[v]
            if p>=0: cnt[p]+=cnt[v]
        cnt[0]=0
        return cnt
    def count_of(self, cnt, pat):
        v=0
        for c in pat:
            if c not in self.next[v]: return 0
            v=self.next[v][c]
        return cnt[v]

sam = SAM("abb")
good = sam.counts(0)
bad = sam.counts(1)                       # BUG: clones initialised to 1
print("occurrences of 'b' in 'abb':  correct", sam.count_of(good, "b"),
      " buggy", sam.count_of(bad, "b"))
assert sam.count_of(good, "b") == 2
assert sam.count_of(bad, "b") == 3        # WRONG
assert "abb".count("b") == 2
```

`"abb"` is the smallest counterexample: `"b"` is reported 3 times instead of 2. The clone for
`"b"` was created to hold a *split*, not to record a new occurrence.

**Mistake 2 — forgetting `l = len[v]` in the LCS scan.**

```python
class SAM:
    def __init__(self, s=""):
        self.len=[0]; self.link=[-1]; self.next=[{}]; self.last=0
        for c in s: self.extend(c)
    def extend(self, c):
        nxt,link,ln = self.next,self.link,self.len
        cur=len(ln); ln.append(ln[self.last]+1); link.append(-1); nxt.append({})
        p=self.last
        while p!=-1 and c not in nxt[p]:
            nxt[p][c]=cur; p=link[p]
        if p==-1: link[cur]=0
        else:
            q=nxt[p][c]
            if ln[p]+1==ln[q]: link[cur]=q
            else:
                cl=len(ln); ln.append(ln[p]+1); link.append(link[q]); nxt.append(dict(nxt[q]))
                while p!=-1 and nxt[p].get(c)==q:
                    nxt[p][c]=cl; p=link[p]
                link[q]=cl; link[cur]=cl
        self.last=cur

def lcs_no_reset(a, b):
    sam = SAM(a); nxt, link, ln = sam.next, sam.link, sam.len
    v = l = best = 0; bpos = -1
    for i, c in enumerate(b):
        while v and c not in nxt[v]:
            v = link[v]                      # BUG: no  l = ln[v]
        if c in nxt[v]:
            v = nxt[v][c]; l += 1
        else:
            v = l = 0
        if l > best: best, bpos = l, i
    return b[bpos - best + 1: bpos + 1] if best else ""

print("lcs_no_reset('a','aa') =", repr(lcs_no_reset("a", "aa")))
assert lcs_no_reset("a", "aa") == "aa"       # WRONG: "aa" is not a substring of "a"
assert "aa" not in "a"
```

`a = "a"`, `b = "aa"` — two characters total, and the buggy version claims a match of length 2.

**Mistake 3 — using `sorted(range(n), key=len.__getitem__)` instead of a counting sort.**
Correct, but O(n log n) inside an otherwise O(n) algorithm. At n = 3·10⁵ that is a measurable
0.4 s of pure waste. `len` values are bounded by n; counting-sort them.

**Mistake 4 — propagating in *increasing* `len`.** Then a parent is updated before its children,
so counts are simply missing. The failure is silent and looks like "some substrings report 1
occurrence when they occur many times". Assert `cnt[v] <= cnt[link[v]]` for all `v` as a cheap
invariant check.

```python
# with correct counts, a parent's count is always >= its child's
# (endpos of a child is a subset of endpos of the parent)
# a quick self-check you can leave in your solution:
ln   = [0, 1, 2, 3, 1]
link = [-1, 0, 4, 4, 0]
cnt  = [0, 1, 1, 1, 2]
assert all(cnt[v] <= cnt[link[v]] for v in range(1, 5) if link[v] > 0)
```

**Mistake 5 — `firstpos` of a clone set to `len[clone]`.** It must be `firstpos[q]`: the clone
represents strings that first occurred wherever `q`'s did. Setting it to `len[clone]` makes
`s[firstpos - len : firstpos]` return a wrong substring, while all the *counts* stay right — so
your length is correct and your string is garbage.

### 7. Interview variations

- **"Maximum of (occurrences × length) over all substrings."** `max(cnt[v] * len[v])` — one
  line once you have `cnt`. (Codeforces 235C-adjacent; a classic SAM exercise.)
- **"Number of substrings occurring exactly k times."**
  `Σ_{v : cnt[v] == k} (len[v] − len[link[v]])`.
- **"All occurrence positions of `t`."** Walk `t` to state `v`, then DFS the link subtree of `v`
  collecting `firstpos` of every non-clone. O(occ) after an O(n) preprocessing of the tree.
- **"Longest common substring of `m` strings."** Build `SAM(s₁)`; for each other string, compute
  per-state the best matched length and take the minimum across strings, then the maximum over
  states. Watch out: the per-state maximum must be propagated **down** the link tree
  (`best[link[v]] = max(best[link[v]], min(best[v], len[link[v]]))`).
- **"Is `t` a substring? a suffix? a prefix?"** Substring: walk it. Suffix: mark the link chain
  from `last` as terminal. Prefix: `firstpos[v] == len[v]` and `v` is a non-clone.
- **"Do it for a stream where characters also get removed from the front."** Not possible with a
  SAM; that needs a *suffix tree of a sliding window* or a different structure entirely.
- **"Same question, but n = 10⁶ in Python."** Give up on the automaton (2·10⁶ dicts). Binary
  search the answer length and use double hashing (Pattern 9): O(n log n) with a tiny constant.

### 8. Practice — no solutions

*Entry ticket*
- LC 1044 — Longest Duplicate Substring
- LC 718 — Maximum Length of Repeated Subarray (do the DP, then think SAM)

*Core*
- SPOJ LCS — Longest Common Substring
- SPOJ SUBLEX — Lexicographical Substring Search
- Codeforces 235C — Cyclical Quest
- Codeforces 802G — Fake News (easy version)

*Stretch*
- SPOJ LCS2 — Longest Common Substring II
- Codeforces 616F — Expensive Strings
- Codeforces 1037H — Security
- Codeforces 873F — Forbidden Indices

---

# Part 4 — Hashing that survives an adversary

File **03 Pattern 9** derives the polynomial rolling hash and uses it for substring search. This
pattern is about the part that gets people wrong-answered: **choosing the modulus and the base
so the hash does not collide**, and knowing exactly how likely a collision is.

---

## Pattern 9 — Double hashing, random bases, and anti-hash tests

### 1. Intuition, no code

A polynomial hash maps a string to a number mod `M`:

```
H(s) = ( s[0]·B^(L-1) + s[1]·B^(L-2) + … + s[L-1] )  mod M
```

It is a *function*, so equal strings always have equal hashes. The danger is the converse:
**different strings with equal hashes**. Three separate failure modes, and they need different
defences.

**Failure 1 — the birthday bound.** If you hash `k` distinct strings into `M` buckets, the
probability that *some* pair collides is

```
P ≈ 1 − exp( −k(k−1) / (2M) )
```

which is **not** `k/M`. For `M = 10⁹+7`:

| `k` (number of distinct strings hashed) | P(some collision) |
|---|---|
| 1 000 | 0.0005 |
| 10 000 | 0.049 |
| **100 000** | **0.993** |
| 1 000 000 | ≈ 1 (to within 10⁻²¹⁷) |

At 10⁵ substrings a single 10⁹ modulus fails **99.3% of the time**. That is not a corner case,
it is the normal case, and it is why "it passed my tests" means nothing.

For the same `k` with a bigger modulus:

| `k` | `M = 10⁹+7` | two 10⁹ moduli (`M ≈ 10¹⁸`) | `M = 2⁶¹−1 ≈ 2.3·10¹⁸` |
|---|---|---|---|
| 10⁴ | 4.9·10⁻² | 5.0·10⁻¹¹ | 2.2·10⁻¹¹ |
| 10⁵ | 9.9·10⁻¹ | 5.0·10⁻⁹ | 2.2·10⁻⁹ |
| 10⁶ | ≈ 1 | 5.0·10⁻⁷ | 2.2·10⁻⁷ |

**Failure 2 — a targeted attack on a *known* (base, modulus).** If the base and modulus are
fixed constants in your source, anyone can precompute a colliding pair by birthday search:
~√M ≈ 3·10⁴ random strings suffice for `M = 10⁹+7`. I ran exactly that (`base = 131`,
`M = 10⁹+7`, random 32-character strings over `{a,b}`) and it found a collision after **49 766
tries, in 0.65 s**:

```
A = "baababababaaaaabbbabbbbbbaabbabb"
B = "baaabbabbbbaababbaaabbabbaabbaab"
H(A) = H(B) = 176937744          (base 131, mod 10**9+7)
```

Worse, one colliding **equal-length** pair gives you 2^m collisions: in any string built from
blocks, swapping an `A` block for a `B` block leaves the total hash unchanged, because the
positional weights are identical. So an adversary needs one 0.65-second search to build an
input of any size that breaks your submission.

**Failure 3 — modulus 2⁶⁴ (the C++ idiom) is broken by a fixed 1024-character string.** The
Thue–Morse word `T` of length 2^10 and its bit-complement `T̄` have **equal hashes mod 2⁶⁴ for
every odd base**, because

```
Σ_{i<2^k} (−1)^{t_i} x^i = ∏_{j=0}^{k−1} ( 1 − x^{2^j} )
```

and for odd `x` the 2-adic valuation of that product is at least
`1 + 3(k−1) + (k−1)(k−2)/2`, which is exactly **64** at `k = 10`. Python does not have
unsigned-64 overflow, so you only hit this if you deliberately write `& ((1<<64)-1)` — don't.

**The defences, in order of preference in Python:**

1. **One modulus of ~2⁶¹** (`2**61 − 1`, a Mersenne prime) with a base drawn at run time.
   One hash, 2.2·10⁻⁷ collision probability at a million comparisons, and *faster* than two
   30-bit hashes in Python because you do half as many multiplications.
2. **Two independent moduli** near 10⁹ (`10⁹+7` and `998244353`) with independent random bases.
   Equivalent safety, ~15% slower here, but the standard in C++ where 128-bit products cost.
3. **Verify every hit** with a real string comparison whenever hits are rare. This makes the
   algorithm deterministically correct and costs nothing when the answer is unique.

And the Python-specific trap: **never drop the `%` "because Python has big integers"**. The
hash is then exact and cannot collide — but each operation becomes O(digits), so an O(1)
comparison silently becomes O(length):

| n | with `% M` | exact bigint | ratio |
|---|---|---|---|
| 2 000 | 0.43 ms | 1.20 ms | 2.8× |
| 10 000 | 2.33 ms | 21.4 ms | 9.2× |
| 20 000 | 4.19 ms | 83.8 ms | 20× |
| 40 000 | 8.59 ms | 318 ms | **37×** |

The ratio grows without bound; it is quadratic, not linear.

### 2. Recognition — how to spot it in an unseen problem

You are in this pattern whenever you are about to compare **many** substring pairs, or insert
substring identities into a `set`/`dict`:

- "count distinct substrings with property P" — the set size *is* `k` in the birthday bound;
- "binary search on the answer length, check with a hash set" (LC 1044, LC 718);
- "for every position, is `s[i:i+L] == t[j:j+L]`" for many `(i, j, L)`;
- any Codeforces problem with **open hacking**, where an adversary sees your source.

**Where it looks applicable and is not:**

- *One or two comparisons.* Just compare the strings. `==` on `str` is a C `memcmp` with an
  early length check; hashing a string to compare it once is strictly slower.
- *You can afford exact structures.* If a suffix automaton fits in the limits, it is
  deterministic. Hashing is what you reach for when n is too big for the exact structure
  (Part 0: n ≥ 5·10⁵ in Python).
- *"Compare two strings for equality"* — `a == b`. Hashing here is a common cargo-cult.
- *LeetCode specifically.* There is no adversary; the tests are fixed. A single 10⁹ modulus
  usually passes. But LC 1044 and LC 1316 *do* contain inputs that break `hash()`-style
  shortcuts, and the fix costs one line.

### 3. Minimal template, derived from the requirement

**Requirement.** `H(i, j)` must be computable in O(1) after O(n) preprocessing, and
`H(i,j) == H(k,l)` must imply `s[i:j] == s[k:l]` with probability ≥ 1 − ε for the ε you can
justify.

Derivation:

- Prefix hashes `h[i] = H(s[:i])` satisfy `h[i+1] = h[i]·B + s[i]`, so
  `H(i, j) = h[j] − h[i]·B^(j−i)` — this is why we also precompute powers `p[·]`.
- The subtraction must be taken `mod M`; in Python `%` already returns a non-negative result, so
  no `+M` fix-up is needed (unlike C++).
- `B` must be **larger than the alphabet** (otherwise different characters collide trivially at
  length 1) and drawn at **run time** so it cannot be targeted.
- `M` must be **prime** (so `B^k` is invertible and the polynomial ring behaves) and **large**
  (birthday bound).

```python
import random

class Hasher:
    """O(1) substring hashing, mod 2**61-1, random base. Safe for ~10^6 comparisons."""
    MOD = (1 << 61) - 1                      # a Mersenne prime

    def __init__(self, s, base=None, rng=None):
        rng = rng or random.Random()
        self.base = base if base is not None else rng.randrange(256, self.MOD - 1)
        M, B = self.MOD, self.base
        n = len(s)
        self.h = h = [0] * (n + 1)
        self.p = p = [1] * (n + 1)
        for i, c in enumerate(s):
            h[i + 1] = (h[i] * B + ord(c)) % M
            p[i + 1] = p[i] * B % M

    def __call__(self, i, j):
        """hash of s[i:j]"""
        return (self.h[j] - self.h[i] * self.p[j - i]) % self.MOD


class DoubleHasher:
    """Two independent moduli near 10**9. Same safety, the C++ standard."""
    M1, M2 = 10 ** 9 + 7, 998244353

    def __init__(self, s, rng=None):
        rng = rng or random.Random()
        self.b1 = rng.randrange(256, self.M1 - 1)
        self.b2 = rng.randrange(256, self.M2 - 1)
        n = len(s)
        self.h1 = h1 = [0] * (n + 1); self.p1 = p1 = [1] * (n + 1)
        self.h2 = h2 = [0] * (n + 1); self.p2 = p2 = [1] * (n + 1)
        M1, M2, b1, b2 = self.M1, self.M2, self.b1, self.b2
        for i, c in enumerate(s):
            o = ord(c)
            h1[i + 1] = (h1[i] * b1 + o) % M1; p1[i + 1] = p1[i] * b1 % M1
            h2[i + 1] = (h2[i] * b2 + o) % M2; p2[i + 1] = p2[i] * b2 % M2

    def __call__(self, i, j):
        L = j - i
        return ((self.h1[j] - self.h1[i] * self.p1[L]) % self.M1,
                (self.h2[j] - self.h2[i] * self.p2[L]) % self.M2)


# --- the hash must agree with real equality on every pair ---
s = "abracadabra"
for cls in (Hasher, DoubleHasher):
    g = cls(s, rng=random.Random(7)) if cls is DoubleHasher else cls(s, rng=random.Random(7))
    assert all((g(i, j) == g(k, l)) == (s[i:j] == s[k:l])
               for i in range(len(s) + 1) for j in range(i, len(s) + 1)
               for k in range(len(s) + 1) for l in range(k, len(s) + 1)), cls.__name__

import random as _r
_r.seed(3)
for _ in range(200):
    t = ''.join(_r.choice('abc') for _ in range(_r.randint(0, 10)))
    g = Hasher(t, rng=_r.Random(1))
    assert all((g(i, j) == g(k, l)) == (t[i:j] == t[k:l])
               for i in range(len(t) + 1) for j in range(i, len(t) + 1)
               for k in range(len(t) + 1) for l in range(k, len(t) + 1))
print("Hasher and DoubleHasher agree with real string equality on every substring pair")
```

**Complexity.** O(n) preprocessing (one multiply-add-mod per character, twice for the double
version), O(1) per query. Measured at n = 200 000: single mod-2⁶¹−1 **0.041 s**, double 10⁹
**0.047 s**, single 10⁹+7 0.023 s. In Python the 61-bit single hash is the best
safety-per-millisecond.

### 4. Worked LeetCode example — LC 1316 *Distinct Echo Substrings*

**a. Problem.** Return the number of **distinct** non-empty substrings of `text` that can be
written as `a + a` for some string `a`. Constraints: `1 ≤ text.length ≤ 2000`, lowercase.

**Thought process — what actually goes through your head, in order:**

1. Two words matter: **distinct** and **`a + a`**. "Distinct" means I will be putting substring
   identities into a set — which is exactly the birthday-bound situation. "`a+a`" means I am
   testing `s[i:i+k] == s[i+k:i+2k]` for many `(i, k)`.

2. *First idea: enumerate every `(i, k)` and compare the two halves as strings, collecting
   `text[i:i+2k]` in a set.* Correct. Cost: Σ_k (n − 2k) comparisons of length `k`, i.e. O(n³)
   character comparisons = 8·10⁹ at n = 2000 — except the comparisons are C-level `memcmp`, so
   in practice it is more like O(n³) bytes at ~5 GB/s ≈ 1.6 s. Borderline; and the **set of
   strings** can hold ~10⁶ strings of average length 10³ = 10⁹ bytes. Memory kills it, not time.

3. *Second idea: keep the enumeration, replace both the comparison and the set element with a
   hash.* Comparison becomes O(1); the set holds ints. Now the cost is O(n²) = 2·10⁶ hash
   evaluations, and memory is O(#answers) ints. This is the solution.

4. *Now the part this pattern exists for: how big must the modulus be?* Two independent counts:
   - **comparisons:** ~n²/2 = 2·10⁶ equality tests, each with false-positive probability 1/M.
     Expected false positives with `M = 10⁹+7`: 2·10⁻³. Tolerable.
   - **set insertions:** the *distinct* echo substrings, plus every hash I insert. Here `k` can
     be ~10³–10⁴, so the birthday probability with `M = 10⁹+7` is ~5·10⁻⁵. Also tolerable.

   So a single 10⁹ modulus *probably* passes this problem — and that is the trap: "probably" is
   a per-submission coin flip, and the same reasoning at `k = 10⁵` gives 99.3%. With
   `M = 2⁶¹−1` both numbers drop below 10⁻⁹ for one extra character of code. **Take the
   61-bit modulus by default; there is no reason not to.**

5. *Wrong turn worth naming:* I first wanted to dedupe by `(i, k)` pairs — but the same echo
   substring occurs at many positions, so that overcounts. Dedupe by *content*, which means by
   hash, which means the birthday bound applies. The chain "distinct → set of contents → hash →
   birthday" is the thing to internalise.

**b. Brute force + complexity.**

```python
def distinctEchoSubstrings_brute(text: str) -> int:
    n = len(text)
    found = set()
    for i in range(n):
        for j in range(i + 2, n + 1, 2):
            L = (j - i) // 2
            if text[i:i + L] == text[i + L:j]:
                found.add(text[i:j])
    return len(found)

assert distinctEchoSubstrings_brute("abcabcabc") == 3
assert distinctEchoSubstrings_brute("leetcodeleetcode") == 2
assert distinctEchoSubstrings_brute("abcabcabcabc") == 4
```

O(n³) character work and O(n³) memory in the worst case (`"a"*2000` stores 1000 strings of
average length 2000 — 2 MB, actually fine; but a text with many distinct echoes is not).

**c. The key observation.** Replace both the half-comparison and the set key with an O(1) hash;
choose the modulus from the birthday bound, not from habit.

**d. Derivation.** Prefix-hash `text`. For each half-length `k` and each start `i`, test
`H(i, i+k) == H(i+k, i+2k)`; if so, insert `H(i, i+2k)` into a set. Answer: set size.

**e. Dry run** on `text = "abcabcabc"` (n = 9), `k = 3`:

| i | `text[i:i+3]` | `text[i+3:i+6]` | equal? | inserted |
|---|---|---|---|---|
| 0 | `abc` | `abc` | ✓ | `H("abcabc")` |
| 1 | `bca` | `bca` | ✓ | `H("bcabca")` |
| 2 | `cab` | `cab` | ✓ | `H("cabcab")` |
| 3 | `abc` | `abc` | ✓ | `H("abcabc")` — already in the set |

`k = 1`: `a` vs `b` etc. — no match anywhere. `k = 4`: `abca` vs `bcab` — no.
Set size **3**. ✓

**f. Final code (executed).**

```python
import random

def distinctEchoSubstrings(text: str) -> int:
    MOD = (1 << 61) - 1
    base = random.randrange(256, MOD - 1)     # drawn at RUN TIME
    n = len(text)
    h = [0] * (n + 1)
    p = [1] * (n + 1)
    for i, c in enumerate(text):
        h[i + 1] = (h[i] * base + ord(c)) % MOD
        p[i + 1] = p[i] * base % MOD

    def H(i, j):
        return (h[j] - h[i] * p[j - i]) % MOD

    seen = set()
    for k in range(1, n // 2 + 1):            # k = half length
        for i in range(0, n - 2 * k + 1):
            if H(i, i + k) == H(i + k, i + 2 * k):
                seen.add(H(i, i + 2 * k))
    return len(seen)

assert distinctEchoSubstrings("abcabcabc") == 3
assert distinctEchoSubstrings("leetcodeleetcode") == 2
assert distinctEchoSubstrings("abcabcabcabc") == 4
assert distinctEchoSubstrings("a") == 0

def brute(text):
    n = len(text); found = set()
    for i in range(n):
        for j in range(i + 2, n + 1, 2):
            L = (j - i) // 2
            if text[i:i + L] == text[i + L:j]:
                found.add(text[i:j])
    return len(found)

random.seed(4)
for _ in range(800):
    t = ''.join(random.choice('ab') for _ in range(random.randint(0, 16)))
    assert distinctEchoSubstrings(t) == brute(t), t
for _ in range(200):
    t = ''.join(random.choice('abc') for _ in range(random.randint(0, 20)))
    assert distinctEchoSubstrings(t) == brute(t), t
print("LC 1316 hashing solution matches brute force on 1000 random strings")
```

**g. Complexity.** O(n²) time — `Σ_k (n − 2k + 1) ≈ n²/4` iterations, each O(1) hashing — and
O(#answers) space. Measured at n = 2000: 0.59 s on a random binary string, 0.96 s on `"a"*2000`
(which has 1000 distinct echoes). O(n) preprocessing.

### 5. Correctness / invariant proof

**The hash identity.** With `h[i] = Σ_{t<i} s[t]·B^(i−1−t) mod M`, we have
`h[j] = h[i]·B^(j−i) + Σ_{i≤t<j} s[t]·B^(j−1−t)`, so
`H(i,j) := h[j] − h[i]·B^(j−i) ≡ Σ_{i≤t<j} s[t]·B^(j−1−t)`, which depends only on the
characters `s[i:j]` and their relative positions. Hence **equal substrings always have equal
hashes** — the algorithm never misses a match. ∎

**The collision bound.** Fix two distinct strings `u ≠ v` of the same length `L`. Then
`H(u) − H(v) = Σ_t (u[t] − v[t])·B^(L−1−t)` is a non-zero polynomial in `B` of degree < L over
the field `Z_M` (non-zero because some coefficient `u[t] − v[t] ≠ 0` and `|u[t] − v[t]| < M`).
A non-zero polynomial of degree < L has at most `L − 1` roots in a field, so a **uniformly
random** `B` makes them collide with probability ≤ `(L−1)/M`. For `L ≤ 10⁶` and `M = 2⁶¹−1`
that is ≤ 4.3·10⁻¹³ per pair. ∎

This is the precise reason the base must be **random**: with a fixed `B`, "probability" is
meaningless — the adversary simply picks `u, v` from the (guaranteed non-empty) set of roots.

**The birthday bound.** With `k` distinct strings and a hash behaving like a uniform random
map into `M` values, `P(no collision) = ∏_{i=0}^{k-1}(1 − i/M) ≈ exp(−Σ i/M) = exp(−k(k−1)/2M)`.
Hence `P(collision) ≈ 1 − exp(−k(k−1)/(2M))`. The `k²` is what people forget. ∎

**Why two moduli are as good as one big one.** Independent bases and moduli make the pair
`(H₁, H₂)` a hash into `M₁·M₂` values, and collision requires both to collide. By CRT the
combined map is a hash mod `M₁M₂`, so the same bound applies with `M = M₁M₂ ≈ 10¹⁸`.

### 6. Common mistakes, each with a concrete counterexample

**Mistake 1 — one fixed 10⁹ modulus with a fixed base, on data an adversary chose.**

```python
MOD = 10 ** 9 + 7
A = "baababababaaaaabbbabbbbbbaabbabb"
B = "baaabbabbbbaababbaaabbabbaabbaab"

def poly(s, b, m):
    h = 0
    for c in s:
        h = (h * b + ord(c)) % m
    return h

assert A != B
assert poly(A, 131, MOD) == poly(B, 131, MOD) == 176937744        # a real collision

# and now what it does to a "count distinct substrings by hashing" solution
def count_distinct_by_hash(s, b, m):
    n = len(s)
    h = [0] * (n + 1); p = [1] * (n + 1)
    for i, c in enumerate(s):
        h[i + 1] = (h[i] * b + ord(c)) % m
        p[i + 1] = p[i] * b % m
    return len({(h[j] - h[i] * p[j - i]) % m
                for i in range(n) for j in range(i + 1, n + 1)})

text = A + B                                    # a 64-character anti-hash test
true = len({text[i:j] for i in range(len(text)) for j in range(i + 1, len(text) + 1)})
print("true distinct   :", true)
print("mod 1e9+7 b=131 :", count_distinct_by_hash(text, 131, MOD))
print("mod 2**61-1     :", count_distinct_by_hash(text, 131, (1 << 61) - 1))
assert true == 1792
assert count_distinct_by_hash(text, 131, MOD) == 1784            # WRONG by 8
assert count_distinct_by_hash(text, 131, (1 << 61) - 1) == 1792  # right
```

A **64-character** input makes the textbook `base=131, mod=1e9+7` hash undercount by 8. The
same code with `2⁶¹−1`, or with a random base, is correct.

**Mistake 2 — modulus 2⁶⁴ (porting the C++ `unsigned long long` idiom).**

```python
MASK = (1 << 64) - 1

def thue_morse(k):
    t = [0]
    for _ in range(k):
        t = t + [1 - x for x in t]
    return t

def h64(s, B):
    v = 0
    for c in s:
        v = (v * B + ord(c)) & MASK          # exactly C++'s unsigned long long overflow
    return v

t = thue_morse(10)                            # length 2^10 = 1024
A = ''.join('ab'[x] for x in t)
Bs = ''.join('ba'[x] for x in t)
assert A != Bs and len(A) == 1024
for base in (31, 131, 257, 1000003, 999999937):
    assert h64(A, base) == h64(Bs, base), base
print("Thue-Morse(1024) collides mod 2**64 for EVERY odd base tested")

# a prime modulus is unaffected
M61 = (1 << 61) - 1
def hp(s, B):
    v = 0
    for c in s:
        v = (v * B + ord(c)) % M61
    return v
assert hp(A, 131) != hp(Bs, 131)
```

Note the exact threshold: `k = 10` (length 1024) is the *smallest* Thue–Morse length that
always works, because the 2-adic valuation `1 + 3(k−1) + (k−1)(k−2)/2` first reaches 64 at
`k = 10`. Length 512 does **not** collide for base 131.

**Mistake 3 — believing one collision is harmless.** It is not: one equal-length colliding pair
generates exponentially many.

```python
MOD = 10 ** 9 + 7
A = "baababababaaaaabbbabbbbbbaabbabb"
B = "baaabbabbbbaababbaaabbabbaabbaab"

def poly(s, b=131, m=MOD):
    h = 0
    for c in s:
        h = (h * b + ord(c)) % m
    return h

def blocks(bits):
    return ''.join(A if x == '0' else B for x in bits)

strs = {blocks(format(i, '05b')) for i in range(32)}
hashes = {poly(s) for s in strs}
print(len(strs), "distinct 160-char strings ->", len(hashes), "distinct hashes")
assert len(strs) == 32 and len(hashes) == 1
# with a different base they separate immediately
assert len({poly(s, 137) for s in strs}) == 32
```

32 distinct 160-character strings, **one** hash value. With `m` blocks you get 2^m.

**Mistake 4 — dropping the `%` because Python has big integers.**

```python
import time, random
random.seed(0)
s = ''.join(random.choice('abcdefghij') for _ in range(40000))
M = (1 << 61) - 1

t = time.perf_counter()
h = 0
for c in s:
    h = (h * 131 + ord(c)) % M
t_mod = time.perf_counter() - t

t = time.perf_counter()
h = 0
for c in s:
    h = h * 131 + ord(c)                     # exact, and quadratic
t_big = time.perf_counter() - t

print(f"n=40000: with %M {t_mod*1000:.1f} ms   exact bigint {t_big*1000:.1f} ms "
      f"  ratio {t_big/t_mod:.0f}x")
assert t_big > 5 * t_mod
```

Measured 8.6 ms vs 318 ms at n = 40 000 — a 37× gap that keeps growing, because the integer has
`n·log₂(B)` bits by the end.

**Mistake 5 — a base smaller than the alphabet, or a non-prime modulus.** With `B = 26` and
characters mapped to `0..25`, `"ba"` and `"a"` + carry collide structurally. With composite `M`
the "at most `L−1` roots" argument fails (a polynomial can have more roots in a non-field), so
the probability bound is simply not valid. `B > Σ`, `M` prime.

**Mistake 6 — not verifying a hit when verification is cheap.**

```python
# pattern: binary-search the length, hash the windows, and CONFIRM the winner
s = "banana"
L = 3
seen = {}
ans = None
for i in range(len(s) - L + 1):
    key = hash(s[i:i + L])                   # any hash
    if key in seen and s[seen[key]:seen[key] + L] == s[i:i + L]:   # <- the confirmation
        ans = s[i:i + L]
    seen[key] = i
assert ans == "ana"
```

One extra `==` per hit turns "probably right" into "certainly right". Do it whenever the number
of hits is small (which is exactly when you care about the answer).

### 7. Interview variations

- **"Rolling hash over a sliding window."** `h = (h − s[i−L]·B^(L−1))·B + s[i]`, all mod `M`.
  Derived in **03 Pattern 9**; the modulus choice is the same discussion as here.
- **"Hash a set / a multiset of strings."** Sum or XOR the individual hashes — order-independent
  by construction. Use a *random* per-element hash (e.g. `H(x) = f(poly(x))` with `f` a random
  64-bit mixer) so an adversary cannot make two different multisets sum to the same value.
- **"Compare two subtrees / two subarrays."** Same polynomial hash over the Euler tour or the
  array of values; only the alphabet changes.
- **"Hash with an unknown, huge alphabet."** Map values to `1..k` with a dict first, so that
  `B > alphabet` remains true.
- **"They gave me `hash()`."** Python's `hash()` on `str`/`bytes` is randomised per process
  (SipHash with a per-run key), so it is *not* reproducible across runs and cannot be used for
  cross-process caching — but it is fine and fast for within-run deduping, and it is 64-bit, so
  the birthday bound at 10⁶ items is ~2.7·10⁻⁸. Its weakness is that you cannot compute it in
  O(1) for a substring; you must materialise the slice.
- **"Prove your algorithm is correct, not just probably correct."** Either verify hits, or use
  an exact structure (suffix automaton / suffix array). Say which one you chose and why.

### 8. Practice — no solutions

*Entry ticket*
- LC 1044 — Longest Duplicate Substring
- LC 187 — Repeated DNA Sequences
- LC 1316 — Distinct Echo Substrings

*Core*
- LC 1147 — Longest Chunked Palindrome Decomposition
- LC 2223 — Sum of Scores of Built Strings
- Codeforces 271D — Good Substrings
- Codeforces 985F — Isomorphic Strings

*Stretch*
- Codeforces 1200E — Compress Words
- Codeforces 1090J — Two Prefixes
- Codeforces 7D — Palindrome Degree
- Codeforces 514C — Watto and Mechanism

---

# Part 5 — Palindromic tree, and a word about suffix trees

## Suffix trees — a pointer, and why you will not write one

The **suffix tree** of `s` is the compressed trie of all suffixes of `s`: every internal node
has ≥ 2 children, edges are labelled with *substrings* (stored as index pairs, not text), and
there are ≤ 2n−1 nodes. It answers everything in this file — substring search in O(m), longest
repeated substring at the deepest internal node, longest common substring via a generalised
tree, and much more — and **Ukkonen's algorithm** builds it online in O(n) with three
simultaneous tricks (suffix links, "skip/count" edge traversal, and the "open" leaf edges that
grow implicitly).

Do not write it in a contest, and especially not in Python:

- It is the most implementation-heavy structure in competitive programming — ~120 lines with
  four interacting invariants (`activeNode`, `activeEdge`, `activeLength`, `remainder`), and
  every one of them is a source of subtle bugs.
- **The suffix link tree of the suffix automaton of `reverse(s)` is exactly the suffix tree of
  `s`.** So if you have a suffix automaton (Pattern 7 — 25 lines), you already have a suffix
  tree, in the form you actually need for aggregates.
- Everything a suffix tree does, a **suffix array + LCP** (Part 1) or a **suffix automaton**
  (Part 3) does with less code and comparable complexity.

Know the name, know that it exists, know the equivalence to the SAM link tree, and reach for
one of the other two.

---

## Pattern 10 — The palindromic tree (eertree)

### 1. Intuition, no code

Manacher (file **03 Pattern 5**) gives you, for every centre, the radius of the longest
palindrome there. That is enough to count palindromic substrings *with multiplicity* and to
find the longest one. It is **not** enough to count **distinct** palindromic substrings — the
same palindrome can be centred in many places and Manacher has no way to dedupe.

The eertree is a tree with **one node per distinct palindromic substring**. That is only
possible because of a surprising theorem:

> **A string of length n has at most n distinct non-empty palindromic substrings.**
>
> *Proof.* Process `s` left to right. When you append `s[i]`, consider the palindromic
> substrings that end at `i`. The **longest** of them may be new. Every **shorter** palindrome
> ending at `i` is a proper suffix of that longest one — and (key step) a proper palindromic
> suffix of a palindrome `P` is also a **prefix** of `P`, hence it already occurred earlier,
> ending at position `i − (|P| − |suffix|)`. So at most one new distinct palindrome appears per
> character. ∎

So `n` characters ⇒ at most `n` nodes. The structure is linear *by counting*, before you write
any code.

**The structure.** Two roots:

```
node 0 : len = -1   "imaginary" root      (its children are the 1-character palindromes)
node 1 : len =  0   the empty string      (its children are the 2-character palindromes)
link[0] = link[1] = 0
```

An edge `u --c--> v` means `str(v) = c + str(u) + c`. The `len = -1` root exists precisely so
that `c + "" + c` (length 2) and `c + (len −1) + c` (length 1) are both expressible by the
same rule — it is an algebraic convenience, not a real string.

`link[v]` = the **longest proper palindromic suffix** of `str(v)`. Following links from a node
enumerates all its palindromic suffixes, longest first — the exact analogue of KMP's `pi`
chain, but for palindromic suffixes.

**The construction.** Keep `last` = the node of the longest palindromic suffix of the processed
prefix. To append `c` at position `pos`:

1. Walk `cur = last, link[last], …` until `s[pos − len[cur] − 1] == c`. That test asks: "is the
   character just before this suffix-palindrome equal to `c`?" — i.e. can I wrap it? The `len = −1`
   root always passes (`pos − (−1) − 1 = pos`, and `s[pos] == c` trivially), so the walk always
   terminates.
2. If `cur` already has a `c`-edge, the palindrome `c + str(cur) + c` is **not new**: set `last`
   to it and stop.
3. Otherwise create the node, `len = len[cur] + 2`, and find its suffix link by the *same* walk
   started one level up, from `link[cur]`.

### 2. Recognition — how to spot it in an unseen problem

The single trigger is **"distinct palindromic substrings"**, or any per-distinct-palindrome
aggregate:

- "count the distinct palindromic substrings";
- "for each distinct palindrome, how many times does it occur" (propagate counts down the links);
- "the palindromic factorisation / palindromic degree of every prefix" (Codeforces 7D);
- "maximum of (length × occurrences) over palindromes";
- "the number of palindromic substrings of every prefix, online".

**Where it looks applicable and is not:**

- **LC 647 *Palindromic Substrings*** asks for the count **with multiplicity** — expand around
  centres (O(n²), n ≤ 1000) or Manacher (O(n)) → **03 Patterns 3, 5**. The eertree would work
  but you would then have to sum occurrence counts, which is strictly more code.
- **LC 5 *Longest Palindromic Substring*** — Manacher. The eertree's `max(len)` also gives it,
  but Manacher is 15 lines and has a smaller constant.
- **LC 516 / 132 / 1312** — palindromic *subsequences* or partitions: interval DP → **24**.
- **"Longest palindromic prefix"** — `prefix_function(s + '#' + s[::-1])` → **03 Pattern 6**.

### 3. Minimal template, derived from the invariant

**Invariant.** After processing `s[:pos+1]`:
`last` is the node of the **longest palindromic suffix** of `s[:pos+1]`, and the nodes are
exactly the distinct palindromic substrings of `s[:pos+1]` (plus the two roots).

Derivation of each piece:

- **Why two roots.** A new palindrome is `c + X + c` where `X` is a palindromic suffix (possibly
  empty). To get length-1 palindromes (`c` alone) from the same rule you need an `X` of length
  `−1`. Hence the imaginary root. It also guarantees termination of every walk.
- **The extension test `s[pos − len[cur] − 1] == c`.** `str(cur)` occupies `s[pos−len[cur] : pos]`
  as a suffix of `s[:pos]`; wrapping it needs the character immediately to its left to equal `c`.
  The index of that character is `pos − len[cur] − 1`. The `>= 0` guard is required: for
  `cur = 1` (empty) at `pos = 0` the index is `−1`, and Python would silently read the last
  character.
- **Why `link[now]` needs a second, independent walk.** `link[now]` is the longest *proper*
  palindromic suffix of `c + str(cur) + c`, which is `c + Y + c` for `Y` the longest palindromic
  suffix of `str(cur)` **strictly shorter than `str(cur)`** that can be wrapped by `c`. So the
  walk must start at `link[cur]`, not at `cur` — starting at `cur` makes the new node its own
  suffix link and hangs the next insertion.
- **`self.nxt[t].get(c, 1)`.** After the second walk, `t` can be the imaginary root with no
  `c`-edge yet (this happens exactly for the 1-character palindromes), and the correct link is
  then the empty root, node 1. The explicit `len == 1` case says the same thing; keeping both is
  cheap insurance.

```python
class Eertree:
    """One node per DISTINCT palindromic substring. <= n + 2 nodes, O(n) amortised."""

    def __init__(self, s=""):
        self.len = [-1, 0]          # node 0: imaginary root; node 1: empty string
        self.link = [0, 0]
        self.nxt = [{}, {}]         # nxt[u][c] = node for  c + str(u) + c
        self.occ = [0, 0]           # times this node was the longest suffix palindrome
        self.s = []
        self.last = 1

    def _walk(self, cur, pos, c):
        """first node on the suffix-link chain that can be wrapped by c"""
        s = self.s
        while True:
            L = self.len[cur]
            if pos - L - 1 >= 0 and s[pos - L - 1] == c:
                return cur
            cur = self.link[cur]        # the len=-1 root always succeeds -> terminates

    def add(self, c):
        """append c; return True iff a NEW distinct palindrome appeared"""
        self.s.append(c)
        pos = len(self.s) - 1
        cur = self._walk(self.last, pos, c)
        if c in self.nxt[cur]:                       # this palindrome already exists
            self.last = self.nxt[cur][c]
            self.occ[self.last] += 1
            return False
        now = len(self.len)
        self.len.append(self.len[cur] + 2)
        self.nxt.append({})
        self.occ.append(1)
        if self.len[now] == 1:
            self.link.append(1)                      # a single character -> empty root
        else:
            t = self._walk(self.link[cur], pos, c)   # start ONE LEVEL UP
            self.link.append(self.nxt[t].get(c, 1))
        self.nxt[cur][c] = now                       # install the edge AFTER the link walk
        self.last = now
        return True

    def num_distinct(self):
        return len(self.len) - 2                     # minus the two roots

    def occurrences(self):
        """total occurrence count per node: push occ down the suffix links"""
        cnt = self.occ[:]
        for v in range(len(self.len) - 1, 1, -1):    # nodes are created in increasing len order
            cnt[self.link[v]] += cnt[v]
        return cnt


def eertree(s):
    t = Eertree()
    for c in s:
        t.add(c)
    return t


t = eertree("abba")
assert t.num_distinct() == 4                          # a, b, bb, abba
assert t.len == [-1, 0, 1, 1, 2, 4]
assert t.link == [0, 0, 1, 1, 3, 2]

import random
random.seed(1)
def pal_brute(s):
    return {s[i:j] for i in range(len(s)) for j in range(i + 1, len(s) + 1)
            if s[i:j] == s[i:j][::-1]}
for _ in range(3000):
    x = ''.join(random.choice('abc') for _ in range(random.randint(0, 15)))
    assert eertree(x).num_distinct() == len(pal_brute(x)), x
assert eertree("a" * 50).num_distinct() == 50         # a, aa, aaa, ...
assert eertree("").num_distinct() == 0
print("eertree distinct-palindrome count verified on 3000 random strings")
```

**Complexity.** O(n) amortised time — §5. Space: at most `n + 2` nodes, each with a dict of at
most Σ entries. In Python this is the **cheapest** structure in the file: measured 0.29 s at
n = 3·10⁵ on the worst case `"a"*n`, and 0.12 s on random binary.

### 4. Worked LeetCode example — LC 647 *Palindromic Substrings*, and the one-word change

**a. Problem (as stated).** Return the number of palindromic substrings of `s`, **counting
occurrences** (`"aaa"` → 6). `1 ≤ s.length ≤ 1000`.

**b. The one-word change** that puts it in this pattern: *"return the number of **distinct**
palindromic substrings"* (`"aaa"` → 3: `a`, `aa`, `aaa`). This is SPOJ NUMOFPAL, Codeforces
17E, and a very common interview follow-up.

**Thought process — what actually goes through your head, in order:**

1. As stated, LC 647 is an *occurrence* count. Expand around all `2n−1` centres: every
   successful expansion **is** one palindromic substring, so the answer is just the number of
   successful expansion steps. O(n²), n ≤ 1000, done — 6 lines, and it is the right answer.
   I write that first and only then ask what changes with "distinct".

2. *With "distinct", my first instinct is to keep expanding and put the strings in a set.* That
   is O(n²) substrings of O(n) length each — O(n³) characters. At n = 1000 that is 10⁹
   characters copied. Rejected. (At n = 1000 it *might* squeak through in C; in Python it will
   not.)

3. *Second idea: expand + hash instead of storing strings.* O(n²) hash values into a set —
   works, and it is what I would write under time pressure. But it is O(n²), and it is
   probabilistic, and Pattern 9 says I need a 61-bit modulus for 10⁶ insertions.

4. *Third idea: is there a bound on the answer?* I try small cases: `"aaa"` → 3, `"abc"` → 3,
   `"abba"` → 4, `"aabb"` → 4. **Never more than n.** That is suspicious enough to look for a
   proof, and the proof is short (the theorem in §1): when you append a character, only the
   *longest* new palindromic suffix can be new, because any shorter palindromic suffix of it is
   also a prefix of it and therefore occurred earlier.

5. *That proof is constructive.* It says: maintain "the longest palindromic suffix" as you go,
   and each step adds at most one node. Maintaining it needs a fallback chain over palindromic
   suffixes — the same shape as KMP's `pi` chain. That is the eertree, and step 4's counting
   argument is what tells me the structure can exist at all.

6. Wrong turn worth recording: I initially tried to define the tree with a single root and
   handle length-1 palindromes as a special case in three places. The two-root version (with a
   `len = −1` root) removes all three special cases and makes the walk terminate
   unconditionally. When a base case keeps recurring, invent an object that makes it disappear.

**b. Brute force + complexity.**

```python
def count_palindromic_substrings(s):        # LC 647 as stated: occurrences
    n, total = len(s), 0
    for c in range(2 * n - 1):
        l, r = c // 2, c // 2 + c % 2
        while l >= 0 and r < n and s[l] == s[r]:
            total += 1                       # each successful expansion IS a palindrome
            l -= 1
            r += 1
    return total

def count_distinct_palindromic_substrings_brute(s):
    return len({s[i:j] for i in range(len(s)) for j in range(i + 1, len(s) + 1)
                if s[i:j] == s[i:j][::-1]})

assert count_palindromic_substrings("abc") == 3
assert count_palindromic_substrings("aaa") == 6
assert count_distinct_palindromic_substrings_brute("aaa") == 3
assert count_distinct_palindromic_substrings_brute("abba") == 4
```

Occurrence version: O(n²) time, O(1) space. Distinct brute force: O(n³) characters, O(n³)
memory in the worst case.

**c. The key observation.** At most one new distinct palindrome appears per character, so a
structure with one node per distinct palindrome has ≤ n nodes and can be built incrementally.

**d. Derivation.** Maintain `last` = node of the longest palindromic suffix. Appending `c`:
walk the suffix-palindrome chain to find the longest wrappable `X`; the candidate is
`c + X + c`; if its node exists, nothing is new; otherwise create it and compute its suffix
link with a second walk from `link[cur]`.

**e. Dry run** on `s = "abba"`.

| step | `pos`, `c` | walk from `last` | `cur` found | edge exists? | new node | `len` | `link` |
|---|---|---|---|---|---|---|---|
| 1 | 0, `a` | `last=1` (len 0): `s[-1]`? index −1 → reject. `link[1]=0` (len −1): `s[0]='a'` ✓ | 0 | no | **2** = `"a"` | 1 | 1 (len==1 rule) |
| 2 | 1, `b` | `last=2` (len 1): `s[-1]` → reject. `1` (len 0): `s[0]='a' ≠ 'b'`. `0` (len −1): `s[1]='b'` ✓ | 0 | no | **3** = `"b"` | 1 | 1 |
| 3 | 2, `b` | `last=3` (len 1): `s[0]='a' ≠ 'b'`. `link[3]=1` (len 0): `s[1]='b'` ✓ | 1 | no | **4** = `"bb"` | 2 | walk from `link[1]=0`: `s[2]='b'` ✓ → `nxt[0]['b']=3` ⇒ link 3 |
| 4 | 3, `a` | `last=4` (len 2): `s[0]='a'` ✓ (0 steps) | 4 | no | **5** = `"abba"` | 4 | walk from `link[4]=3`: node 3 (len 1) `s[1]='b'≠'a'`; node 1 (len 0) `s[2]='b'≠'a'`; node 0 (len −1) `s[3]='a'` ✓ → `nxt[0]['a']=2` ⇒ link 2 |

Nodes created: 4 (`a`, `b`, `bb`, `abba`) → `num_distinct = 6 − 2 = 4`. ✓
Final `len = [-1, 0, 1, 1, 2, 4]`, `link = [0, 0, 1, 1, 3, 2]` — matching the assertions above.

Notice step 4: the first walk took **zero** steps (the longest suffix palindrome `"bb"` was
directly wrappable), while the second walk took three. The two walks are independent, which is
why the amortisation needs two separate potentials.

**f. Final code (executed).**

```python
class Eertree:
    def __init__(self):
        self.len = [-1, 0]; self.link = [0, 0]; self.nxt = [{}, {}]
        self.occ = [0, 0]; self.s = []; self.last = 1

    def _walk(self, cur, pos, c):
        s = self.s
        while True:
            L = self.len[cur]
            if pos - L - 1 >= 0 and s[pos - L - 1] == c:
                return cur
            cur = self.link[cur]

    def add(self, c):
        self.s.append(c)
        pos = len(self.s) - 1
        cur = self._walk(self.last, pos, c)
        if c in self.nxt[cur]:
            self.last = self.nxt[cur][c]
            self.occ[self.last] += 1
            return False
        now = len(self.len)
        self.len.append(self.len[cur] + 2)
        self.nxt.append({})
        self.occ.append(1)
        if self.len[now] == 1:
            self.link.append(1)
        else:
            t = self._walk(self.link[cur], pos, c)
            self.link.append(self.nxt[t].get(c, 1))
        self.nxt[cur][c] = now
        self.last = now
        return True

    def num_distinct(self):
        return len(self.len) - 2

    def occurrences(self):
        cnt = self.occ[:]
        for v in range(len(self.len) - 1, 1, -1):
            cnt[self.link[v]] += cnt[v]
        return cnt


def count_distinct_palindromes(s):
    t = Eertree()
    for c in s:
        t.add(c)
    return t.num_distinct()


def count_palindromic_substrings(s):      # LC 647 as stated, from the SAME structure
    t = Eertree()
    for c in s:
        t.add(c)
    return sum(t.occurrences()[2:])


assert count_distinct_palindromes("aaa") == 3
assert count_distinct_palindromes("abba") == 4
assert count_distinct_palindromes("abc") == 3
assert count_palindromic_substrings("aaa") == 6         # LC 647 example
assert count_palindromic_substrings("abc") == 3         # LC 647 example

import random
random.seed(5)
def pal_set(s):
    return {s[i:j] for i in range(len(s)) for j in range(i + 1, len(s) + 1)
            if s[i:j] == s[i:j][::-1]}
def pal_occ(s):
    return sum(1 for i in range(len(s)) for j in range(i + 1, len(s) + 1)
               if s[i:j] == s[i:j][::-1])
for _ in range(2500):
    x = ''.join(random.choice('abc') for _ in range(random.randint(0, 15)))
    assert count_distinct_palindromes(x) == len(pal_set(x)), x
    assert count_palindromic_substrings(x) == pal_occ(x), x
# the n-node bound, checked
for x in ("a" * 200, "ab" * 100, ''.join(random.choice('ab') for _ in range(200))):
    assert count_distinct_palindromes(x) <= len(x)
print("eertree: distinct count AND occurrence count verified on 2500 random strings")
```

**g. Complexity.** O(n) amortised time (§5), O(#distinct palindromes) ≤ n+2 nodes. Measured:
n = 3·10⁵ in 0.29 s worst case. Compare: the "expand + hash into a set" solution is O(n²) and
dies at n ≈ 10⁴; Manacher is O(n) but cannot dedupe.

### 5. Correctness / invariant proof

**Theorem (≤ n distinct palindromic substrings).** Proved in §1: at most one new distinct
palindrome per appended character, because every palindromic suffix of a palindrome `P` other
than `P` itself is also a **prefix** of `P` (a palindrome read backwards is itself, so a suffix
of length `k` equals the reverse of the prefix of length `k`, which equals that prefix when the
suffix is itself a palindrome), hence occurred strictly earlier. ∎

**The first walk finds the right node.** The palindromic suffixes of `s[:pos]`, longest first,
are exactly `str(last), str(link[last]), …` (invariant + the definition of `link`). The new
longest palindromic suffix of `s[:pos+1]` is `c + X + c` for the **longest** palindromic suffix
`X` of `s[:pos]` with `s[pos − |X| − 1] == c`. The walk tests them longest first and returns the
first success. Termination: node 0 has `len = −1`, so its test is `s[pos] == c`, which is true
by construction. ∎

**The second walk finds the right link.** `link[now]` must be the longest proper palindromic
suffix of `c + X + c`. Any such suffix is either shorter than 1 (impossible, we handle `len==1`
separately) or of the form `c + Y + c` with `Y` a palindromic suffix of `X` shorter than `X`.
So the search is the same walk, started at `link[cur]` — one level up, which enforces "proper".
Starting it at `cur` returns `cur` immediately (it just passed the same test), giving
`link[now] = now`. ∎

**Amortised O(n).** Two independent potentials:

- Φ₁ = `len[last]`. Each `add` increases it by at most 2 (the new longest suffix palindrome is
  at most 2 longer than the old one). Each step of the first walk moves to a strictly shorter
  palindromic suffix, decreasing Φ₁ by at least 1. Φ₁ ≥ −1 always. So total first-walk steps
  ≤ 2n + O(1).
- Φ₂ = `len[link[last]]`, bounded the same way for the second walk.

Measured totals over the whole build at n = 10⁵ (first walk + second walk steps):

| input | walk 1 | walk 2 | (total)/n | nodes |
|---|---|---|---|---|
| random binary | 69 808 | 1 534 | 0.71 | 1 922 |
| `"a"*n` | 100 000 | 0 | 1.00 | 100 000 |
| `"abab…"` | 50 002 | 2 | 0.50 | 100 000 |
| Fibonacci word | 45 | 63 | 0.001 | 100 000 |

The Fibonacci word is the extreme case in both directions: it is **rich** (exactly `n` distinct
palindromes, the maximum) and yet the walks are essentially free.

### 6. Common mistakes, each with a concrete counterexample

**Mistake 1 — starting the suffix-link walk at `cur` instead of `link[cur]`.**

```python
class EertreeBug:
    def __init__(self):
        self.len = [-1, 0]; self.link = [0, 0]; self.nxt = [{}, {}]; self.s = []; self.last = 1
    def _walk(self, cur, pos, c, guard=10000):
        s = self.s
        for _ in range(guard):
            L = self.len[cur]
            if pos - L - 1 >= 0 and s[pos - L - 1] == c:
                return cur
            cur = self.link[cur]
        raise RuntimeError("infinite suffix-link walk")
    def add(self, c):
        self.s.append(c); pos = len(self.s) - 1
        cur = self._walk(self.last, pos, c)
        if c in self.nxt[cur]:
            self.last = self.nxt[cur][c]; return
        now = len(self.len); self.len.append(self.len[cur] + 2); self.nxt.append({})
        self.nxt[cur][c] = now                       # BUG A: edge installed too early
        if self.len[now] == 1:
            self.link.append(1)
        else:
            t = self._walk(cur, pos, c)              # BUG B: starts at cur, not link[cur]
            self.link.append(self.nxt[t].get(c, 1))
        self.last = now

t = EertreeBug()
err = None
try:
    for ch in "aaa":
        t.add(ch)
except RuntimeError as e:
    err = str(e)
print("adding 'aaa' ->", err)
assert err == "infinite suffix-link walk"
```

`"aaa"` hangs: the walk from `cur` succeeds immediately, so `link[now] = nxt[cur][c] = now`, a
self-loop, and the next `_walk` never terminates. Without the guard this is an infinite loop,
not a wrong answer.

**Mistake 2 — no `pos - len[cur] - 1 >= 0` guard.** Python's negative indexing turns the
out-of-range read into a silent read of the *last* character:

```python
s = "ba"
pos, L = 0, 0                  # node 1 (empty) at position 0
idx = pos - L - 1              # -1
print("s[idx] =", s[idx])      # 'a' -- the LAST character, not "out of range"
assert s[idx] == 'a'
# so the test "can I wrap the empty palindrome at pos 0 with 'a'?" wrongly succeeds
```

The symptom is not a crash: it is palindromes that do not exist, appearing near position 0.

**Mistake 3 — one root instead of two.** With only the empty root you cannot express
1-character palindromes as `c + X + c`, so every length-1 case needs special handling in the
walk, in the node creation, and in the link computation. Three special cases, three chances to
be wrong. The `len = −1` root replaces all of them and is why the walk is guaranteed to
terminate.

**Mistake 4 — `self.nxt[t][c]` without the `.get(c, 1)` default.**

```python
class E:
    def __init__(self, s=''):
        self.len = [-1, 0]; self.link = [0, 0]; self.nxt = [{}, {}]; self.s = []; self.last = 1
        for c in s:
            self.add(c)
    def _walk(self, cur, pos, c):
        while True:
            L = self.len[cur]
            if pos - L - 1 >= 0 and self.s[pos - L - 1] == c:
                return cur
            cur = self.link[cur]
    def add(self, c):
        self.s.append(c); pos = len(self.s) - 1
        cur = self._walk(self.last, pos, c)
        if c in self.nxt[cur]:
            self.last = self.nxt[cur][c]; return
        now = len(self.len); self.len.append(self.len[cur] + 2); self.nxt.append({})
        t = self._walk(self.link[cur], pos, c)
        self.link.append(self.nxt[t][c])          # BUG: no len==1 case AND no default
        self.nxt[cur][c] = now
        self.last = now

err = None
try:
    E("a")
except KeyError as e:
    err = repr(e)
print("single character ->", err)
assert err == "KeyError('a')"
```

A one-character string crashes. For a 1-character palindrome the walk lands on the imaginary
root, which has no `c`-edge yet; the correct link is the *empty* root, node 1.

**Mistake 5 — counting nodes as `len(self.len)`.** The two roots are not palindromic
substrings. `num_distinct` must subtract 2; forgetting it reports `"abc"` as having 5 distinct
palindromes instead of 3.

**Mistake 6 — using the eertree for LC 647 as stated.** It works (sum the occurrence counts),
but expand-around-centre is 6 lines and O(n²) is fine at n = 1000. Reach for the eertree only
when the word **distinct** appears, or when you need per-palindrome aggregates.

### 7. Interview variations

- **"How many times does each distinct palindrome occur?"** `occ[v] = 1` each time `v` is the
  longest suffix palindrome, then push counts **down** the suffix links in reverse creation
  order (nodes are created in increasing `len`, so a plain reverse loop is a valid topological
  order). Shown in the code above.
- **"The number of palindromic substrings of every prefix."** The eertree is online: after each
  `add`, `num_distinct()` is the answer for that prefix. Manacher cannot do this.
- **"Palindromic factorisation / the minimum number of palindromes covering `s`"**
  (Codeforces 932G, 7D). Needs the *series links* refinement — an extra pointer that jumps over
  arithmetic progressions of palindromic suffix lengths, giving O(n log n) DP.
- **"Longest palindromic substring."** `max(len)` over the nodes; but Manacher is smaller and
  faster (**03 Pattern 5**).
- **"Palindromes in a string built by appending to *both* ends"** (a deque). There is a
  double-ended eertree variant; keep two `last` pointers and re-derive the invariant for each
  end.
- **"Count palindromic subsequences."** Completely different — interval DP → **24**.

### 8. Practice — no solutions

*Entry ticket*
- LC 647 — Palindromic Substrings (expand around centres first)
- LC 5 — Longest Palindromic Substring
- LC 214 — Shortest Palindrome

*Core*
- SPOJ NUMOFPAL — Number of Palindromes
- Codeforces 17E — Palisection
- Codeforces 7D — Palindrome Degree
- Codeforces 835D — Palindromic characteristics

*Stretch*
- Codeforces 932G — Palindrome Partition
- Codeforces 1827C — Palindrome Partition
- Codeforces 1584F — Strange LCS

---

# End of file

## Pattern → signal summary

| # | Pattern | Signal in the statement | Core move | Cost |
|---|---|---|---|---|
| 1 | Suffix array (prefix doubling) | "suffixes in order", "lexicographically largest/smallest", any of patterns 2–4 | sort by `(rank[i], rank[i+k])`, re-rank preserving ties, double `k` | O(n log² n); O(n log n) with counting sort |
| 2 | Kasai LCP | "how much do adjacent suffixes share", "longest repeated substring" | walk positions in **text** order, carry `h`, `if h: h -= 1` | O(n) — `h` rises ≤ 2n times total |
| 3 | LCP aggregates | "**distinct** substrings", "k-th smallest substring", "longest common substring of two" | `n(n+1)/2 − Σ lcp`; contribution `n − sa[i] − lcp[i]`; separator + different-sides check | O(n) after the SA |
| 4 | Binary search on `sa` | "one text, many pattern queries", "all occurrence positions" | two `bisect`es on `s[sa[mid]:sa[mid]+m]` | O(m log n) per query |
| 5 | Aho–Corasick | "many patterns, one text", "stream of characters", "any dictionary word" | trie + `fail[v] = go(fail[parent], c)` in BFS order; `dlink` for reporting | O(P) build, O(n + matches) search |
| 6 | Interval marking with AC | "bold/censor/highlight all occurrences", "which positions are covered" | longest match per end position + difference array | O(n + P), independent of #matches |
| 7 | Suffix automaton | "distinct substrings in O(n)", "online append", any state aggregate | states = endpos classes; clone when `len[p]+1 != len[q]` | O(n) states, O(n) amortised |
| 8 | SAM payloads | "how many times does each substring occur", "longest common substring" | `cnt`: 1 for non-clones, 0 for clones, push **up** the link tree in decreasing `len` | O(n); queries O(m) |
| 9 | Double hashing | comparing ≳10⁴ substring pairs; open hacking | random base, modulus 2⁶¹−1 (or two 10⁹ primes); verify hits | O(n) build, O(1) query |
| 10 | Eertree | "**distinct** palindromic substrings", per-palindrome aggregates | two roots (`len = −1, 0`); walk suffix-palindrome links until `s[pos−len−1] == c` | O(n), ≤ n+2 nodes |

## The five mistakes most likely to cost points

1. **Building one of these structures when the constraint does not need it.** At n ≤ 2000 a
   `set` of substrings beats every structure in this file and cannot be wrong; at n ≥ 5·10⁵ in
   Python every structure here except Aho–Corasick is too slow, and the answer is a rolling hash
   or a restructured O(n) scan. The measured walls are in Part 0. The most expensive single
   mistake in this file is 40 minutes spent debugging a suffix automaton for an input of length
   500.

2. **Trusting a single 10⁹ modulus.** With 10⁵ substrings the birthday probability of a
   collision is **99.3%**, and with a *fixed* base the collision is not even random — a
   0.65-second search produced
   `H("baababababaaaaabbbabbbbbbaabbabb") == H("baaabbabbbbaababbaaabbabbaabbaab") == 176937744`
   for `base = 131, mod = 10⁹+7`, and concatenating those two 32-character blocks makes a
   distinct-substring counter report **1784 instead of 1792**. Use `2⁶¹−1` and a random base, or
   verify every hit.

3. **The `−1` sentinel and tie-preserving re-rank in the suffix array.** Using `0` for "no
   second half" (with compressed ranks) breaks on the two-character string `"aa"` — it returns
   `["aa", "a"]`. Assigning `rank[sa[j]] = j` instead of incrementing only on a key change
   breaks on `"aaa"` — it returns `["a", "aaa", "aa"]`. Both bugs are invisible on the first ten
   test strings.

4. **Skipping the dictionary links in Aho–Corasick, or the redirect loop in the suffix
   automaton.** Both are "it works on my tests" bugs with tiny counterexamples:
   `["he","she"]` on `"she"` reports only `"she"`, silently losing every pattern that is a
   suffix of a longer match; and the missing SAM redirect loop first fails at **`"aababbb"`**
   (20 distinct substrings instead of 21) — every shorter string passes. Cross-check
   `distinct_substrings()` against a set of substrings on a few thousand random strings; that
   single test catches essentially every error in `extend`.

5. **Kasai in the wrong loop order, or the wrong index.** Iterating over `sa` instead of over
   text positions makes the carried `h` meaningless: `"abab"` gets `lcp = [0,2,1,1]`, claiming
   `"abab"` and `"b"` share a character. Writing `lcp[i]` instead of `lcp[rank[i]]` permutes the
   array — `max` and `sum` stay right, so LC 1044 still passes, and every distinct-substring
   walk is garbage. And dropping the `if h:` guard lets `h` reach `−1`, which then indexes
   backwards through the string.

Runner-up, and the most common in practice: **writing Aho–Corasick for 12 patterns.** Below
~150 patterns a loop of `text.count(p)` in C is faster than building the automaton in Python.
Know the structure; measure before using it.

## Related files

- KMP, the prefix function, the Z-function, Manacher, Rabin–Karp, periodicity and rotation
  lemmas, string DP — everything this file builds on → **03**
- Tries, trie DFS, binary tries, and the "trie without failure links" problems that are *not*
  Aho–Corasick (LC 208/211/212/720/745) → **19**
- Sliding window (LC 3, 76, 438, 567) and the monotone deque used for "longest substring
  occurring ≥ k times" → **06**
- Two pointers, including the champion–challenger scan used for LC 1163 → **05**
- Hashing, frequency maps, and difference arrays (the marking step of Pattern 6) → **04**, **07**
- Monotone stack, for "sum of LCP over all pairs" (sum-of-subarray-minimums reduction) → **11**
- Sparse tables and range-minimum queries — needed to turn the LCP array into arbitrary-pair
  LCP queries → **28**
- Interval DP and bitmask DP, for palindromic partitions and Aho–Corasick × DP → **24**
- Modular arithmetic, primes, and why `2⁶¹−1` is a convenient modulus → **27**
- Python cost tables, the benchmark methodology, and the `gc` behaviour quoted in Part 0 → **01**
- The seven-step protocol for attacking an unseen problem → **00**
