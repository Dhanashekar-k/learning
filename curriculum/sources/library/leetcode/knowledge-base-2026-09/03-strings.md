# 03 — Strings

> A string is an array of small integers that you are not allowed to write to. Almost
> everything in this file follows from those two facts. **The immutability produces the
> performance traps** (Part 0). **The "array of small integers" produces the algorithms** —
> canonical keys, palindromic radii, prefix functions, rolling hashes (Parts 1–3). **The
> fact that a string is also *text* produces the parsing problems** (Parts 4–5), where the
> hard part is never the algorithm, it is deciding what the states are before you type.
>
> This file deliberately does **not** re-teach two pointers (**05**), sliding window
> (**06**), hashing/frequency maps (**04**) or backtracking (**17**). Those files own most of
> the "string" problems on LeetCode. What is left — and what is here — is what is specific to
> strings *as a data type*: the mechanics, and the string-only algorithms that have no
> analogue for a list of integers.

---

## Recognition card

**Structure in one line:** an immutable, indexable sequence of characters over a known
alphabet — so every operation is either *(a)* a read (free, O(1) per char), *(b)* a build
(must be batched or it is O(n²)), or *(c)* a comparison of two windows (which is the whole
subject of substring search).

**The invariant (the one that unifies Parts 1–3):** *every string problem that is not
parsing is a problem about **equality of substrings**.* You either
- reduce strings to a **canonical key** so that equivalent strings become `==` (Part 1), or
- exploit that a **long match implies shorter matches inside it**, so previously-computed
  match information transfers to the next position (Parts 2–3: expand-around-centre,
  Manacher, KMP, Z), or
- replace the equality test with an **O(1) hash comparison** and verify (Part 3).

**Signals in the problem statement**
| Phrase | Goes to |
|---|---|
| "anagram", "rearrangement of", "same letters" | canonical key — Pattern 1 |
| "pattern", "isomorphic", "follows the pattern", "replace letters bijectively" | structural key — Pattern 2 |
| "palindrome" + *substring* | expand around centre / Manacher — Patterns 3, 5 |
| "palindrome" + *subsequence* / "minimum cuts" | interval DP — Pattern 4 |
| "occurrence of `needle` in `haystack`", "index of first match" | KMP / Z / str.find — Patterns 6, 7 |
| "repeated substring", "period", "rotation", "concatenate `k` times" | periodicity lemmas — Pattern 8 |
| "longest duplicated substring", "any repeated substring of length L" | binary search + rolling hash — Pattern 9 |
| "valid number", "parse", "convert to integer", "malformed input" | state machine — Pattern 10 |
| "format into lines", "read in zigzag", "arrange in rows" | index arithmetic — Pattern 11 |
| "simplify", "canonical path", "roman numeral" | scan-and-reduce — Pattern 12 |
| "compress in place", "O(1) extra space" on a `list[str]` | read/write pointers — Pattern 13 |
| "encode a list of strings into one string, decode it back" | length-prefix framing — Pattern 14 |
| "arrange the numbers to form the largest number", "sorted in this alien order" | custom comparator — Pattern 15 |
| `'*'` / `'?'` / `'.'` in a pattern | two-string DP — Pattern 16 |

**Anti-signals — looks like a string topic, is something else**

| Looks like | Actually |
|---|---|
| LC 3 *Longest Substring Without Repeating Characters* | sliding window on a validity predicate → **06**. Nothing string-specific happens. |
| LC 76 *Minimum Window Substring*, 438, 567 | sliding window + a frequency map → **06**/**04**. The "string" is incidental; the same code works on a list of ints. |
| LC 125 *Valid Palindrome*, 680, 344 | two pointers → **05**. Only Patterns 3–5 (finding *all* palindromic substrings) are string-algorithmic. |
| LC 139 *Word Break*, 472 | DP over a dictionary → **23**/**19**. The substring test is `in a set`, not a string algorithm. |
| LC 208/211/212 tries, 79 *Word Search* | trie / backtracking → **19**, **17**. |
| LC 22 *Generate Parentheses*, 17, 131, 93 | backtracking that happens to build strings → **17**. |
| LC 20 *Valid Parentheses*, 394 *Decode String*, 227 | stack → **11**. LC 71 is here only because path canonicalisation is a *string* normalisation. |
| "longest common subsequence / edit distance / 72 / 1143 / 583" | two-string DP → **23**/**24**. Only LC 44 and 10 are in this file, because the pattern language is the point. |
| LC 5 solved as "LCS of `s` and `reverse(s)`" | **wrong** — see Pattern 3, mistake 4. `"abacdfgdcaba"` gives `"abacd"`, not a palindrome. |

**Cost table** (n = length, L = word length, Σ = alphabet size, m = pattern length)

| Operation | Cost | Reason |
|---|---|---|
| `s[i]` | O(1) | flat array of fixed-width code points |
| `s[i:j]` | **O(j − i)** | strings are immutable, so a slice is a *copy*; there are no views |
| `s + t` | O(len(s)+len(t)) | allocates a new buffer and memcpy's both |
| `s += c` in a loop | **O(n²)** normally, O(n) only under CPython's refcount-1 hack | see §0.1 — do not rely on the hack |
| `''.join(list_of_n_chars)` | O(n) | one pass to sum lengths, one allocation, one pass to copy |
| `s == t` | O(min) worst case, O(1) on a length mismatch | memcmp, with an early length check |
| `s.find(t)` / `t in s` | O(n) expected, O(n+m) worst | CPython uses Crochemore–Perrin two-way (long needles) or Bloom-filtered Horspool (short) |
| `sorted(s)` | O(L log L) | comparison sort of L characters |
| `Counter(s)` | O(L) | one dict update per char (C-level fast path for str) |
| `[0]*Σ` counting loop | O(L), O(Σ) space | one array increment per char |
| `s.translate(table)` | O(n) | one C-level table lookup per char, no Python bytecode |
| `s.count(c)`, `s.replace`, `s[::-1]` | O(n) | C loops; ~30× a Python `for` over the same data |
| expand-around-centre | O(n²) worst | 2n−1 centres × up to n/2 expansion each |
| Manacher | O(n) | each successful expansion pushes the right edge right by 1, and it never moves left |
| prefix function / Z-function | O(n) | the border length `k` rises at most once per index, so it can fall at most n times in total |
| Rabin–Karp | O(n+m) expected | O(1) hash update per shift; verification only on a hash hit |

**Template skeleton**

```python
# The three moves that cover most of this file.

# 1. canonical key: equivalence -> ==
def group_by_key(items, key):
    from collections import defaultdict
    buckets = defaultdict(list)
    for it in items:
        buckets[key(it)].append(it)          # key must be HASHABLE: tuple/str/bytes
    return list(buckets.values())

# 2. build, never concatenate
def build(chars):
    out = []
    for c in chars:
        out.append(c)                        # amortised O(1)
    return ''.join(out)                      # one allocation

# 3. transfer previous match info instead of recomputing it
def prefix_function(s):
    pi, k = [0] * len(s), 0
    for i in range(1, len(s)):
        while k and s[i] != s[k]:
            k = pi[k - 1]                    # the only fallback that can be correct
        k += s[i] == s[k]
        pi[i] = k
    return pi

assert sorted(map(sorted, group_by_key(["eat","tea","tan"], lambda w: ''.join(sorted(w))))) == [['eat','tea'],['tan']]
assert build("abc") == "abc"
assert prefix_function("aabaaab") == [0, 1, 0, 1, 2, 2, 3]
```

---

## Trick index

Scan this page when stuck. Each line is a **move**, not a summary.

**Mechanics (Part 0)**

1. Accumulate into a `list` and finish with `''.join` — reach for it the moment you are
   adding characters to a string inside a loop.
2. Convert to `list(s)`, edit by index, `''.join` at the end — reach for it when the problem
   says "modify in place" or you need random-access writes.
3. Move an index instead of writing `s = s[1:]` — reach for it whenever you are consuming a
   string from the front; the slice version is quietly O(n²).
4. Use `bytearray` (and slice assignment) instead of `list[str]` — reach for it when the
   alphabet is ASCII, `n` is large, and you want C-speed bulk edits and 8× less memory.
5. `ord(c) - 97` into a `[0]*26` array instead of a dict — reach for it when the alphabet is
   fixed and small and you will build the counter millions of times.
6. `bytes(cnt26)` or `tuple(cnt26)` as the hash key — reach for it when a `Counter` needs to
   become a dict key (a `Counter` is unhashable).
7. `str.maketrans` + `str.translate` — reach for it for any per-character remap or bulk
   delete; it is ~40× a `''.join(map(d.get, s))` and ~10× `re.sub`.
8. `s.count`, `s.find`, `s.replace`, `s[::-1]`, `sorted(s)` — reach for these before writing
   a Python loop; they are C loops and beat hand-written scans by 20–40×.

**Canonical form (Patterns 1–2)**

9. Reduce every string to a canonical key, then group/compare with `==` — reach for it when
   the problem defines "the same" by some equivalence, not by literal equality.
10. Sorted-characters key `''.join(sorted(s))` — reach for it for anagram equivalence when
    words are short (measured crossover: below ~length 100).
11. Count-tuple key `bytes([0]*26 counts)` — reach for it for anagram equivalence when words
    are long, because it is O(L) not O(L log L).
12. First-occurrence-index encoding `[first_index_of(c) for c in s]` — reach for it when
    letters may be **relabelled bijectively** and only the *shape* matters.
13. Two maps, not one — reach for it whenever the required mapping is a **bijection**;
    one map accepts `("badc","baba")` and is wrong.
14. Canonicalise the *token list*, not the string — reach for it when the units are words
    (LC 290); the same encoder works on any sequence of hashables.

**Palindromes (Patterns 3–5)**

15. Expand around all **2n−1** centres (n single, n−1 gaps) — reach for it when you need the
    longest / the count of palindromic substrings and n ≤ ~2000.
16. Count palindromes by counting successful expansions — reach for it in LC 647; each
    successful step *is* one more palindromic substring, so no separate counting is needed.
17. Interval DP `dp[i][j]` filled by increasing length — reach for it when a palindrome test
    sits *inside* another DP and you need O(1) lookups later.
18. Interleave with `'#'` to make every palindrome odd-length — reach for it when the
    even/odd case split is doubling your code (this is Manacher's first step).
19. Manacher's mirror transfer `p[i] = min(r-i, p[2*c-i])` — reach for it when you need all
    palindromic radii in O(n), or when n ≥ 10⁵ makes centre expansion quadratic.
20. Fold "is `s[i:j+1]` a palindrome" into an expand loop that updates a 1-D `cut` array —
    reach for it in LC 132 to avoid materialising the n² boolean table.

**Substring search & periodicity (Patterns 6–9)**

21. Prefix function `pi[i]` = longest proper border of `s[:i+1]` — reach for it whenever the
    question is about *prefixes that are also suffixes*.
22. On mismatch, fall back to `pi[k-1]` — reach for it as the **only** correct retry: it is
    the next-longest border, and skipping to it cannot skip a match.
23. Run the pattern automaton over the text without concatenating — reach for it when the
    text is huge or arrives as a stream.
24. `pattern + sentinel + text`, then look for `pi[i] == m` — reach for it when you want one
    function to do both preprocessing and search (also the shape for LC 214, LC 1392).
25. `prefix_function(s + '#' + s[::-1])[-1]` = length of the longest palindromic **prefix** —
    reach for it in LC 214 *Shortest Palindrome*.
26. Z-function `z[i]` = length of the longest common prefix of `s` and `s[i:]` — reach for it
    when you need "how far does the pattern match *starting here*", which is the natural
    quantity for LC 1392, 3008, and most CP string problems.
27. `n % (n - pi[-1]) == 0 and pi[-1] > 0` — reach for it for "is this string a repetition
    of a shorter one" (LC 459), and to get the **smallest period** `n - pi[-1]`.
28. `s in (s+s)[1:-1]` — the same question in one line; reach for it when you want the
    answer without writing an algorithm (derivation in Pattern 8).
29. `len(a) == len(b) and b in a + a` — reach for it for "is `b` a rotation of `a`" (LC 796).
30. `s + t == t + s` as the test for "s and t are powers of a common string" — reach for it
    in LC 1071; then the answer is `s[:gcd(len(s), len(t))]`.
31. `k = ceil(len(b)/len(a))`, try `k` and `k+1` only — reach for it in LC 686; more copies
    can never help, and that bound needs a one-line proof.
32. Polynomial rolling hash with a **random** base mod 2⁶¹−1 — reach for it when you need
    O(1) equality of arbitrary substrings.
33. Double hashing (two independent moduli) — reach for it when you will compare ≳10⁴
    substrings; a single 10⁹ modulus fails the birthday bound at 99.3% for 10⁵ comparisons.
34. **Verify every hash hit with a real string comparison** — reach for it always; it costs
    nothing when hits are rare and converts a possibly-wrong algorithm into a certainly-right
    one.
35. Binary search on the answer length + rolling hash — reach for it when "does a duplicate
    of length L exist" is monotone in L (LC 1044, 718).
36. Pack a tiny alphabet into fixed-width bits and roll with a mask — reach for it when
    Σ ≤ 4 and the window length is fixed (LC 187: 2 bits × 10 chars = a 20-bit int).

**Parsing & simulation (Patterns 10–12)**

37. Write the state list down **before** writing code — reach for it the moment a problem
    says "valid"/"parse"/"malformed"; the states are the specification.
38. Promote an `if` chain to a table-driven DFA — reach for it when you are past ~4 boolean
    flags and the interactions stop fitting in your head (LC 65).
39. Compute the destination index arithmetically instead of simulating the walk — reach for
    it when the layout is periodic (LC 6: period `2r−2`).
40. `length + len(w) + len(line) > maxWidth` as the "does it still fit" test — reach for it
    in LC 68; `len(line)` is exactly the number of mandatory single spaces.
41. `divmod(total_spaces, gaps)` and give the remainder to the leftmost gaps — reach for it
    for any "distribute k items into g slots, left-biased" requirement.
42. Look one symbol ahead to decide add-or-subtract — reach for it for Roman numerals
    (LC 13) and any notation with a subtractive form.
43. Descending greedy over a (value, symbol) table that already contains the exceptions —
    reach for it in LC 12; putting `900:'CM'` in the table removes every special case.
44. `path.split('/')` then reduce with a stack, ignoring `''` and `'.'` — reach for it for
    any hierarchical-path normalisation (LC 71).

**Building & encoding (Patterns 13–14)**

45. Independent `read` and `write` indices over the same list — reach for it for in-place
    compression (LC 443); `write ≤ read` is the invariant that makes it safe.
46. Length-prefix framing `f"{len(s)}#{s}"`, never a delimiter — reach for it whenever the
    payload can contain *any* character (LC 271). There is no safe sentinel.

**Order (Pattern 15)**

47. `cmp_to_key` with `a+b > b+a` — reach for it when the required order is defined by
    *concatenation*, not by value or lexicographic order (LC 179).
48. Rank-map the alphabet into indices and compare the mapped lists — reach for it for any
    "sorted under a custom alphabet" question (LC 953); or `str.maketrans` the words into the
    standard alphabet and let `sorted` do the work.

**Wildcards (Pattern 16)**

49. `*` = *any sequence* ⟹ `dp[i][j] = dp[i-1][j] or dp[i][j-1]` — reach for it in LC 44.
50. `x*` = *zero or more of the previous char* ⟹ `dp[i][j] = dp[i][j-2] or (match and dp[i-1][j])`
    — reach for it in LC 10. The `j-2` is the whole difference between the two problems.
51. Greedy with a remembered star position — reach for it when LC 44 needs O(1) space; keep
    `star` and `mark`, and on failure resume with the star swallowing one more character.

---

# Part 0 — The Python string, mechanically

Everything here was measured on the machine this file was written on (CPython 3.11). The
*ratios* are what matter, not the absolute milliseconds.

## 0.1 Immutability, and the O(n²) it hides

`str` has no mutating operations. `s += c` does not append; it **allocates a new string of
length `len(s)+1` and copies the old one into it**. Do that n times and you copy
1 + 2 + ⋯ + n = n(n+1)/2 characters. That is the O(n²).

CPython has a well-known optimisation that hides this: in `ceval`, `s = s + t` (and `s += t`)
checks whether `s`'s reference count is 1 and, if so, `realloc`s in place instead of copying.
When it fires the loop is O(n). **It fires only when the string has exactly one reference**,
which means: a local variable in a function, not aliased, not a global, not an attribute, not
an element of a list.

This is the single most dangerous performance fact about Python strings, because the fast
case is the one you test with.

```python
import time

def concat_local(n):            # s is a fast local, refcount 1 -> in-place realloc
    s = ''
    for _ in range(n):
        s += 'a'
    return s

G = ''
def concat_global(n):           # G lives in the module dict -> refcount 2 -> real copy
    global G
    G = ''
    for _ in range(n):
        G += 'a'
    return G

def concat_local_aliased(n):    # `keep` holds a second reference -> real copy
    s = ''
    keep = None
    for _ in range(n):
        keep = s
        s += 'a'
    return s

def build_join(n):
    out = []
    for _ in range(n):
        out.append('a')
    return ''.join(out)

def t(f, n):
    st = time.perf_counter(); f(n); return (time.perf_counter() - st) * 1000

print(f"{'n':>8} {'+= local':>10} {'+= global':>10} {'+= aliased':>11} {'list+join':>10}")
for n in (25_000, 50_000, 100_000, 200_000):
    print(f"{n:8d} {t(concat_local,n):10.1f} {t(concat_global,n):10.1f} "
          f"{t(concat_local_aliased,n):11.1f} {t(build_join,n):10.1f}")
```

```
       n   += local  += global  += aliased  list+join
   25000        1.1        5.2         5.0        0.9
   50000        2.2       28.9        29.2        1.6
  100000        4.2      119.6       112.8        3.0
  200000        8.4      475.6       453.5        7.5
```

Read the columns. `+= local` doubles when n doubles — linear. `+= global` and `+= aliased`
**quadruple** when n doubles — quadratic. At n = 200 000 the aliased version is 60× slower
than `''.join`, and the gap grows without bound.

**The rule.** Never `+=` a string in a loop, even when it happens to be fast. The
optimisation is a CPython implementation detail with a fragile trigger condition, it does not
exist in PyPy or in any other implementation, and one refactor (hoisting `s` to `self.s`,
storing it in a list, passing it to a logger) turns your O(n) solution into an O(n²) one with
no visible change at the call site. **Build into a list, join once.**

**Why `''.join` is the right primitive.** It is two passes at C level: one to sum the lengths
of all pieces, one `memcpy` per piece into a single allocation of exactly the right size.
One allocation total, n characters copied total — O(total length).

```python
import time
src = ['a'] * 1_000_000
for label, f in [("''.join(list)     ", lambda: ''.join(src)),
                 ("''.join(genexpr)  ", lambda: ''.join(c for c in src)),
                 ("''.join(listcomp) ", lambda: ''.join([c for c in src]))]:
    st = time.perf_counter(); f(); print(label, f"{(time.perf_counter()-st)*1000:7.1f} ms")
```

```
''.join(list)          6.0 ms
''.join(genexpr)      31.9 ms
''.join(listcomp)     17.0 ms
```

`join` needs to know the total length before allocating, so it must materialise a generator
into a list anyway — and it does so more slowly than a list comprehension does. **Pass
`join` a list, not a generator**, whenever the sequence is already available.

## 0.2 The build-a-string decision table

| You need to… | Use | Why |
|---|---|---|
| append characters/pieces in a loop | `out = []` … `''.join(out)` | one allocation at the end |
| set `s[i] = c` by index | `a = list(s)` … `''.join(a)` | lists are mutable; join is O(n) |
| the same, ASCII only, n large | `bytearray(s.encode())` … `.decode()` | 1 byte/char instead of an 8-byte pointer; supports slice assignment |
| repeat a piece k times | `piece * k` | one allocation, C loop |
| glue a fixed number of known pieces | `f"{a}{b}{c}"` or `a + b + c` | no loop, no quadratic risk |
| map every character through a table | `s.translate(tbl)` | §0.7 — 40× a Python loop |
| remove a character class | `s.translate(str.maketrans('', '', chars))` | 8× a genexpr, 10× `re.sub` |
| insert/delete in the middle repeatedly | `list` (or `collections.deque` at the ends) | strings have no cheap splice |

## 0.3 Slicing costs money

`s[i:j]` copies. There is no such thing as a string view in Python (`memoryview` works on
`bytes`, not `str`). Two consequences:

```python
import timeit, time
setup = "s = 'ab' * 500_000"                     # 1e6 characters
for stmt, label in [("s[:len(s)//2]",      "s[:n/2]   copies 500k"),
                    ("s[:10]",             "s[:10]    copies 10"),
                    ("s[::-1]",            "s[::-1]   copies 1e6"),
                    ("s.startswith('ab')", "startswith  no copy"),
                    ("s[0:2] == 'ab'",     "s[0:2]==  copies 2")]:
    t = timeit.timeit(stmt, setup, number=200) / 200
    print(f"   {label:24s} {t*1e6:9.1f} us")

def peel(n):                      # the anti-pattern
    s = 'a' * n
    while s:
        s = s[1:]

def walk(n):                      # the fix
    s = 'a' * n
    i = 0
    while i < len(s):
        i += 1

print()
for n in (20_000, 40_000, 80_000):
    st = time.perf_counter(); peel(n); a = (time.perf_counter()-st)*1000
    st = time.perf_counter(); walk(n); b = (time.perf_counter()-st)*1000
    print(f"   n={n:6d}   s = s[1:]  {a:8.1f} ms      index walk {b:6.1f} ms")
```

```
   s[:n/2]   copies 500k      15.4 us
   s[:10]    copies 10         0.1 us
   s[::-1]   copies 1e6      639.3 us
   startswith  no copy         0.1 us
   s[0:2]==  copies 2          0.1 us

   n= 20000   s = s[1:]       3.3 ms      index walk    1.4 ms
   n= 40000   s = s[1:]      19.4 ms      index walk    4.7 ms
   n= 80000   s = s[1:]      77.5 ms      index walk    5.5 ms
```

Peeling quadruples per doubling — quadratic. Two practical rules:

1. **Compare prefixes with `startswith`/`endswith`, not with a slice.** `s[i:i+m] == p`
   allocates an m-character copy each time; `s.startswith(p, i)` does not.
2. **Short slices are fine.** `s[i:i+3]` is O(3). The trap is slicing a *fraction of the
   whole string* inside a loop, which is what makes it n × n.

A subtle one: **`s[i:j] == t[k:l]` inside a doubly-nested loop is the hidden `n` that turns
your "O(n²)" palindrome solution into O(n³)**. Comparing substrings is never free; that is
the entire reason rolling hashes exist.

## 0.4 `str` vs `list[str]` vs `bytes` vs `bytearray`

```python
import sys
n = 1_000_000
print(f"str  (all ASCII)          {sys.getsizeof('a'*n):>12,d} bytes   1 byte/char")
print(f"str  (+ one U+00E9)       {sys.getsizeof('a'*n+chr(0xE9)):>12,d} bytes   still latin-1, 1 byte/char")
print(f"str  (+ one U+03C0)       {sys.getsizeof('a'*n+chr(0x3C0)):>12,d} bytes   UCS-2, 2 bytes/char")
print(f"str  (+ one U+1D11E)      {sys.getsizeof('a'*n+chr(0x1D11E)):>12,d} bytes   UCS-4, 4 bytes/char")
print(f"bytes                     {sys.getsizeof(b'a'*n):>12,d} bytes")
print(f"bytearray                 {sys.getsizeof(bytearray(b'a'*n)):>12,d} bytes")
print(f"list[str]                 {sys.getsizeof(list('a'*n)):>12,d} bytes   8-byte pointers")
```

```
str  (all ASCII)             1,000,049 bytes   1 byte/char
str  (+ one U+00E9)          1,000,074 bytes   still latin-1, 1 byte/char
str  (+ one U+03C0)          2,000,076 bytes   UCS-2, 2 bytes/char
str  (+ one U+1D11E)         4,000,080 bytes   UCS-4, 4 bytes/char
bytes                        1,000,033 bytes
bytearray                    1,000,057 bytes
list[str]                    8,000,056 bytes   8-byte pointers
```

CPython stores a `str` in the narrowest of three widths that fits its widest code point
(PEP 393). A single non-Latin-1 character doubles the memory of the whole string. On LeetCode
the input is ASCII, so this rarely matters — but it explains why `list(s)` is 8× the memory
even though 1-character strings are interned singletons: you are paying for a million
*pointers*.

```python
import time
n = 1_000_000
L = list('a' * n)
st = time.perf_counter()
for i in range(0, n, 2): L[i] = 'A'
r1 = ''.join(L)
print(f"list[str], per-index write + join   {(time.perf_counter()-st)*1000:8.1f} ms")

BA = bytearray(b'a' * n)
st = time.perf_counter()
for i in range(0, n, 2): BA[i] = 65
r2 = BA.decode()
print(f"bytearray, per-index write + decode {(time.perf_counter()-st)*1000:8.1f} ms")

BA2 = bytearray(b'a' * n)
st = time.perf_counter()
BA2[0::2] = b'A' * (n // 2)                 # C-level strided assignment, no Python loop
print(f"bytearray, strided slice assign     {(time.perf_counter()-st)*1000:8.1f} ms")
assert r1 == r2 == BA2.decode()
```

```
list[str], per-index write + join       32.9 ms
bytearray, per-index write + decode     30.9 ms
bytearray, strided slice assign          0.3 ms
```

**The takeaway.** Per-element writes cost the same either way — the Python loop dominates.
`bytearray` wins only when you can express the edit as a **slice assignment**, which the
interpreter hands to C. And it uses 8× less memory. In an interview, `list(s)` is the
idiomatic answer and is what LC 443 hands you anyway. In a memory-constrained or very large
setting, `bytearray` is the right call.

`bytes` is immutable like `str` but its elements are **ints**, which occasionally removes an
`ord`:

```python
import time, random, string
s = ''.join(random.choices(string.ascii_lowercase, k=2_000_000)); b = s.encode()
for label, f in [("sum(map(ord, s))       ", lambda: sum(map(ord, s))),
                 ("sum(b)  (already ints) ", lambda: sum(b)),
                 ("sum(ord(c) for c in s) ", lambda: sum(ord(c) for c in s))]:
    st = time.perf_counter(); f(); print(label, f"{(time.perf_counter()-st)*1000:7.1f} ms")
```

```
sum(map(ord, s))           29.0 ms
sum(b)  (already ints)      8.6 ms
sum(ord(c) for c in s)     60.0 ms
```

Note the third line: `map(ord, s)` is 2× the equivalent generator expression, because `map`
never enters the Python interpreter per element. **`map(f, seq)` beats `(f(x) for x in seq)`
whenever `f` is a C function.**

## 0.5 `ord` / `chr` and the 26-slot array

```python
assert ord('a') == 97 and ord('A') == 65 and ord('0') == 48
assert chr(97) == 'a'
assert ord('a') - ord('A') == 32            # case differs by exactly bit 5
assert ord('a') ^ 32 == ord('A')            # so 'a' ^ 32 flips case for ASCII letters
assert 'Z' < 'a'                            # uppercase sorts BEFORE lowercase
assert sorted("bAaB") == ['A', 'B', 'a', 'b']
assert "10" < "9"                           # lexicographic, not numeric
assert 'apple' < 'apples'                   # a proper prefix is always smaller
```

`ord(c) - 97` is the standard index for `'a'..'z'`. Three uses:

- **A frequency array.** `cnt = [0]*26` then `cnt[ord(c)-97] += 1`.
- **A hashable key.** `bytes(cnt)` (each count must be < 256) or `tuple(cnt)`.
- **A bitmask of "which letters appear".** `mask |= 1 << (ord(c)-97)` — see **26**. This is
  the right move for LC 318 *Maximum Product of Word Lengths* and LC 1178.

For mixed alphabets prefer `Counter`; for the fixed 26 lowercase letters the array is faster
and — crucially — **directly hashable after `bytes()`**, which a `Counter` is not:

```python
from collections import Counter
try:
    {Counter('aab'): 1}
except TypeError as e:
    print("Counter as a dict key ->", e)     # unhashable type: 'Counter'
```

## 0.6 `Counter` vs the 26-array vs the sorted key — measured, with the crossover

This is the trade that decides LC 49. Three candidate canonical keys for "these words are
anagrams":

```python
import time, random, string
from collections import Counter

print(f"{'len':>6} {'sorted-key':>11} {'Counter->tuple':>15} {'26-array':>10}")
for L in (8, 50, 500, 5000):
    ws = [''.join(random.choices(string.ascii_lowercase, k=L)) for _ in range(20_000)]

    st = time.perf_counter(); [''.join(sorted(w)) for w in ws]; a = (time.perf_counter()-st)*1000

    st = time.perf_counter(); [tuple(sorted(Counter(w).items())) for w in ws]; b = (time.perf_counter()-st)*1000

    st = time.perf_counter()
    for w in ws:
        c = [0]*26
        for ch in w: c[ord(ch)-97] += 1
        tuple(c)                       # tuple, not bytes: a count can exceed 255 here
    c_ = (time.perf_counter()-st)*1000

    print(f"{L:6d} {a:11.1f} {b:15.1f} {c_:10.1f}")
```

```
   len  sorted-key  Counter->tuple   26-array
     8         9.9            57.6       23.1
    50        76.7           168.0       99.0
   500      1097.5           447.4      914.3
  5000     12240.8          2954.8     8856.4
```

Read this carefully, because the naive complexity analysis gets it **backwards**:

- Asymptotically `sorted` is O(L log L) and counting is O(L), so counting "should" win.
- For short words (L ≤ ~50) **`''.join(sorted(w))` wins anyway** — by 5.8× over the `Counter`
  key and 2.3× over the 26-array at L = 8, still 2.2× and 1.3× at L = 50 — because `sorted`
  on a string is a pure C call with zero Python bytecode per character, while the counting
  loop executes ~4 bytecodes per character.
- The crossover is somewhere around **L ≈ 100–500**. Above it, the asymptotics take over.
- `Counter(w)` itself is fast — measured at 279 ms for 200 000 words of length 12, essentially
  identical to the manual `[0]*26` loop. **The expense is making it hashable**:
  `tuple(sorted(counter.items()))` costs ~1 590 ms of the 1 868 ms total. If you use a
  `Counter`, the sorting of its items is what you are paying for.

**Practical rule for interviews.** LC 49's constraint is `strs[i].length <= 100`. Use
`''.join(sorted(s))` — it is the shortest correct code and, at that length, also the fastest.
Say out loud: *"sorted key is O(L log L) per word; if words were long I'd switch to a
26-count tuple for O(L)."* That sentence is what the trade is for.

## 0.7 `str.translate` — the O(n) C-level character map

`str.maketrans` builds a dict from code point → replacement; `str.translate` applies it in a
single C loop. It is the fastest way to do anything per-character.

```python
import time, random, string
s = ''.join(random.choices(string.ascii_lowercase, k=2_000_000))
table = str.maketrans(string.ascii_lowercase, string.ascii_uppercase)
d = dict(zip(string.ascii_lowercase, string.ascii_uppercase))
for label, f in [("s.translate(table)       ", lambda: s.translate(table)),
                 ("''.join(d[c] for c in s) ", lambda: ''.join(d[c] for c in s)),
                 ("''.join(map(d.get, s))   ", lambda: ''.join(map(d.__getitem__, s))),
                 ("s.upper()                ", lambda: s.upper())]:
    st = time.perf_counter(); f(); print(label, f"{(time.perf_counter()-st)*1000:8.1f} ms")

s2 = ''.join(random.choices(string.ascii_letters + string.punctuation, k=2_000_000))
del_tbl = str.maketrans('', '', string.punctuation)      # third arg = delete these
P = set(string.punctuation)
import re
print()
for label, f in [("delete punctuation: translate ", lambda: s2.translate(del_tbl)),
                 ("delete punctuation: genexpr   ", lambda: ''.join(c for c in s2 if c not in P)),
                 ("delete punctuation: re.sub    ", lambda: re.sub(r'[^A-Za-z]', '', s2))]:
    st = time.perf_counter(); f(); print(label, f"{(time.perf_counter()-st)*1000:8.1f} ms")
```

```
s.translate(table)             2.3 ms
''.join(d[c] for c in s)      86.8 ms
''.join(map(d.get, s))        52.4 ms
s.upper()                      0.8 ms

delete punctuation: translate     10.6 ms
delete punctuation: genexpr       82.3 ms
delete punctuation: re.sub       109.1 ms
```

38× the generator, 23× `map`, 10× `re.sub`. Three places it earns its keep in this file:

- **LC 953** — `str.maketrans(alien_order, 'abc...z')` re-encodes the words into the standard
  alphabet, after which plain `sorted` answers the question (Pattern 15).
- **LC 205 / 890** — a candidate letter-relabelling is exactly a `translate` table.
- **Normalisation** — `s.translate(str.maketrans('', '', string.punctuation)).lower()` before a
  palindrome check (LC 125), instead of a filter comprehension.

`str.maketrans` accepts three forms: `maketrans(dict)`, `maketrans(from, to)` (equal lengths),
`maketrans(from, to, delete)`.

## 0.8 The built-ins that are secretly C loops

```python
import time
n = 2_000_000
s = 'ab' * (n // 2)

def py_count(s, ch):
    k = 0
    for c in s:
        if c == ch: k += 1
    return k

st = time.perf_counter(); r1 = s.count('a'); t1 = (time.perf_counter()-st)*1000
st = time.perf_counter(); r2 = py_count(s, 'a'); t2 = (time.perf_counter()-st)*1000
assert r1 == r2
print(f"s.count('a')          {t1:7.2f} ms")
print(f"hand-written loop     {t2:7.2f} ms   ({t2/t1:.0f}x slower)")
for label, f in [("s.find(20-char needle)", lambda: s.find('ba'*10)),
                 ("s.replace('ab','xy')  ", lambda: s.replace('ab','xy')),
                 ("s[::-1]               ", lambda: s[::-1]),
                 ("sorted(s)             ", lambda: sorted(s))]:
    st = time.perf_counter(); f(); print(f"{label} {(time.perf_counter()-st)*1000:7.2f} ms")
```

```
s.count('a')             1.60 ms
hand-written loop       52.50 ms   (33x slower)
s.find(20-char needle)   0.01 ms
s.replace('ab','xy')     9.33 ms
s[::-1]                  1.37 ms
sorted(s)               82.80 ms
```

`s.find` is not a naive scan. Since CPython 3.10 it uses **Crochemore–Perrin two-way**
matching for long needles (linear worst case, constant extra space) and a Bloom-filter-assisted
Boyer–Moore–Horspool for short ones. This is why "just call `s.find`" beats your hand-written
KMP by ~40× in wall time even though both are O(n+m) — and why Pattern 6 exists for the
*understanding*, not for the speed.

## 0.9 Semantics that bite

```python
# split
assert "a  b".split()      == ['a', 'b']        # no arg: split on RUNS of whitespace, strip ends
assert "a  b".split(' ')   == ['a', '', 'b']    # with an arg: every separator counts
assert "".split()          == []                # no arg on empty -> EMPTY LIST
assert "".split(' ')       == ['']              # with an arg on empty -> ONE empty string
assert "a-b-c".split('-', 1)  == ['a', 'b-c']
assert "a-b-c".rsplit('-', 1) == ['a-b', 'c']
assert "banana".partition('an') == ('b', 'an', 'ana')

# strip takes a SET of characters, not a prefix string  <- the classic trap
assert "xxabcxx".strip('x') == "abc"
assert "mississippi".strip('mip') == "ssiss"
assert "mississippi".removeprefix('mis') == "sissippi"     # 3.9+, what you probably meant

assert "abcabc".replace('a', 'X', 1) == "Xbcabc"
```

The `"".split()` vs `"".split(' ')` difference is a real LC 290 / 151 bug source: for
"reverse the words in a string", `s.split()` already handles multiple spaces and leading and
trailing spaces, and `s.split(' ')` does not.

**Identity is not equality.** Small strings and compile-time literals are interned; runtime
results are not. Never use `is` for string comparison.

```python
a = "hello"
b = "hello"
d = ''.join(['h', 'e', 'l', 'l', 'o'])
print("a is b:", a is b, "   d is a:", d is a, "   d == a:", d == a)
# a is b: True    d is a: False    d == a: True
```

## 0.10 f-strings and formatting

```python
n, w = 7, 4
assert f"{n}"            == "7"
assert f"{n:03d}"        == "007"          # zero-pad to width 3
assert f"{n:>{w}}"       == "   7"         # nested width
assert f"{'ab':<5}|"     == "ab   |"       # left-align in width 5  == 'ab'.ljust(5)
assert f"{3.14159:.2f}"  == "3.14"
assert f"{255:b} {255:o} {255:x} {255:X}"  == "11111111 377 ff FF"
assert f"{n=}"           == "n=7"          # 3.8+, debugging
assert "ab".ljust(5, '.') == "ab..."
assert "ab".rjust(5, '.') == "...ab"
assert "ab".center(6, '-') == "--ab--"
assert "7".zfill(3) == "007"
```

For LC 68 *Text Justification*, `str.ljust(width)` is exactly "pad the last line", and
`format(x, f'>{w}')` is the general form. For binary/hex conversions, `f"{x:b}"` beats
`bin(x)[2:]`.

---

# Part 1 — Canonical form

> This is the central string trick, and it generalises far beyond strings. **A problem says
> two things are "the same" under some equivalence. You do not compare them pairwise. You
> map each one to a canonical representative of its equivalence class, and then `==` and a
> hash table do all the work.**

## Pattern 1 — Canonical form: reduce both sides to a key

### 1. Intuition, no code

You are given a notion of sameness that is *not* literal equality: same letters in a
different order, same shape under relabelling, same value written differently. Comparing
every pair is O(n²) comparisons. Instead, pick a **function `key(x)` with the property**

> `key(a) == key(b)` **if and only if** `a` and `b` are equivalent.

Then equivalence testing costs one hash lookup, and grouping costs one pass.

The picture: the set of all strings is partitioned into equivalence classes. `key` picks one
distinguished element (or one derived tag) per class and sends every member of the class to
it. `"eat"`, `"tea"`, `"ate"` all land on `"aet"`. The bucket *is* the class.

The two directions of "if and only if" are separate obligations and beginners drop one:

- **Complete** (equivalent ⟹ `key(a) == key(b)`): the key must not depend on anything the
  equivalence is allowed to change, or one class gets split across several buckets. A key
  like `s[0]` fails here — `"eat"` and `"tea"` are anagrams with different first letters.
- **Sound** (`key(a) == key(b)` ⟹ equivalent): the key must not throw away so much that two
  different classes collide. `sum(ord(c) for c in s)` fails here — `"ad"` and `"bc"` both sum
  to 197 and are not anagrams.

Cheap keys almost always fail *soundness*; over-specific keys fail *completeness*. Check both
directions explicitly every time — that check is the correctness proof.

### 2. Recognition — how to spot it in an unseen problem

The pattern is legal when:

- the statement contains "**rearrangement of**", "**anagram**", "**permutation of the
  letters**", "**same characters**", "**equivalent under**", "**follows the same pattern**";
- the equivalence is an actual **equivalence relation** — reflexive, symmetric, transitive.
  (If it is not transitive, no canonical key can exist; you are looking at a graph problem.
  See the anti-example below.);
- you need to **group** or **count distinct classes**, not to find one specific pair.

**Where it looks applicable and is not: LC 839 *Similar String Groups*.** Two strings are
"similar" if they are equal or differ in exactly two positions (a single swap).
That relation is **not transitive**: `"abc"` and `"bac"` are similar, `"bac"` and `"bca"` are
similar, but `"abc"` and `"bca"` differ in three positions and are not. So "similar" does not
partition the input, there is no canonical key, and the problem is *connected components in a
graph* — union-find, file **22**. The tell is that the problem asks for *groups* of things
connected by a pairwise relation rather than *equal* under a derived value.

Same tell in LC 721 *Accounts Merge* (union-find, not keys) and LC 128 *Longest Consecutive
Sequence* (not an equivalence at all).

### 3. Minimal template, derived from the invariant

The invariant is: **at every point, `buckets[k]` holds exactly the items seen so far whose
canonical key is `k`.** Two consequences that write the code:

- The key must be **hashable**, so it must be a `str`, `tuple` or `bytes` — not a `list`, not
  a `Counter`, not a `dict`.
- The key must be computed from the item **alone**, with no reference to other items;
  otherwise the invariant cannot be maintained in one pass.

```python
from collections import defaultdict

def group_by_canonical(items, key):
    buckets = defaultdict(list)
    for x in items:
        buckets[key(x)].append(x)       # invariant: buckets[k] == {seen x : key(x) == k}
    return list(buckets.values())

assert sorted(map(sorted, group_by_canonical(["ab", "ba", "abc"], lambda s: ''.join(sorted(s))))) \
       == [['ab', 'ba'], ['abc']]
```

`defaultdict(list)` rather than `dict.setdefault` because it avoids constructing a throwaway
`[]` on every hit.

### 4. Worked example — LC 49 *Group Anagrams*

**a. Statement.** Given `strs`, group the anagrams together. Return the groups in any order.
Constraints: `1 <= len(strs) <= 10^4`, `0 <= len(strs[i]) <= 100`, lowercase English letters
only. Note `len(strs[i])` can be **0**.

**Thought process — what actually goes through your head, in order:**

1. *"Group the anagrams together."* The word **group** plus an equivalence ("is an anagram
   of") is the canonical-key signal before I have thought about anything else. I also notice
   `n ≤ 10^4` and `L ≤ 100`: n² = 10⁸ pairwise comparisons × L character comparisons each is
   far too slow, so the pairwise approach is dead on constraints alone.
2. **First idea: compare every pair with `sorted(a) == sorted(b)` and union them.** I reject
   it on two counts. Cost: O(n² · L log L) ≈ 10⁸ · 700 — hopeless. And *structurally* it is
   wasteful: I would sort each string ~n times. The moment I notice I am recomputing
   `sorted(a)` inside the inner loop, the fix is obvious — compute it once, outside.
3. **Second idea: `sorted(s)` once per string, used as a key.** The observation that makes it
   work: `sorted` is *the* canonical representative of an anagram class. Two words are
   anagrams **iff** their sorted forms are identical — sound and complete, because sorting is
   a function of the multiset of characters and nothing else.
4. **A wrong turn I want to name, because it is tempting.** I briefly consider a *cheaper*
   key: `sum(ord(c) for c in s)`, or `sum of primes indexed by letter`, or `hash(frozenset(s))`.
   The sum is unsound: `"ad"` → 97+100 = 197 and `"bc"` → 98+99 = 197, so it merges two
   different classes. The `frozenset` is unsound too: `"aab"` and `"abb"` both give
   `{'a','b'}`. The prime-product key *is* sound (unique factorisation) but overflows in C++
   and is slower than sorting in Python. **Cheap keys are where correctness dies.**
5. **The list-as-key trap.** `sorted(s)` returns a **list**, which is unhashable. So the key
   is `''.join(sorted(s))` or `tuple(sorted(s))`. I hit this error every time I write this
   from memory; noticing it before running is the difference between one submission and two.
6. **The pattern is visible.** Canonical key + `defaultdict(list)`. The remaining question is
   only *which* key, and that is the L ≤ 100 constraint answering §0.6's crossover in favour
   of the sorted key.

**b. Brute force.**

```python
def groupAnagrams_brute(strs):
    used = [False] * len(strs)
    out = []
    for i, s in enumerate(strs):
        if used[i]:
            continue
        g = [s]; used[i] = True
        for j in range(i + 1, len(strs)):
            if not used[j] and sorted(strs[j]) == sorted(s):
                g.append(strs[j]); used[j] = True
        out.append(g)
    return out

assert sorted(map(sorted, groupAnagrams_brute(["eat","tea","tan","ate","nat","bat"]))) \
       == [['ate','eat','tea'], ['bat'], ['nat','tan']]
```

O(n² · L log L) time — the double loop, with a sort inside. At n = 10⁴, L = 100 that is
~7 × 10¹⁰ character operations. Dead.

**c. The key observation that kills it.** `sorted(s)` does not depend on which other string
you are comparing to. Anything that does not depend on the inner loop variable belongs
outside the inner loop — and once it is outside, the inner loop's only job is equality
testing, which a hash table does in O(1).

**d. Derivation.** Anagram-ness is an equivalence relation (it is "equal multisets of
characters", and equality of multisets is an equivalence). Therefore a canonical form exists.
The sorted string is one: `sorted(a) == sorted(b)` ⟺ same multiset ⟺ anagrams. Map, bucket,
done.

**e. Dry run** on `["eat","tea","tan","ate","nat","bat"]`:

| step | word | `''.join(sorted(word))` | buckets after |
|---|---|---|---|
| 1 | `eat` | `aet` | `{aet: [eat]}` |
| 2 | `tea` | `aet` | `{aet: [eat, tea]}` |
| 3 | `tan` | `ant` | `{aet: [eat, tea], ant: [tan]}` |
| 4 | `ate` | `aet` | `{aet: [eat, tea, ate], ant: [tan]}` |
| 5 | `nat` | `ant` | `{aet: [eat, tea, ate], ant: [tan, nat]}` |
| 6 | `bat` | `abt` | `{aet: [...], ant: [...], abt: [bat]}` |

**f. Final code.**

```python
from collections import defaultdict

def groupAnagrams(strs):
    groups = defaultdict(list)
    for s in strs:
        groups[''.join(sorted(s))].append(s)      # key MUST be hashable -> join, not list
    return list(groups.values())

def groupAnagrams_count(strs):
    """O(n*L) variant: use when L is large (see §0.6 crossover, ~L>100)."""
    groups = defaultdict(list)
    for s in strs:
        cnt = [0] * 26
        for ch in s:
            cnt[ord(ch) - 97] += 1
        groups[bytes(cnt)].append(s)              # bytes() is hashable; counts must be < 256
    return list(groups.values())

def norm(gs):
    return sorted(tuple(sorted(g)) for g in gs)

assert norm(groupAnagrams(["eat","tea","tan","ate","nat","bat"])) \
       == norm([["eat","tea","ate"], ["tan","nat"], ["bat"]])
assert norm(groupAnagrams([""])) == [("",)]
assert norm(groupAnagrams(["a"])) == [("a",)]
assert norm(groupAnagrams(["eat","tea","tan","ate","nat","bat"])) \
       == norm(groupAnagrams_count(["eat","tea","tan","ate","nat","bat"]))
```

Both were cross-checked against `groupAnagrams_brute` on 300 random inputs over the alphabet
`{a,b,c}` with word lengths 0–4 — all agree.

**g. Complexity.**
- `groupAnagrams`: **O(n · L log L)** time — one sort of length L per word, n words; the
  dictionary work is O(L) per word for hashing the key. **O(n · L)** space — every input
  character is stored once in a key and once in the output.
- `groupAnagrams_count`: **O(n · L)** time — one array increment per character, plus O(26)
  to build the key; note the constant 26 is *added* per word, so for L ≪ 26 this variant is
  actually slower, which is exactly what §0.6 measured.

### 5. Correctness / invariant proof

Let `~` be "is an anagram of", i.e. `a ~ b` iff `a` and `b` have equal character multisets.

*`~` is an equivalence relation*: multiset equality is reflexive, symmetric and transitive.
Hence the input is partitioned into classes.

*`key(s) = ''.join(sorted(s))` is a complete invariant of `~`*:
- **Complete** (`a ~ b` ⟹ `key(a) == key(b)`): sorting is determined by the multiset alone —
  the sorted sequence is the unique non-decreasing arrangement of that multiset — so equal
  multisets give literally the same string.
- **Sound** (`key(a) == key(b)` ⟹ `a ~ b`): `key(a)` is a rearrangement of `a` and `key(b)` of
  `b`; if the two rearrangements are identical strings they have the same multiset, and
  rearrangement preserves multisets, so `a` and `b` have the same multiset.

Therefore the map `class ↦ key` is a bijection between equivalence classes and the set of keys
that occur, so the buckets of the dictionary are exactly the equivalence classes. The loop
invariant "`groups[k]` contains exactly the prefix elements with key `k`" is preserved by
each append, and holds vacuously at the start. ∎

The same proof template works for every canonical key in this file. Write out *sound* and
*complete* separately; one of the two is where the bug is.

### 6. Common mistakes, each with a concrete counterexample

**Mistake 1 — using an unhashable key.**
```python
strs = ["ab", "ba"]
try:
    d = {}
    for s in strs:
        d.setdefault(sorted(s), []).append(s)          # sorted() -> list
except TypeError as e:
    print("unhashable:", e)          # unhashable type: 'list'
```
Same for `Counter(s)` and `set(s)` is hashable-but-wrong (see mistake 3).

**Mistake 2 — a lossy "cheap" key.**
```python
def bad_key(s):
    return sum(ord(c) for c in s)
assert bad_key("ad") == bad_key("bc") == 197
# so "ad" and "bc" land in the same bucket, and they are not anagrams.
```
Input `["ad","bc"]` → the sum key produces `[["ad","bc"]]`; the right answer is
`[["ad"],["bc"]]`.

**Mistake 3 — a `set` key, which forgets multiplicity.**
```python
assert frozenset("aab") == frozenset("abb")
```
Input `["aab","abb"]` → one group; correct answer is two groups.

**Mistake 4 — `bytes(cnt)` when a count can exceed 255.** `bytes` requires every element in
`0..255`. With `L ≤ 100` this is safe. If a word could be 1000 characters of `'a'`,
`bytes([1000, 0, ...])` raises `ValueError: bytes must be in range(0, 256)` — use
`tuple(cnt)` instead.
```python
try:
    bytes([300] + [0]*25)
except ValueError as e:
    print("bytes range:", e)
```

**Mistake 5 — forgetting the empty string.** `len(strs[i])` may be 0. `''.join(sorted(""))`
is `""`, which is a perfectly good key, and `[""]` must return `[[""]]`. Code that does
`s[0]` anywhere crashes here.

### 7. Interview variations

| Twist | What changes |
|---|---|
| Unicode / arbitrary alphabet | the 26-array is out; use `tuple(sorted(Counter(s).items()))` or the sorted key |
| "Are these two strings anagrams?" (LC 242) | no grouping — just `Counter(s) == Counter(t)` after a length check; O(L) |
| Case-insensitive, ignore spaces | canonicalise first: `s.lower().replace(' ','')`, or one `translate` |
| Group by "same set of letters", multiplicity ignored | key becomes `frozenset(s)` — the very thing that was a bug above is now the spec |
| Group *numbers* whose digits are permutations | same pattern, key `''.join(sorted(str(x)))` |
| Group by "sorted after removing duplicates" | `''.join(sorted(set(s)))` |
| Stream of words, report the largest group so far | keep `max` alongside the dict; the invariant is unchanged |
| Memory-constrained: cannot hold all words | store `key -> count` only, or hash keys to 64 bits and accept a collision probability (Pattern 9) |
| LC 767 *Reorganize String*, LC 621 | not this pattern — greedy + heap on the counts (**09**) |

### 8. Practice — no solutions

*Entry ticket* — 242 Valid Anagram · 383 Ransom Note · 387 First Unique Character in a String
*Core* — 49 Group Anagrams · 249 Group Shifted Strings · 291 Word Pattern II · 893 Groups of
Special-Equivalent Strings · 966 Vowel Spellchecker
*Stretch* — 1002 Find Common Characters · 1657 Determine if Two Strings Are Close · 2273
Find Resultant Array After Removing Anagrams · 2514 Count Anagrams

---

## Pattern 2 — Structure-only canonical form (relabelling invariance)

### 1. Intuition, no code

Sometimes the equivalence is not "same characters in a different order" but "**same shape,
different letters**". `"egg"` and `"add"` are the same shape: *first letter, second letter,
second letter again*. `"paper"` and `"title"`: *A B C A D*.

The canonical form is the **shape itself**, with the actual letters thrown away. The standard
encoding: replace each character by **the index at which that character first appeared**.

```
   e g g          p a p e r
   0 1 1          0 1 0 3 4
   a d d          t i t l e
   0 1 1          0 1 0 3 4
```

Two strings are relabelling-equivalent **iff** these encodings are identical. The encoding is
canonical because it is invariant under any bijective renaming of the alphabet: renaming does
not change *where* a symbol first appears, nor which later positions repeat it.

The one thing to be careful about is what "relabelling" means. If the map must be a
**bijection** (LC 205, 290, 890 — "no two characters may map to the same character"), the
first-index encoding is exactly right. If the map is only required to be a **function**
(different letters may collapse together), it is not — and then no canonical form exists,
because the relation stops being symmetric.

### 2. Recognition

Legal when:

- the statement says "**replace every occurrence of a character with another character**",
  "**preserving the order**", "**no two characters may map to the same character**", or
  spells out "**bijection**"/"**one-to-one**";
- both sides have the same length (a bijective relabelling is length-preserving — check this
  first and return early);
- the units may be characters *or tokens* — LC 290 maps pattern letters to whole words, and
  the same encoder works because it only needs hashable items.

**Where it looks applicable and is not: LC 890 with a one-directional map.** If the problem
allowed `a → x` and `b → x` (a non-injective map), then `"ab"` would match pattern `"aa"` but
`"aa"` would not match pattern `"ab"` — the relation would not be symmetric, so it is not an
equivalence, so there is no canonical key and you must test each candidate against the
pattern directly. **Read the statement for the injectivity clause; it decides which algorithm
is correct.**

Another near miss: LC 249 *Group Shifted Strings* looks like relabelling but the allowed maps
are only the 26 **cyclic shifts**, not all bijections. The canonical key there is the tuple of
consecutive differences mod 26 — a different (smaller) invariant. Getting this wrong groups
`"abc"` with `"acb"`, which is not a shift of it.

### 3. Minimal template, derived from the invariant

The invariant: **`enc[i]` depends only on the pattern of repetitions in `s[:i+1]`, never on
the identity of the symbols.** So the encoder must (a) remember the first position of each
distinct symbol, and (b) emit only positions.

```python
def encode_first_index(seq):
    """Canonical form of `seq` under bijective relabelling of its symbols."""
    first = {}
    out = []
    for i, x in enumerate(seq):
        if x not in first:
            first[x] = i          # freeze the first sighting; never overwritten
        out.append(first[x])
    return tuple(out)             # tuple, so it is hashable

assert encode_first_index("egg")   == encode_first_index("add")   == (0, 1, 1)
assert encode_first_index("paper") == encode_first_index("title") == (0, 1, 0, 3, 4)
assert encode_first_index("foo")   != encode_first_index("bar")
assert encode_first_index(['dog', 'cat', 'cat', 'dog']) == (0, 1, 1, 0)   # works on tokens
```

Why `first[x] = i` and not a running counter `first[x] = len(first)`? Both are valid canonical
forms — `(0,1,1)` vs `(0,1,1)` here, but `"paper"` gives `(0,1,0,3,4)` with positions and
`(0,1,0,2,3)` with a counter. Either is sound and complete; the position version needs no
extra variable, the counter version produces smaller integers. Use whichever you can write
without hesitating.

The **two-map** formulation is the same statement in different clothes and is what you should
write when the problem is a yes/no question rather than a grouping question:

```python
def is_bijective_match(s, t):
    if len(s) != len(t):
        return False
    f, g = {}, {}                             # f: s->t,  g: t->s
    for a, b in zip(s, t):
        if f.setdefault(a, b) != b:           # a was already mapped elsewhere -> not a function
            return False
        if g.setdefault(b, a) != a:           # b already has a different preimage -> not injective
            return False
    return True

assert is_bijective_match("egg", "add")
assert not is_bijective_match("badc", "baba")
```

`setdefault(a, b)` inserts `b` if `a` is absent and, either way, returns the stored value —
so `f.setdefault(a,b) != b` is exactly "a is already mapped to something other than b".
**Both maps are required**: `g` is the injectivity check, and dropping it is the single most
common wrong answer on LC 205.

### 4. Worked example — LC 205 *Isomorphic Strings*

**a. Statement.** Given `s` and `t`, return whether they are isomorphic: there is a mapping
of characters of `s` to characters of `t` that turns `s` into `t`, where **all occurrences of
a character must be replaced by the same character** and **no two characters may map to the
same character** (a character may map to itself). Constraints: `1 <= len(s) <= 5*10^4`,
`len(t) == len(s)`, any ASCII.

**Thought process — what actually goes through your head, in order:**

1. I read *"all occurrences of a character must be replaced by the same character"* and
   immediately think **function**: the map is well-defined, so `s[i] == s[j]` ⟹
   `t[i] == t[j]`. That is a dictionary from `s`-chars to `t`-chars. I start writing it.
2. **First idea: one dictionary.** Walk the pair, `if m.setdefault(a,b) != b: return False`.
   I like it, it is four lines. Then I re-read the second clause: *"no two characters may map
   to the same character"*. That is the **injectivity** requirement and my one-map version
   does not test it at all. Concretely, on `s = "badc"`, `t = "baba"`, the one-map version
   builds `b→b, a→a, d→b, c→a` and returns `True`; but `d` and `b` both map to `b`, so the
   answer is `False`. Rejected — and I only found the bug by re-reading the statement, which
   is the lesson.
3. **Second idea: two dictionaries**, one each way. Now `d→b` fails because `g[b] == 'b' ≠ 'd'`.
   This is correct and O(n). Done, in an interview I'd stop here.
4. **The moment the pattern becomes visible.** The cue is that the *pair* `(s, t)` question is
   really a *single-string* question asked twice: "is `s` the same shape as `t`?". The shape
   is a property of one string alone, so I can compute a **canonical form per string** and
   compare. That reframing is what unlocks LC 890 (many words vs one pattern) and LC 290
   (tokens instead of characters), which the two-map version handles only by re-running the
   comparison for each candidate. Two maps: O(n) per *pair*. Canonical form: O(n) per
   *string*, then O(1) per comparison.
5. A wrong turn worth naming: I considered `len(set(s)) == len(set(t))` as a shortcut. It is
   necessary but not sufficient — `"ab"` and `"ba"` pass and are isomorphic, but `"aba"` and
   `"abb"` also both have 2 distinct letters and are **not** isomorphic. A counting check
   never captures *order*.

**b. Brute force.** Try every injective map from the alphabet of `s` to the alphabet of `t`:

```python
import itertools

def isIsomorphic_brute(s, t):
    if len(s) != len(t):
        return False
    A, B = sorted(set(s)), sorted(set(t))
    if len(A) != len(B):
        return False
    for perm in itertools.permutations(B):
        m = dict(zip(A, perm))
        if ''.join(m[c] for c in s) == t:
            return True
    return False

assert isIsomorphic_brute("egg", "add") and not isIsomorphic_brute("badc", "baba")
```

O(k! · n) where k is the alphabet size — 26! is not a number. Correct, and useful only as an
oracle (it is exactly what was used to validate the fast versions below).

**c. The key observation.** You never need to *search* for the map. The map is **forced**:
position 0 determines `s[0] → t[0]`, and every later position either agrees with what is
already forced or contradicts it. So one pass suffices.

**d. Derivation.** Say `s` and `t` are isomorphic via bijection `φ`. Then for every `i`,
`t[i] = φ(s[i])`. Since `φ` is injective, `s[i] == s[j]` ⟺ `t[i] == t[j]`. So the *pattern of
equalities among positions* is identical in the two strings. And that pattern is exactly what
`encode_first_index` records: `enc[i]` is the smallest `j` with `seq[j] == seq[i]`.
Conversely, if the equality patterns agree, define `φ(s[i]) = t[i]`; it is well-defined
(because `s[i]==s[j]` ⟹ `t[i]==t[j]`) and injective (because `t[i]==t[j]` ⟹ `s[i]==s[j]`).
So: **isomorphic ⟺ same first-index encoding.**

**e. Dry run** on `s = "paper"`, `t = "title"`:

| i | `s[i]` | `first_s` after | `enc_s` | `t[i]` | `first_t` after | `enc_t` |
|---|---|---|---|---|---|---|
| 0 | p | {p:0} | 0 | t | {t:0} | 0 |
| 1 | a | {p:0,a:1} | 0,1 | i | {t:0,i:1} | 0,1 |
| 2 | p | — | 0,1,0 | t | — | 0,1,0 |
| 3 | e | {…,e:3} | 0,1,0,3 | l | {…,l:3} | 0,1,0,3 |
| 4 | r | {…,r:4} | 0,1,0,3,4 | e | {…,e:4} | 0,1,0,3,4 |

Equal → `True`.

And the failing case `s = "badc"`, `t = "baba"`:

| i | `enc_s` | `enc_t` |
|---|---|---|
| 0 | 0 | 0 |
| 1 | 0,1 | 0,1 |
| 2 | 0,1,2 | 0,1,**0** |
| 3 | 0,1,2,3 | 0,1,0,**1** |

They differ at i = 2 → `False`. The one-map version misses this because it only ever checks
`s`-side collisions.

**f. Final code.**

```python
def encode_first_index(seq):
    first, out = {}, []
    for i, x in enumerate(seq):
        if x not in first:
            first[x] = i
        out.append(first[x])
    return tuple(out)

def isIsomorphic(s, t):                       # canonical-form version
    return len(s) == len(t) and encode_first_index(s) == encode_first_index(t)

def isIsomorphic_twomaps(s, t):               # two-map version
    if len(s) != len(t):
        return False
    f, g = {}, {}
    for a, b in zip(s, t):
        if f.setdefault(a, b) != b: return False
        if g.setdefault(b, a) != a: return False
    return True

assert isIsomorphic("egg", "add") is True
assert isIsomorphic("foo", "bar") is False
assert isIsomorphic("paper", "title") is True
assert isIsomorphic("badc", "baba") is False
assert isIsomorphic_twomaps("badc", "baba") is False
```

Both were fuzz-tested against `isIsomorphic_brute` on 4 000 random pairs (alphabets `abcd`/`wxyz`
and the overlapping alphabet `ab`, lengths 0–6) — all three agree everywhere.

**g. Complexity.** **O(n)** time for both — one pass, O(1) dict work per character.
**O(k)** extra space where k is the number of distinct characters (≤ 128 for ASCII, so O(1)
in practice); the canonical-form version additionally holds an n-tuple, so **O(n)** space,
which is the price of making the key reusable.

### 5. Correctness / invariant proof

Claim: `encode_first_index(s) == encode_first_index(t)` ⟺ `s` and `t` are related by a
bijection of symbols.

Write `E(s)[i] = min{ j : s[j] == s[i] }`.

(⟸) Let `φ` be a bijection with `t[i] = φ(s[i])` for all `i`. For any `i, j`:
`s[j] == s[i]` ⟹ `t[j] == t[i]` (φ is a function), and `t[j] == t[i]` ⟹ `s[j] == s[i]`
(φ is injective). So the sets `{ j : s[j]==s[i] }` and `{ j : t[j]==t[i] }` are equal, hence
their minima are equal, hence `E(s) == E(t)`.

(⟹) Suppose `E(s) == E(t)` (which forces `len(s) == len(t)`). Define `φ(s[i]) = t[i]`.
- *Well-defined*: if `s[i] == s[j]` then `E(s)[i] == E(s)[j]`, so `E(t)[i] == E(t)[j]`,
  so `t[i] == t[j]` (two positions with the same first-occurrence index in `t` hold the same
  character). So the definition does not depend on which occurrence we used.
- *Injective*: if `φ(s[i]) == φ(s[j])`, i.e. `t[i] == t[j]`, then `E(t)[i] == E(t)[j]`, so
  `E(s)[i] == E(s)[j]`, so `s[i] == s[j]`.
- *Maps `s` to `t`* by construction.
φ is defined on the alphabet of `s` and injective into the alphabet of `t`; extend it to a
full bijection if the problem demands one (possible whenever the alphabets are the same size,
which the injectivity argument gives on the used symbols). ∎

The one-map version proves only "well-defined", which is exactly the half that
`("badc","baba")` satisfies while failing injectivity — hence the counterexample.

### 6. Common mistakes, each with a concrete counterexample

**Mistake 1 — one map instead of two.**
```python
def isIsomorphic_onemap(s, t):
    m = {}
    for a, b in zip(s, t):
        if m.setdefault(a, b) != b:
            return False
    return True

assert isIsomorphic_onemap("badc", "baba") is True     # WRONG, should be False
assert isIsomorphic("badc", "baba") is False
```
Input `("badc","baba")` → returns `True`, correct answer `False`.

**Mistake 2 — `zip` silently truncating.** `zip("ab","abc")` stops after 2 pairs, so a
length-mismatch is never noticed. Both templates check `len(s) != len(t)` **first**; delete
that line and `isIsomorphic("ab","abc")` returns `True`.
```python
def missing_length_check(s, t):
    f, g = {}, {}
    for a, b in zip(s, t):
        if f.setdefault(a,b) != b or g.setdefault(b,a) != a: return False
    return True
assert missing_length_check("ab", "abc") is True       # WRONG
assert isIsomorphic("ab", "abc") is False
```

**Mistake 3 — LC 290: `pattern` and `words` of different lengths.**
```python
def wordPattern(pattern, s):
    words = s.split()
    if len(pattern) != len(words):
        return False
    return encode_first_index(pattern) == encode_first_index(words)

assert wordPattern("abba", "dog cat cat fish") is False
assert wordPattern("aaaa", "dog cat cat dog")  is False
assert wordPattern("abba", "dog dog dog dog")  is False
assert wordPattern("aaa",  "aa aa aa aa")      is False   # 3 vs 4 -> the length check catches it
assert wordPattern("abba", "dog cat cat dog")  is True
```
Without the length check, `wordPattern("aaa","aa aa aa aa")` returns `True` because `zip`
truncates. LeetCode has this exact test case.

**Mistake 4 — comparing counts instead of order.**
```python
def count_only(s, t):
    return len(set(s)) == len(set(t))
assert count_only("aba", "abb") is True        # WRONG
assert isIsomorphic("aba", "abb") is False
```

**Mistake 5 — assuming lowercase.** LC 205 says *any* ASCII, so `[0]*26` indexing by
`ord(c)-97` crashes (or silently corrupts) on `'A'`, `' '`, `'#'`. Use a dict, or size the
array 128.

### 7. Interview variations

| Twist | What changes |
|---|---|
| The map need not be injective (`a→x`, `b→x` allowed) | relation is not symmetric ⟹ no canonical form; test each pair directly with **one** map |
| LC 290 *Word Pattern* | tokens instead of characters — `encode_first_index` is unchanged; only `s.split()` is added |
| LC 291 *Word Pattern II* — no spaces, you must find the split | backtracking (**17**); the canonical form no longer applies because the tokenisation is unknown |
| LC 890 *Find and Replace Pattern* | compute the pattern's key once, filter the words by key equality — O(total length) |
| LC 249 *Group Shifted Strings* | the allowed maps are the 26 cyclic shifts only ⟹ key is `tuple((ord(b)-ord(a)) % 26 for a,b in zip(w, w[1:]))` |
| "Same shape ignoring case" | canonicalise with `.lower()` first |
| Numbers instead of characters | identical code; `encode_first_index` only needs hashables |
| Streaming, one character at a time | the two-map version works online; the canonical-form version does not (it needs the whole string) |

### 8. Practice — no solutions

*Entry ticket* — 205 Isomorphic Strings · 290 Word Pattern
*Core* — 890 Find and Replace Pattern · 249 Group Shifted Strings · 893 Groups of
Special-Equivalent Strings
*Stretch* — 291 Word Pattern II · 1153 String Transforms Into Another String · 1657
Determine if Two Strings Are Close

**LC 890 in full, since it is three lines once the key exists:**

```python
def findAndReplacePattern(words, pattern):
    key = encode_first_index(pattern)
    return [w for w in words if encode_first_index(w) == key]

assert findAndReplacePattern(["abc","deq","mee","aqq","dkd","ccc"], "abb") == ["mee","aqq"]
assert findAndReplacePattern(["a","b","c"], "a") == ["a","b","c"]
```
O(total input length) time — one linear encode per word.

---

# Part 2 — Palindromes

> Three attacks, in increasing power and increasing cost to write:
> **expand around centre** (O(n²), 6 lines, always the interview answer),
> **the interval DP table** (O(n²) time and space, but gives O(1) palindrome *lookups* for an
> outer DP), and **Manacher** (O(n), ~10 lines, needed only when n ≥ 10⁵).
> You should be able to write the first cold, derive the second, and reconstruct the third
> from the mirror idea.

## Pattern 3 — Expand around centre

### 1. Intuition, no code

A palindrome is symmetric about its middle. So instead of asking "which of the n²/2
substrings are palindromes", ask "**for each possible middle, how far does the symmetry
reach**". Each middle gives you a whole family of palindromes at once: if `s[l..r]` is a
palindrome and `s[l-1] == s[r+1]`, then `s[l-1..r+1]` is a longer palindrome with the *same*
middle. Growing outward from one centre is O(length) work for O(length) palindromes — that
is the saving.

**Deriving 2n−1 centres.** A palindrome's centre is the fixed point of its own reversal.
There are two shapes:
- **Odd length** `2k+1`: the centre is a *character*, at index `c`; the palindrome is
  `s[c-k .. c+k]`. There are `n` such centres, one per index.
- **Even length** `2k`: there is no middle character; the centre is the *gap* between indices
  `c` and `c+1`, and the palindrome is `s[c-k+1 .. c+k]`. There are `n-1` such gaps, one
  between each adjacent pair.

Total `n + (n-1) = 2n − 1`. Every palindromic substring has exactly one centre, and every
centre yields a nested chain of palindromes, so scanning all centres and expanding maximally
enumerates every palindromic substring exactly once.

```
   index    0 1 2 3
   string   a b b a
   centres  ^ ^ ^ ^ ^ ^ ^        7 = 2*4 - 1
            0 | 1 | 2 | 3        4 character-centres
              g   g   g          3 gap-centres
```

### 2. Recognition

Legal when:

- the object you want is a **contiguous substring** that must read the same backwards
  ("longest palindromic **substring**", "count palindromic **substrings**");
- `n` is small enough for O(n²): LeetCode's LC 5 caps `n` at 1000 and LC 647 at 1000, both
  deliberately sized for this method;
- you need the *actual* substring, not just a length — expansion gives you `l` and `r` for
  free.

**Where it looks applicable and is not:**
- **LC 516 *Longest Palindromic Subsequence*** — "subsequence", not "substring". A
  subsequence has no centre in the string; its characters are scattered. Centre expansion
  cannot see it. That is Pattern 4.
- **LC 131 *Palindrome Partitioning*** — you must enumerate *all* partitions, which is
  exponential; expansion only precomputes the palindrome test. Backtracking, file **17**.
- **LC 125 *Valid Palindrome*** — one string, one question. Two pointers, file **05**. Using
  centre expansion here is a category error.
- **LC 336 *Palindrome Pairs*** — pairs of words from a list; the structure is a trie /
  hash of reversed prefixes, file **19**.

### 3. Minimal template, derived from the invariant

The invariant during expansion is:

> **`s[l+1 .. r-1]` is a palindrome** (before the current comparison), and `l`, `r` are the
> next two positions to test.

Start conditions that satisfy it:
- odd centre `c`: `l = r = c`. Then `s[l+1..r-1] = s[c+1..c-1]` is the empty string —
  a palindrome. ✓
- even centre between `c` and `c+1`: `l = c, r = c+1`. Then `s[c+1..c]` is empty. ✓

Each step: if `l >= 0 and r < n and s[l] == s[r]`, then `s[l..r]` is a palindrome (a
palindrome with two equal characters glued on), so re-establish the invariant with
`l -= 1; r += 1`. Otherwise stop.

On exit the invariant says `s[l+1..r-1]` is the longest palindrome for this centre, so
**step back once**: `l, r = l+1, r-1`. This is where off-by-ones live, and the invariant is
what tells you the direction of the correction.

```python
def longestPalindrome(s):
    if not s:
        return ""
    best_l, best_r = 0, 0                        # inclusive bounds of the best so far
    for c in range(len(s)):
        for l, r in ((c, c), (c, c + 1)):        # the 2n-1 centres, two per index
            while l >= 0 and r < len(s) and s[l] == s[r]:
                l -= 1; r += 1                   # invariant: s[l+1..r-1] is a palindrome
            l, r = l + 1, r - 1                  # step back to the last valid pair
            if r - l > best_r - best_l:
                best_l, best_r = l, r
    return s[best_l:best_r + 1]

assert longestPalindrome("babad") in ("bab", "aba")
assert longestPalindrome("cbbd") == "bb"
assert longestPalindrome("a") == "a"
assert longestPalindrome("") == ""
assert longestPalindrome("ac") in ("a", "c")
```

Note `(c, c+1)` may start with `r == len(s)`; the `r < len(s)` guard makes that an immediate
non-expansion, after which `l, r = c+1, c` gives `r - l == -1`, a "length 0" candidate that
can never beat `best_r - best_l == 0`. **No special case needed** — the invariant already
covers the boundary, which is the sign the template is right.

### 4. Worked example — LC 5 *Longest Palindromic Substring*

**a. Statement.** Given `s`, return the longest palindromic substring. Constraints:
`1 <= len(s) <= 1000`, letters and digits.

**Thought process — what actually goes through your head, in order:**

1. `n ≤ 1000` is the first thing I read. n² = 10⁶, n² log n ≈ 10⁷, n³ = 10⁹. So **O(n²) is
   intended, O(n³) is not**. That single line rules out the naive triple loop before I have
   thought about palindromes at all.
2. **First idea: enumerate all substrings and test each.** `for i: for j: s[i:j+1] ==
   s[i:j+1][::-1]`. This is O(n²) substrings × O(n) to slice-and-reverse each = **O(n³)**,
   and worse, the slicing allocates. Rejected on the constraint. But it does tell me the
   answer's *shape*: I want to enumerate palindromes, not substrings.
3. **A wrong turn that many people take and I want to name: "longest common substring of `s`
   and `reverse(s)`".** It is seductive — a palindrome in `s` is also a substring of
   `reverse(s)`, so surely the longest common substring is the answer. It is **wrong**,
   because a common substring can be a palindrome's *lookalike* from a different part of the
   string. Concrete failure below; I check it before committing.
4. **Second idea: grow from the middle.** The observation is that palindromes are *nested*:
   the palindromes centred at a given point form a chain, each obtained from the previous by
   adding one character on each side. So if I know `s[l..r]` is a palindrome, testing
   `s[l-1..r+1]` costs **one** character comparison, not `r-l+3`. That converts O(n³) to
   O(n²).
5. **Where does the even/odd split come from?** I try `for c in range(n): l = r = c` and
   immediately fail on `"bb"` — no character centre reaches it. The fix is that a
   palindrome's centre may be a *gap*, so there are 2n−1 centres, not n. Deriving the count
   (n characters + n−1 gaps) is what stops me writing `range(2*n)` and indexing off the end.
6. **The cue that makes the pattern visible.** "Longest palindromic **substring**" +
   "n ≤ 1000". Substring ⟹ contiguity ⟹ a centre exists. n ≤ 1000 ⟹ O(n²) is allowed ⟹
   I do not need Manacher. If the constraint had said n ≤ 10⁵ I would go to Pattern 5, and
   I would say so out loud even while writing the O(n²).

**b. Brute force.**

```python
def longestPalindrome_brute(s):
    best = ""
    for i in range(len(s)):
        for j in range(i, len(s)):
            t = s[i:j + 1]
            if t == t[::-1] and len(t) > len(best):
                best = t
    return best

assert longestPalindrome_brute("babad") in ("bab", "aba")
```
**O(n³)** time — O(n²) substrings, and each `s[i:j+1]` slice plus its reversal plus the
comparison is O(j−i+1). **O(n)** space for the slices.

**c. The key observation that kills the brute force.** The palindrome test for `s[i..j]` and
for `s[i+1..j-1]` share all their work. Reorganise the enumeration so that shared work is
done once: fix the centre, extend outward, and every extension is **one** comparison.

**d. Derivation.** Every palindromic substring `s[l..r]` has a unique centre — index
`(l+r)//2` when `r−l` is even (odd length), the gap between `(l+r)//2` and `(l+r)//2 + 1`
when `r−l` is odd (even length). So enumerating (centre, radius) pairs enumerates
palindromic substrings without repetition. For a fixed centre, the set of radii that give a
palindrome is **downward-closed** (a palindrome's middle part is a palindrome), so the
maximal radius can be found by extending from 0 until failure — no need to test larger radii
after the first failure. That last sentence is the whole algorithm.

**e. Dry run** on `s = "babad"` (n = 5, so 9 centres):

| centre | start (l, r) | expansion steps | final (l, r) | substring | best |
|---|---|---|---|---|---|
| 0 (char) | (0,0) | `l=-1` stop | (0,0) | `b` | `b` |
| 0\|1 (gap) | (0,1) | `s[0]='b' ≠ s[1]='a'` stop | (1,0) | `` | `b` |
| 1 (char) | (1,1) | `s[0]='b' == s[2]='b'` → (0,2); then `l=-1` stop | (0,2) | `bab` | **`bab`** |
| 1\|2 | (1,2) | `a ≠ b` | (2,1) | `` | `bab` |
| 2 (char) | (2,2) | `s[1]='a' == s[3]='a'` → (1,3); `s[0]='b' ≠ s[4]='d'` stop | (1,3) | `aba` | `bab` (tie, not longer) |
| 2\|3 | (2,3) | `b ≠ a` | (3,2) | `` | `bab` |
| 3 (char) | (3,3) | `s[2]='b' ≠ s[4]='d'` | (3,3) | `a` | `bab` |
| 3\|4 | (3,4) | `a ≠ d` | (4,3) | `` | `bab` |
| 4 (char) | (4,4) | `r=5` stop | (4,4) | `d` | `bab` |

Answer `"bab"`. (`"aba"` is equally long; LeetCode accepts either.)

**f. Final code** — `longestPalindrome` above, plus the counting sibling:

```python
def countSubstrings(s):
    """LC 647 — number of palindromic substrings (positions counted, duplicates included)."""
    total = 0
    for c in range(len(s)):
        for l, r in ((c, c), (c, c + 1)):
            while l >= 0 and r < len(s) and s[l] == s[r]:
                l -= 1; r += 1
                total += 1                       # every successful step IS one palindrome
    return total

assert countSubstrings("abc") == 3
assert countSubstrings("aaa") == 6
assert countSubstrings("") == 0
```

The counting version needs no `best` bookkeeping at all: **each successful expansion
corresponds to exactly one palindromic substring** (the one that step just certified), so the
count of successful steps is the answer. This is the cleanest example of "the loop already
computes the thing you want; just count".

Both were cross-checked against the O(n³) brute force on 5 500 random strings (alphabets
`{a,b}` lengths 0–12, and `{a..e}` lengths 0–20) — all agree.

**g. Complexity.** **O(n²)** time — 2n−1 centres, each expanding at most n/2 times, and each
step is one character comparison. **O(1)** extra space — four integers; the returned slice is
output, not working memory. The worst case `s = "aaaa...a"` genuinely achieves n²/2 steps,
which is what makes Pattern 5 worth learning.

### 5. Correctness / invariant proof

**Loop invariant.** Before each test of the `while`, `s[l+1 .. r-1]` is a palindrome.

*Initialisation.* For `(l,r) = (c,c)`, `s[c+1..c-1]` is empty — a palindrome. For
`(l,r) = (c,c+1)`, `s[c+1..c]` is empty. ✓

*Maintenance.* If the guard passes then `l, r` are in range and `s[l] == s[r]`. A string
`x + P + x` with `P` a palindrome is a palindrome (its reverse is `x + reverse(P) + x =
x + P + x`). So `s[l..r]` is a palindrome, and after `l -= 1; r += 1` the invariant
`s[l+1..r-1]` is a palindrome holds again. ✓

*Termination.* Each iteration decreases `l`, and `l ≥ -1` bounds it, so the loop ends. On
exit the invariant gives: `s[l+1..r-1]` is a palindrome. It is *maximal* for this centre
because the loop stopped, meaning either an index went out of range (no larger palindrome can
exist) or `s[l] != s[r]` (any larger palindrome with this centre would need `s[l] == s[r]`,
since a palindrome's outermost characters must match).

**No palindrome is missed.** Let `s[a..b]` be any palindromic substring. Set
`c = (a+b)//2`. If `b−a` is even, the centre iteration `(c,c)` expands to at least radius
`(b−a)/2`, because every prefix-of-the-expansion comparison `s[c-k] == s[c+k]` for
`k ≤ (b−a)/2` holds (palindromes are symmetric about their centre) — so the loop cannot stop
early, and the reported palindrome for that centre is at least as long as `s[a..b]`.
Symmetrically for odd `b−a` with the gap centre `(c, c+1)`. Since `best` takes the maximum
over all centres, `best` is at least as long as every palindromic substring. And `best` is
itself always a palindrome by the invariant. Hence it is a longest one. ∎

For LC 647 the same argument gives a bijection: the successful expansion at centre `c` with
`k` steps certifies exactly the palindromes of radius `1..k` at that centre, each counted
once, and every palindromic substring has exactly one centre. So the total is exact.

### 6. Common mistakes, each with a concrete counterexample

**Mistake 1 — only odd centres.**
```python
def only_odd(s):
    bl, br = 0, 0
    for c in range(len(s)):
        l = r = c
        while l >= 0 and r < len(s) and s[l] == s[r]:
            l -= 1; r += 1
        l, r = l + 1, r - 1
        if r - l > br - bl: bl, br = l, r
    return s[bl:br + 1]

assert only_odd("cbbd") == "c"        # WRONG
assert longestPalindrome("cbbd") == "bb"
```
Input `"cbbd"` → returns `"c"`, correct answer `"bb"`.

**Mistake 2 — forgetting to step back after the loop.** Using `l, r` directly gives a
substring that is one character too long on each side (and can be out of range).
```python
def no_stepback(s):
    bl, br = 0, 0
    for c in range(len(s)):
        for l, r in ((c, c), (c, c + 1)):
            while l >= 0 and r < len(s) and s[l] == s[r]:
                l -= 1; r += 1
            if r - l > br - bl: bl, br = l, r     # missing l+1, r-1
    return s[bl:br + 1]

assert no_stepback("cbbd")  == "cbbd"    # WRONG: not a palindrome at all
assert longestPalindrome("cbbd") == "bb"
assert no_stepback("babad") == ""        # WRONG: negative index, empty slice
assert longestPalindrome("babad") in ("bab", "aba")
```
Input `"cbbd"` → returns `"cbbd"`, which is not a palindrome. Input `"babad"` → the un-stepped
`l` goes to −1 and `s[-1:4]` slices from the *end*, returning `""`. Both failures come from the
same missing line: the invariant says the palindrome is `s[l+1 .. r-1]`, not `s[l .. r]`.

A subtler variant — stepping back **one** side only — is worth seeing too, because the output
looks much more plausible:
```python
def step_back_one_side(s):
    best_l, best_r = 0, 0
    for c in range(len(s)):
        for l, r in ((c, c), (c, c + 1)):
            while l >= 0 and r < len(s) and s[l] == s[r]:
                l -= 1; r += 1
            l = l + 1                          # BUG: forgot r = r - 1
            if r - l > best_r - best_l:
                best_l, best_r = l, r
    return s[best_l:best_r + 1]

assert step_back_one_side("cbbd")  == "bbd"    # WRONG, one character too long
assert step_back_one_side("babad") == "baba"   # WRONG
assert step_back_one_side("ab")    == "ab"     # WRONG
```

**Mistake 3 — comparing lengths with `r - l + 1` in one place and `r - l` in another.** Both
work if used consistently (`r-l` is length−1), but mixing them silently prefers the wrong
candidate. Pick one; the template uses `r - l` everywhere.

**Mistake 4 — "longest common substring of `s` and `reverse(s)`".** This is the classic wrong
approach, and it is wrong even though the counterexample is not obvious:
```python
def longest_common_substring(a, b):
    prev = [0] * (len(b) + 1); best = ""
    for i in range(1, len(a) + 1):
        cur = [0] * (len(b) + 1)
        for j in range(1, len(b) + 1):
            if a[i-1] == b[j-1]:
                cur[j] = prev[j-1] + 1
                if cur[j] > len(best): best = a[i - cur[j]:i]
        prev = cur
    return best

s = "abacdfgdcaba"
lcs = longest_common_substring(s, s[::-1])
assert lcs == "abacd"                    # length 5, and NOT a palindrome
assert lcs != lcs[::-1]
assert longestPalindrome(s) == "aba"     # the true answer, length 3
```
Input `"abacdfgdcaba"` → the LCS method reports `"abacd"` (or, if you only return the length,
5); the correct answer is `"aba"`, length 3. The fix requires also checking that the two
occurrences are at mirrored positions, at which point you have written something more
complicated than centre expansion.

**Mistake 5 — slicing inside the expansion.** `while s[l:r+1] == s[l:r+1][::-1]` re-derives
what the invariant already knows, and reintroduces the O(n³).

### 7. Interview variations

| Twist | What changes |
|---|---|
| Count instead of longest (LC 647) | count successful expansions; no `best` needed |
| n up to 10⁵ | Manacher — Pattern 5 |
| Longest palindromic **subsequence** (LC 516) | no centre exists; interval DP — Pattern 4 |
| Minimum cuts into palindromes (LC 132) | expansion + a 1-D DP over cut counts — Pattern 4 |
| Longest palindrome you can **build** from the letters (LC 409) | not this pattern at all — count parities: `sum(c//2*2) + any odd` |
| Palindrome after deleting at most one char (LC 680) | two pointers with one branch — file **05** |
| Shortest palindrome by prepending (LC 214) | longest palindromic *prefix* — prefix function, Pattern 6 |
| Return all distinct palindromic substrings | expansion enumerates them; dedupe with a set (or use an Eertree for O(n)) |
| Palindromic substrings in a **stream** | Eertree (palindromic tree) — out of interview scope, worth knowing the name |

### 8. Practice — no solutions

*Entry ticket* — 125 Valid Palindrome · 344 Reverse String · 680 Valid Palindrome II ·
409 Longest Palindrome
*Core* — 5 Longest Palindromic Substring · 647 Palindromic Substrings · 131 Palindrome
Partitioning · 9 Palindrome Number
*Stretch* — 336 Palindrome Pairs · 1745 Palindrome Partitioning IV · 2472 Maximum Number of
Non-overlapping Palindrome Substrings

---

## Pattern 4 — The interval DP table (`dp[i][j]`, filled by increasing length)

### 1. Intuition, no code

Centre expansion answers "how far does this centre reach". It does **not** give you O(1)
random access to "is `s[i..j]` a palindrome" for arbitrary `i, j` — and that is exactly what
an *outer* DP needs when palindromicity is a sub-condition (minimum cuts, partition counts,
palindromic subsequences).

The table version stores the answer for every interval:

> `dp[i][j] = True` iff `s[i..j]` is a palindrome.

The recurrence is the same one-character-at-a-time symmetry, read as a rule instead of a loop:

> `dp[i][j] = (s[i] == s[j]) and (j - i < 2 or dp[i+1][j-1])`

The dependency is `(i, j) → (i+1, j-1)`: a **shorter** interval. So the fill order must be by
increasing length (or `i` descending with `j` ascending) — this is the defining feature of
*interval DP*, and getting the order wrong is the number-one bug.

For **subsequences** (LC 516) the recurrence is different, because a subsequence may skip
characters:

> `lps[i][j] = lps[i+1][j-1] + 2` if `s[i] == s[j]`, else `max(lps[i+1][j], lps[i][j-1])`

Note there is no palindromic-substring structure here at all — the two ends either both
participate or at least one is dropped. This is the same shape as LCS (`s` vs `reverse(s)`),
and in fact `lps(s) == LCS(s, reverse(s))` — a rare case where the reverse trick *is* valid,
because subsequences do not need contiguity or position matching.

### 2. Recognition

Legal when:

- palindromicity is a **sub-condition inside another optimisation** ("minimum cuts",
  "count the ways to partition", "longest such that…");
- the object is a **subsequence** rather than a substring (then only DP works);
- `n ≤ ~2000`, since the table is n² booleans (n = 5000 is 25 M cells — 200 MB as a Python
  list of lists of `bool` objects, so it will MLE; use the expansion form or bitsets).

**Where it looks applicable and is not:** LC 5 with `n ≤ 1000`. The table works, but costs
O(n²) *space* where expansion costs O(1). Interviewers notice. Use the table only when you
genuinely need repeated O(1) lookups.

Also: LC 132 *Palindrome Partitioning II* looks like it needs the full table, and the usual
solution builds it — but the expansion form (below) does the same job in O(1) extra space
beyond the `cut` array, and is shorter.

### 3. Minimal template, derived from the recurrence

The invariant: **when `dp[i][j]` is written, every entry it depends on is already final.**
`dp[i][j]` depends on `dp[i+1][j-1]`, whose length is `(j-i+1) - 2`. So iterate over lengths
2, 3, …, n — every dependency has length two less and was finished in an earlier round. The
base cases (length 1 and 2) have no dependency, which is why `j - i < 2` short-circuits.

```python
def palindrome_table(s):
    n = len(s)
    dp = [[False] * n for _ in range(n)]
    for i in range(n):
        dp[i][i] = True                                  # length 1
    for L in range(2, n + 1):                            # increasing length: dependencies first
        for i in range(n - L + 1):
            j = i + L - 1
            dp[i][j] = s[i] == s[j] and (L == 2 or dp[i + 1][j - 1])
    return dp

t = palindrome_table("aabaa")
assert t[0][1] and not t[0][2] and t[1][3] and t[0][4]
assert all(t[i][i] for i in range(5))
```

The equivalent loop order `for i in range(n-1, -1, -1): for j in range(i+1, n)` also works —
`dp[i+1][j-1]` has a **larger** first index, already computed in the previous outer round.
Use whichever you can justify out loud; both are derivations of the same dependency, and
neither is memorised.

### 4. Worked example — LC 132 *Palindrome Partitioning II*

**a. Statement.** Given `s`, partition it so that every part is a palindrome; return the
**minimum number of cuts** needed. Constraints: `1 <= len(s) <= 2000`, lowercase letters.

**Thought process — what actually goes through your head, in order:**

1. "Minimum number of cuts" + "every part must satisfy a predicate" is a **linear DP over
   prefixes**: `cut[i] = minimum cuts for s[:i]`. I write that line before anything else,
   because it fixes the state and everything after is about computing transitions.
2. **First idea: `cut[j] = 1 + min(cut[i] for i < j if s[i:j] is a palindrome)`,** testing
   each palindrome with a slice-and-reverse. That is O(n²) pairs × O(n) per test = **O(n³)**
   = 8 × 10⁹ for n = 2000. Rejected on constraints. The palindrome test is the bottleneck,
   not the DP.
3. **Second idea: precompute the palindrome table**, then the DP is O(n²) with O(1)
   transitions. That works: 4 × 10⁶ cells, fine. But now I am holding a 2000×2000 Python list
   of lists — 4 M `bool` references, ~32 MB plus list overhead. It passes, but it is heavy.
4. **A wrong turn worth naming: greedy.** "Always cut after the longest palindromic prefix."
   It is tempting and it is wrong. On `"aab"` greedy takes `"aa"`, leaving `"b"` → `aa|b`,
   1 cut, which is optimal. On `"cabab"` it takes `"c"`, then `"aba"`, then `"b"` → 2 cuts,
   also optimal. Greedy *usually* looks right, which is exactly what makes it dangerous. The
   smallest counterexample is **`"aaba"`**: greedy takes `"aa"`, then `"b"`, then `"a"` →
   `aa|b|a`, **2 cuts**, while `a|aba` is **1 cut**. There is no exchange argument available,
   because a longer first part can strand a worse remainder. **Minimum-cut problems over a
   predicate are DP, not greedy** — and the way to be sure is to fuzz the greedy against the
   DP, not to stare at it.
   
5. **The observation that removes the table.** The DP only ever asks "is `s[i..j]` a
   palindrome" for the specific pairs that the transition uses. Centre expansion *enumerates
   exactly those pairs*, one at a time, in O(n²) total. So I can fuse the enumeration into
   the DP: whenever expansion certifies that `s[l..r]` is a palindrome, relax
   `cut[r+1] = min(cut[r+1], cut[l] + 1)`. No table at all.
6. **The cue.** "Minimum cuts" ⟹ prefix DP. "Every part is a palindrome" ⟹ I need a
   palindrome oracle. "n ≤ 2000" ⟹ O(n²) is the budget, so the oracle must be O(1) amortised
   — either a table or a fused expansion.

**b. Brute force.**

```python
from functools import lru_cache

def minCut_brute(s):
    n = len(s)
    @lru_cache(None)
    def go(i):
        if i == n:
            return -1                       # -1 cuts for the empty suffix; k parts need k-1 cuts
        best = float('inf')
        for j in range(i, n):
            t = s[i:j + 1]
            if t == t[::-1]:
                best = min(best, 1 + go(j + 1))
        return best
    r = go(0); go.cache_clear(); return r

assert minCut_brute("aab") == 1 and minCut_brute("a") == 0 and minCut_brute("ab") == 1
```
**O(n³)** — n states, n transitions each, O(n) palindrome test per transition. The `-1` base
case is the trick that makes "cuts" rather than "parts" come out directly.

**c. The key observation.** Two things are being recomputed: the palindrome test (fix with a
table, or by fusing expansion) and nothing else — the DP itself is already only O(n²)
transitions. So the whole problem is "make the palindrome test O(1)".

**d. Derivation of the fused form.** Define `cut[k]` = minimum cuts for the prefix `s[:k]`,
with `cut[0] = -1` (an empty prefix is 0 parts, i.e. −1 cuts, so that adding one part costs
`cut[l] + 1` uniformly). If `s[l..r]` is a palindrome, then a partition of `s[:r+1]` can be
formed from any partition of `s[:l]` plus this one part, giving `cut[l] + 1` cuts. So

> `cut[r+1] = min over palindromic s[l..r] of (cut[l] + 1)`

Centre expansion visits every palindromic `(l, r)` exactly once, so running the relaxation
inside the expansion loop computes exactly this minimum. Initialise `cut[k] = k - 1`, which
is the always-available answer of cutting every character apart (k parts, k−1 cuts).

**Order of computation.** The relaxation reads `cut[l]` and writes `cut[r+1]` with `l ≤ r`.
`cut[l]` is final once every palindrome ending at index `l-1` has been processed; every such
palindrome has its centre at index ≤ `l-1` < `c`, and centres are processed in increasing
order. So when centre `c` runs, all `cut[l]` for `l ≤ c` are already final. ✓ (This is the
part people hand-wave; it is the reason the fused version is correct.)

**e. Dry run** on `s = "aab"` (n = 3). Initial `cut = [-1, 0, 1, 2]`.

| centre | expansions (palindromes found) | relaxation | `cut` after |
|---|---|---|---|
| c=0 char | `s[0..0]="a"` | `cut[1] = min(0, cut[0]+1 = 0)` | `[-1,0,1,2]` |
| c=0 gap (0,1) | `s[0..1]="aa"` ✓ then l=−1 stop | `cut[2] = min(1, cut[0]+1 = 0)` | `[-1,0,**0**,2]` |
| c=1 char | `s[1..1]="a"`; then `s[0]='a' == s[2]='b'`? no | `cut[2] = min(0, cut[1]+1 = 1)` → 0 | `[-1,0,0,2]` |
| c=1 gap (1,2) | `s[1]='a' ≠ s[2]='b'` | — | `[-1,0,0,2]` |
| c=2 char | `s[2..2]="b"` | `cut[3] = min(2, cut[2]+1 = 1)` | `[-1,0,0,**1**]` |
| c=2 gap (2,3) | `r=3` out of range | — | `[-1,0,0,1]` |

`cut[3] = 1`. Answer 1 (`"aa" | "b"`). ✓

**f. Final code.**

```python
def minCut(s):
    n = len(s)
    if n < 2:
        return 0
    cut = list(range(-1, n))              # cut[k] = min cuts for s[:k]; cut[0] = -1
    for c in range(n):
        for l, r in ((c, c), (c, c + 1)):
            while l >= 0 and r < n and s[l] == s[r]:
                if cut[l] + 1 < cut[r + 1]:
                    cut[r + 1] = cut[l] + 1
                l -= 1; r += 1
    return cut[n]

assert minCut("aab") == 1
assert minCut("a") == 0
assert minCut("ab") == 1
assert minCut("aabbaacc") == 1
assert minCut("cabababcbc") == 3
```

Cross-checked against `minCut_brute` on 900 random strings (`{a,b}` up to length 12 and
`{a,b,c}` up to length 14) — all agree.

And the table-based sibling, for when you also need the table for something else:

```python
def minCut_table(s):
    n = len(s)
    dp = [[False] * n for _ in range(n)]
    for i in range(n):
        dp[i][i] = True
    for L in range(2, n + 1):
        for i in range(n - L + 1):
            j = i + L - 1
            dp[i][j] = s[i] == s[j] and (L == 2 or dp[i + 1][j - 1])
    cut = list(range(-1, n))
    for j in range(n):
        for i in range(j + 1):
            if dp[i][j] and cut[i] + 1 < cut[j + 1]:
                cut[j + 1] = cut[i] + 1
    return cut[n]

assert minCut_table("aab") == 1 and minCut_table("aabbaacc") == 1
assert all(minCut_table(x) == minCut(x) for x in ["a","ab","aab","aabbaacc","cabababcbc","abcba"])
```

**g. Complexity.** Fused version: **O(n²)** time — 2n−1 centres × O(n) expansion, one O(1)
relaxation per successful expansion. **O(n)** space — the `cut` array only. Table version:
O(n²) time and **O(n²)** space, which is the whole reason to prefer the fused one.

### 5. Correctness / invariant proof

**Claim.** After the loop, `cut[k]` is the minimum number of cuts for `s[:k]`, for every `k`.

*Every value is achievable.* `cut[k]` is only ever set to `cut[l] + 1` for a palindromic
`s[l..k-1]`, and by induction `cut[l]` corresponds to a real partition of `s[:l]`; appending
the part `s[l..k-1]` gives a real partition of `s[:k]` with one more cut. The initialisation
`cut[k] = k-1` corresponds to the all-singletons partition. So `cut[k]` is always ≥ the true
minimum... i.e. never *under*-estimates.

*Every optimum is reached.* Take an optimal partition of `s[:k]` whose last part is
`s[l..k-1]` (a palindrome). By induction `cut[l]` equals the optimum for `s[:l]` — and it is
final before this relaxation runs, by the ordering argument in (d). Centre expansion visits
`(l, k-1)` because it visits **every** palindromic pair exactly once. So the relaxation
`cut[k] ← min(cut[k], cut[l]+1)` fires with the optimal `cut[l]`, giving `cut[k] ≤ opt`.
Combined with "never under-estimates", `cut[k] = opt`. ∎

The two halves are the standard DP obligation: *soundness* (never claims something
impossible) and *completeness* (never misses the optimum). Write both; skipping the second is
how greedy solutions get shipped.

### 6. Common mistakes, each with a concrete counterexample

**Mistake 1 — filling the table in the wrong order.**
```python
def bad_table(s):
    n = len(s)
    dp = [[False]*n for _ in range(n)]
    for i in range(n):                     # i ASCENDING -> dp[i+1][j-1] not yet computed
        for j in range(i, n):
            dp[i][j] = s[i] == s[j] and (j - i < 2 or dp[i+1][j-1])
    return dp

assert bad_table("aba")[0][2] is False     # WRONG: "aba" IS a palindrome
assert palindrome_table("aba")[0][2] is True
```
Input `"aba"`, query `dp[0][2]` → `False`; correct answer `True`, because `dp[1][1]` is read
before the `i = 1` round has run.

**Mistake 2 — `cut[0] = 0` instead of `-1`.** Then every answer is one too large.
```python
def off_by_one(s):
    n = len(s)
    cut = list(range(n + 1))               # BUG: cut[0] = 0, should be -1
    for c in range(n):
        for l, r in ((c,c),(c,c+1)):
            while l >= 0 and r < n and s[l] == s[r]:
                cut[r+1] = min(cut[r+1], cut[l] + 1)
                l -= 1; r += 1
    return cut[n]
assert off_by_one("a") == 1 and minCut("a") == 0          # WRONG by one
assert off_by_one("aab") == 2 and minCut("aab") == 1      # WRONG by one
assert off_by_one("aabbaacc") == 2 and minCut("aabbaacc") == 1
```

**Mistake 3 — greedy "longest palindromic prefix first".**
```python
def greedy_cuts(s):
    cuts, i = 0, 0
    while i < len(s):
        best = 1
        for j in range(len(s), i, -1):          # longest palindromic prefix of s[i:]
            t = s[i:j]
            if t == t[::-1]:
                best = j - i; break
        i += best
        cuts += 1
    return cuts - 1

assert greedy_cuts("aaba") == 2            # WRONG:  aa | b | a
assert minCut("aaba") == 1                 # right:  a | aba
```
Input `"aaba"` → greedy returns 2, correct answer 1. This is the **smallest** counterexample
over any alphabet — found by exhaustive search over all strings of length ≤ 12 on `{a,b}`,
not by staring at the code:
```python
import itertools
def first_disagreement(alphabet, maxlen):
    for L in range(1, maxlen + 1):
        for tup in itertools.product(alphabet, repeat=L):
            x = ''.join(tup)
            if greedy_cuts(x) != minCut(x):
                return x, greedy_cuts(x), minCut(x)
    return None

assert first_disagreement('ab', 8) == ('aaba', 2, 1)
```
**The lesson is the method:** when you suspect a greedy, fuzz it against the DP over a small
alphabet. Ten seconds of search beats ten minutes of intuition.

**Mistake 4 — using `float('inf')` in the `cut` array and forgetting a reachable base.** If
`cut` starts as all-infinity except `cut[0] = -1`, the code is still correct *because* every
single character is a palindrome, so every `cut[k]` gets relaxed. But if you also
"optimise" by skipping length-1 expansions, everything becomes infinite. Keep the
`list(range(-1, n))` initialisation: it is both a valid upper bound and a proof that the
answer is finite.

**Mistake 5 — the n² table at n = 5000.** LC 132 caps at 2000 for a reason; LC 1278
*Palindrome Partitioning III* and LC 1745 have smaller n but a *cost* table. Check the
constraint before choosing table vs fused.

### 7. Interview variations

| Twist | What changes |
|---|---|
| Count the partitions instead of minimising cuts | `ways[r+1] += ways[l]`, same expansion loop |
| Exactly k parts (LC 1278) | 2-D DP `dp[k][i]`, plus a *cost* table `changes[i][j]` |
| Longest palindromic **subsequence** (LC 516) | different recurrence (below); O(n²) time and space |
| Minimum insertions to make a palindrome (LC 1312) | `n - lps(s)`; the same table |
| Longest palindromic substring via the table | `dp[i][j]` plus tracking the best `(i, L)`; O(n²) space — worse than expansion |
| Split into 3 palindromic parts (LC 1745) | precompute the table, then two nested cut positions |
| Palindrome **subsequence** count (LC 730) | interval DP with inclusion–exclusion, mod 1e9+7 |

**LC 516 in full**, since it is the canonical subsequence recurrence:

```python
def longestPalindromeSubseq(s):
    n = len(s)
    if n == 0:
        return 0
    dp = [[0] * n for _ in range(n)]
    for i in range(n - 1, -1, -1):          # i descending: dp[i+1][*] is ready
        dp[i][i] = 1
        for j in range(i + 1, n):           # j ascending: dp[*][j-1] is ready
            if s[i] == s[j]:
                dp[i][j] = dp[i + 1][j - 1] + 2
            else:
                dp[i][j] = max(dp[i + 1][j], dp[i][j - 1])
    return dp[0][n - 1]

assert longestPalindromeSubseq("bbbab") == 4
assert longestPalindromeSubseq("cbbd") == 2
assert longestPalindromeSubseq("a") == 1
```
Verified against brute-force enumeration of all 2^L subsequences on 400 random strings of
length ≤ 11. **O(n²)** time (n²/2 cells, O(1) each) and **O(n²)** space, reducible to O(n)
with two rolling rows. The loop directions are *derived*: `dp[i][j]` reads `dp[i+1][…]`
(larger `i`) and `dp[i][j-1]` (smaller `j`), so `i` must descend and `j` must ascend.

### 8. Practice — no solutions

*Entry ticket* — 5 Longest Palindromic Substring · 647 Palindromic Substrings
*Core* — 516 Longest Palindromic Subsequence · 132 Palindrome Partitioning II · 1312 Minimum
Insertion Steps to Make a String Palindrome · 730 Count Different Palindromic Subsequences
*Stretch* — 1278 Palindrome Partitioning III · 1745 Palindrome Partitioning IV · 2472 Maximum
Number of Non-overlapping Palindrome Substrings · 1682 Longest Palindromic Subsequence II

---

## Pattern 5 — Manacher's algorithm (all palindromic radii in O(n))

### 1. Intuition, no code

Centre expansion is quadratic because **it forgets**. When it finishes centre `c` having
discovered a palindrome reaching out to index `r`, it throws that away and starts centre
`c+1` from scratch — even though everything inside `[2c−r, r]` is *known to be symmetric
about `c`*.

Manacher keeps it. The single idea:

> **Inside a known palindrome, the left half is a mirror image of the right half. So the
> palindromic radius at a position on the right is at least the radius at its mirror on the
> left — up to the point where the big palindrome ends.**

The picture. Suppose we know a palindrome centred at `c` spanning `[l, r]`. Take any
`i` with `c < i ≤ r`. Its mirror is `i' = 2c − i` (the reflection of `i` through `c`).

```
        l                 c                 r
        |=================|=================|
             [ i' ]                  [ i ]           i' = 2c - i
             <-p[i']->              <-p[i]->
```

Because `s[l..r]` is a palindrome, the character at `c−k` equals the character at `c+k` for
every `k`, so the whole neighbourhood of `i'` is mirrored onto the neighbourhood of `i` — **as
long as we stay inside `[l, r]`**. Therefore:

- If `p[i']` is small enough that the mirrored palindrome fits strictly inside — i.e.
  `p[i'] < r − i` — then `p[i] = p[i']` **exactly**. Not "at least": exactly, because if
  `p[i]` were larger, mirroring the extra characters back would make `p[i']` larger too, a
  contradiction.
- If `p[i']` would reach or pass the edge `r`, all we can *conclude* is `p[i] ≥ r − i`,
  because beyond `r` the mirror tells us nothing. So set `p[i] = r − i` and keep expanding by
  brute force from there.

Combining: `p[i] = min(p[2c − i], r − i)`, then expand. **Every brute-force expansion after
that initial value pushes `r` further right**, and `r` only ever increases and is bounded by
`n`, so the total number of brute-force steps across the whole run is at most `n`. That is
the O(n).

**Step 0 — kill the even/odd split.** Interleave a separator that occurs nowhere in `s`:

```
   s  =   a  b  b  a
   t  = # a # b # b # a #          len(t) = 2n+1, always odd
```

Every palindrome of `t` has odd length (its centre is a real character or a `#`, and the two
kinds strictly alternate, so a palindrome of `t` is symmetric about a single position). An
even-length palindrome of `s` corresponds to a `#`-centred palindrome of `t`; an odd-length
one to a character-centred palindrome. Two cases become one. This is trick 18 in the index
and is worth stealing for other problems.

**The beautiful part:** with `t` built this way, define `p[i]` as the palindromic **radius**
in `t` (number of characters on each side, excluding the centre). Then

> `p[i]` **is exactly the length of the corresponding palindrome in `s`.**

**Proof.** In `t`, even indices hold `#` and odd indices hold real characters
(`t[2j+1] = s[j]`). First: *a maximal palindrome of `t` always has `#` at both ends*. Suppose
its ends `t[i−p]` and `t[i+p]` were real characters. Both `i−p−1` and `i+p+1` are then in
range (`i−p ≥ 1` since index 0 is a `#`, and `i+p ≤ 2n−1` since index `2n` is a `#`), and both
hold `#`, so the palindrome extends — contradicting maximality. Hence `i − p` is **even**.

Now count the real characters in `t[i−p .. i+p]`: that is `2p+1` consecutive indices starting
at the even index `i−p`, so they alternate `even, odd, even, …, even`, giving `p+1` even
indices and exactly **`p` odd** ones. Odd indices are the real characters. So the palindrome
contains exactly `p` characters of `s` — the radius in `t` is the length in `s`. ∎

The first real character sits at `t`-index `i − p + 1`, which is `s`-index
`((i − p + 1) − 1) / 2 = (i − p) / 2`. Since `i − p` is even, **`start = (i - p[i]) // 2`**.

### 2. Recognition

Reach for Manacher when:

- you need **all** palindromic radii (not just the longest), e.g. to answer many queries, or
  to feed another DP;
- `n ≥ ~10⁵`, so O(n²) expansion is out — LC 5 with n ≤ 1000 does **not** need it, and saying
  "expansion is enough at this constraint, Manacher if n were 10⁵" is the right interview
  move;
- the problem is a palindrome *decomposition* (LC 1960 *Maximum Product of the Length of Two
  Palindromic Substrings*, LC 214 at large n).

**Where it looks applicable and is not:** any *subsequence* palindrome problem (LC 516, 1312).
Manacher is fundamentally about contiguous symmetry; a subsequence has none.

Honest assessment for interviews: **Manacher is almost never required.** It is here because
(a) knowing it makes centre expansion obvious rather than magical, and (b) the mirror-transfer
argument is the same argument as KMP's and Z's, so learning it three times in three costumes
is how it sticks.

### 3. Minimal template, derived from the invariant

**Invariants**, maintained for the whole loop:

- `p[j]` is final and correct for every `j < i`.
- `[c − p[c], c + p[c]] = [.., r]` is the palindrome, among all found so far, whose **right
  edge `r` is furthest right**; `c` is its centre.

Now derive each line.

1. *Seed.* If `i ≥ r`, the mirror tells us nothing (we are outside every known palindrome),
   so seed `p[i] = 0`. If `i < r`, seed `p[i] = min(p[2c − i], r − i)` by the argument above.
   Writing `p[i] = 0` first and then overwriting when `i < r` merges both.
2. *Expand.* `while` the characters one step beyond the current radius exist and match,
   increase the radius. The guard must check **both** ends (`i - p[i] - 1 >= 0` and
   `i + p[i] + 1 < n`), because `t` has no sentinel at its ends.
3. *Update.* If `i + p[i] > r`, this palindrome reaches further right than any before, so it
   becomes the new `(c, r)`. Strictly greater, not `>=` — updating on ties is harmless but
   pointless.

```python
def manacher(s):
    """p[i] = palindromic radius at position i of t = '#'+'#'.join(s)+'#'.
    p[i] is exactly the length of the corresponding palindrome in s,
    which starts at index (i - p[i]) // 2 of s."""
    t = '#' + '#'.join(s) + '#'
    n = len(t)
    p = [0] * n
    c = r = 0                                     # centre / right edge of the rightmost palindrome
    for i in range(n):
        if i < r:
            p[i] = min(r - i, p[2 * c - i])       # mirror, clipped to the known window
        while (i - p[i] - 1 >= 0 and i + p[i] + 1 < n
               and t[i - p[i] - 1] == t[i + p[i] + 1]):
            p[i] += 1                             # brute force beyond what the mirror guaranteed
        if i + p[i] > r:
            c, r = i, i + p[i]                    # this one reaches furthest right
    return p, t

# p[i] really is the palindrome length in s, and (i-p[i])//2 really is its start
def _check(s):
    p, t = manacher(s)
    for i, rad in enumerate(p):
        start = (i - rad) // 2
        sub = s[start:start + rad]
        assert sub == sub[::-1], (s, i, sub)
        assert len(sub) == rad
    return True

for s in ["", "a", "aa", "aba", "abba", "abacdfgdcaba", "aaaa", "abcde"]:
    assert _check(s)
assert manacher("aba")[0] == [0, 1, 0, 3, 0, 1, 0]
assert manacher("abba")[0] == [0, 1, 0, 1, 4, 1, 0, 1, 0]
```

Read `manacher("aba")[0] == [0,1,0,3,0,1,0]`: `t = "#a#b#a#"`, and the entry `3` at index 3
(the `b`) says the palindrome in `s` has length 3 and starts at `(3−3)//2 = 0` → `"aba"`. ✓

**Two consumers:**

```python
def longestPalindrome_manacher(s):
    if not s:
        return ""
    p, _ = manacher(s)
    k = max(range(len(p)), key=lambda i: p[i])
    start = (k - p[k]) // 2
    return s[start:start + p[k]]

def countSubstrings_manacher(s):
    """LC 647 in O(n): a palindrome of length L in s contributes ceil(L/2) palindromic
    substrings sharing that centre (lengths L, L-2, L-4, ... down to 1 or 2)."""
    p, _ = manacher(s)
    return sum((v + 1) // 2 for v in p)

assert longestPalindrome_manacher("babad") in ("bab", "aba")
assert longestPalindrome_manacher("cbbd") == "bb"
assert longestPalindrome_manacher("") == ""
assert countSubstrings_manacher("aaa") == 6
assert countSubstrings_manacher("abc") == 3
```

The `(v + 1) // 2` in the counter is worth a sentence: at centre `i`, the palindromes are
nested with lengths `p[i], p[i]−2, p[i]−4, …`, all of the same parity, down to 1 (odd) or 2
(even). The number of terms is `ceil(p[i]/2) = (p[i]+1)//2`. Since every palindromic
substring of `s` has exactly one centre in `t`, summing over `i` counts each exactly once.

### 4. Worked example — LC 5 *Longest Palindromic Substring*, at n = 10⁵

**a. Statement.** Same as Pattern 3, but suppose the constraint is `n ≤ 10^5` (this is the
LC 1960 / competitive-programming setting).

**Thought process — what actually goes through your head, in order:**

1. n = 10⁵ makes n² = 10¹⁰. Centre expansion is dead **only in the worst case** — and the
   worst case is `"aaaa…a"`, which is a legal input, so it is dead.
2. **First idea: suffix automaton / suffix array + LCP.** It solves it (longest palindrome =
   longest common extension queries), but it is 60 lines and I will not get it right under
   pressure. Rejected for cost, not correctness.
3. **Second idea: binary search on the answer length + hashing.** "Is there a palindrome of
   length ≥ L?" — but this predicate is **not monotone in the way I need per centre**… it *is*
   monotone globally (if a palindrome of length L exists, one of length L−2 exists), so binary
   search works if I can test "exists a palindrome of length exactly L" in O(n). With a
   forward and a backward rolling hash I can test each centre in O(1), so this is
   O(n log n) and genuinely a reasonable answer. I keep it in my back pocket because it
   generalises (Pattern 9). But the parity split (L and L−1 must be searched separately) makes
   it fiddly.
4. **The observation that gives O(n).** Go back to what expansion wastes. After processing
   centre `c` I know that everything in `[l, r]` is symmetric about `c`. When I move to
   `i ∈ (c, r]`, the answer at `i`'s mirror `2c − i` is already computed and **transfers**.
   The only work left is beyond `r`. And work beyond `r` moves `r` — so it can happen at most
   `n` times in total.
5. **The cue.** "I am recomputing something the previous iteration already proved." That
   sentence is the trigger for *every* amortised string algorithm in this file: Manacher, KMP,
   Z. If you notice it, you can rederive all three.
6. A wrong turn in the implementation, every single time: writing `p[i] = p[2*c - i]` without
   the `min(r - i, …)` clip. It is right whenever the mirrored palindrome fits inside, and
   silently wrong when it pokes out of the left edge. The failing input is in §6.

**b. Brute force.** Pattern 3's `longestPalindrome` — O(n²).

**c. The key observation.** Stated in step 4: the mirror transfers, and everything not
transferred pushes `r`.

**d. Derivation.** Formalise the mirror claim. Let `P = t[l..r]` be a palindrome centred at
`c`, and let `c < i ≤ r`, `i' = 2c − i`.

- Let `k = min(p[i'], r − i)`. Claim: `t[i−k .. i+k]` is a palindrome.
  Proof: for `1 ≤ d ≤ k`, both `i−d` and `i+d` lie in `[l, r]` (because `i + k ≤ r` and
  `i − k ≥ 2c − r = l` — check: `i − k ≥ i − (r−i)`… since `k ≤ r − i`, `i − k ≥ 2i − r ≥ l`
  as `i > c` gives `2i − r > 2c − r = l`). Since `P` is a palindrome about `c`, reflecting
  through `c` maps `i±d` to `i'∓d` and preserves characters. And `t[i'−d] == t[i'+d]` because
  `d ≤ k ≤ p[i']`. Therefore `t[i−d] == t[i+d]`. ∎
- Claim: if `p[i'] < r − i` then `p[i] = p[i']` exactly.
  Proof: `≥` from the previous claim. For `≤`: suppose `p[i] > p[i']`. Then
  `t[i − p[i'] − 1] == t[i + p[i'] + 1]`, and both indices are still within `[l, r]` (since
  `p[i'] + 1 ≤ r − i`). Reflecting through `c` gives `t[i' + p[i'] + 1] == t[i' − p[i'] − 1]`,
  which says `p[i'] ≥ p[i'] + 1`. Contradiction. ∎

So the seed is correct, and expansion beyond it is only needed when `p[i']` was clipped by
`r − i`, i.e. when the expansion immediately pushes past `r`.

**e. Dry run** on `s = "aba"`, `t = "#a#b#a#"` (n = 7):

| i | `t[i]` | `i < r`? | seed `p[i]` | expansions | final `p[i]` | new `(c, r)` |
|---|---|---|---|---|---|---|
| 0 | `#` | 0 < 0 no | 0 | `i−1 = −1` stop | 0 | `i+p = 0 > r = 0`? no → `(0,0)` |
| 1 | `a` | 1 < 0 no | 0 | `t[0]='#' == t[2]='#'` → 1; `t[−1]` stop | 1 | `1+1 = 2 > 0` → `(1,2)` |
| 2 | `#` | 2 < 2 no | 0 | `t[1]='a' ≠ t[3]='b'` | 0 | `2 > 2`? no |
| 3 | `b` | 3 < 2 no | 0 | `#==#` →1; `a==a` →2; `#==#` →3; `t[−1]` stop | 3 | `3+3 = 6 > 2` → `(3,6)` |
| 4 | `#` | 4 < 6 yes | `min(6−4, p[2]) = min(2,0) = 0` | `t[3]='b' ≠ t[5]='a'` | 0 | `4 > 6`? no |
| 5 | `a` | 5 < 6 yes | `min(6−5, p[1]) = min(1,1) = 1` | `t[3]='b' ≠ t[7]` out of range | 1 | `6 > 6`? no |
| 6 | `#` | 6 < 6 no | 0 | `t[7]` out of range | 0 | no |

`p = [0,1,0,3,0,1,0]`; max is 3 at `i = 3`; start `= (3−3)//2 = 0`; answer `s[0:3] = "aba"`. ✓

Notice rows 4 and 5: **both were answered by the mirror with zero character comparisons.**
That is where the time goes.

**f. Final code** — `manacher` + `longestPalindrome_manacher` above.

Verification actually performed: `manacher` was compared against an O(n²) brute-force radius
computation on 4 000 random strings over `{a,b}` (lengths 0–12) and 1 500 over `{a..e}`
(lengths 0–20) — the full `p` arrays match everywhere. `longestPalindrome_manacher` and
`countSubstrings_manacher` were compared against the O(n³) brute force on the same corpus.

**g. Complexity.**
- **Time O(n).** The `for` runs `2n+1` times. The `while` body executes only when it
  increases `p[i]` beyond its seed, and each such increase makes `i + p[i]` exceed the current
  `r`, so `r` strictly increases on the very next `if`. `r` starts at 0, never decreases, and
  is bounded by `2n+1`. Hence the total number of `while` iterations across the entire run is
  ≤ `2n+1`. Everything else is O(1) per index.
- **Space O(n)** — the arrays `p` and `t`, each of length `2n+1`.

Measured, on the adversarial input `s = 'a'*n`:

```
   n=  2000  expand     176.3 ms   manacher      1.8 ms   ratio    97x
   n=  5000  expand    1092.9 ms   manacher      4.5 ms   ratio   245x
   n= 10000  expand    4157.5 ms   manacher      9.2 ms   ratio   453x
   n= 20000  expand   16659.7 ms   manacher     18.1 ms   ratio   920x
```

And on random text over 26 letters, where long palindromes are rare:

```
   n= 10000  expand       4.8 ms   manacher      6.7 ms   ratio  0.72x
   n= 50000  expand      23.8 ms   manacher     34.9 ms   ratio  0.68x
```

**Manacher is ~40% slower on typical input** — it does more bookkeeping per position and
builds a 2n+1 string. It only wins when the input is palindrome-dense. That is the honest
reason it stays out of most interview answers.

Empirical confirmation of the amortisation bound (successful `while` iterations vs `|t|`):

```
   |t|= 6001   'a'*3000     -> 5999 expansion steps
   |t|= 6001   random ab    -> 5998
   |t|= 6001   random a-z   -> 3218
   |t|= 6001   x + rev(x)   -> 5998
```

Always below `|t|`, exactly as the argument predicts.

### 5. Correctness / invariant proof

**Invariant.** At the top of iteration `i`: (a) `p[j]` is correct for all `j < i`; (b) among
all palindromes of `t` centred at some `j < i`, the one with the largest right endpoint is
centred at `c` and ends at `r`.

*Initialisation.* `i = 0`: (a) vacuous; (b) `c = r = 0` describes the empty prefix.

*Maintenance.* The seed is correct by the two claims proved in (d): if `i ≥ r` we seed 0,
which is a valid lower bound; if `i < r` we seed `min(p[2c−i], r−i)`, which the first claim
shows is a valid lower bound (a palindrome of that radius genuinely exists at `i`). The
`while` then extends maximally by direct comparison, so on exit `p[i]` is the true maximal
radius — direct comparison can never overshoot, and it cannot stop early because it stops
only on a mismatch or a boundary. So (a) holds for `i+1`. The `if` updates `(c, r)` exactly
when the new palindrome's right end exceeds `r`, preserving (b). ∎

*Why the seed cannot overshoot.* This is the half people skip. If `p[i']` ≥ `r − i` we clip to
`r − i`, and `t[i − (r−i) .. r]` is inside `[l, r]` and mirrors a genuine palindrome at `i'`,
so it is genuinely a palindrome. If `p[i'] < r − i` the mirrored palindrome fits strictly
inside `[l, r]`, so it transfers exactly. In neither case do we claim more than is proved.
Overshooting would be fatal — the `while` only ever *increases* `p[i]`, so a too-large seed is
never corrected.

### 6. Common mistakes, each with a concrete counterexample

**Mistake 1 — dropping the `min(r - i, ...)` clip.**
```python
def manacher_noclip(s):
    t = '#' + '#'.join(s) + '#'
    n = len(t); p = [0]*n; c = r = 0
    for i in range(n):
        if i < r:
            p[i] = p[2*c - i]                      # BUG: no clip to r - i
        while (i-p[i]-1 >= 0 and i+p[i]+1 < n and t[i-p[i]-1] == t[i+p[i]+1]):
            p[i] += 1
        if i + p[i] > r:
            c, r = i, i + p[i]
    return p

def brute_p(s):
    t = '#' + '#'.join(s) + '#'
    n = len(t); p = [0]*n
    for i in range(n):
        k = 0
        while i-k-1 >= 0 and i+k+1 < n and t[i-k-1] == t[i+k+1]:
            k += 1
        p[i] = k
    return p

assert manacher_noclip("abab") == [0, 1, 0, 3, 0, 3, 0, 3, 0]     # WRONG at the last centre
assert brute_p("abab")         == [0, 1, 0, 3, 0, 3, 0, 1, 0]
assert manacher("abab")[0]     == [0, 1, 0, 3, 0, 3, 0, 1, 0]     # the clipped version is right
```
Input `"abab"` → the buggy version claims `p[7] = 3`, i.e. a palindrome of length 3 starting
at `s`-index `(7−3)//2 = 2` — that is `s[2:5] = "ab"`, only two characters and not a
palindrome. The true value is 1. `"abab"` is the smallest counterexample over `{a,b}` (found
by exhaustive search over all lengths ≤ 9). The clip is exactly what stops the mirror from
asserting symmetry it has never verified: at `i = 7` the mirror is `i' = 2c − i = 5` with
`p[5] = 3`, but the known palindrome only extends to `r = 8`, so at most `r − i = 1` can be
transferred.

**Mistake 2 — one-sided boundary guard.** `while t[i-p[i]-1] == t[i+p[i]+1]` with only
`i+p[i]+1 < n` checked: `t[-1]` is a *valid Python index* (the last character), so the loop
silently wraps around instead of raising. Both guards are mandatory. A common alternative is
to build `t` with distinct sentinels at both ends (`'^' + ... + '$'`), which removes the
guards entirely — that is why you see that variant in competitive code.

**Mistake 3 — `>=` instead of `>` in `if i + p[i] > r`.** Harmless (it re-centres on a
palindrome with the same right edge), but it makes the amortisation argument false as
written, since `r` no longer strictly increases. Keep `>`.

**Mistake 4 — confusing the radius with the count, in LC 647.** `p[i]` is already the
*length* in `s`, so `sum(p)` overcounts badly: it counts each palindrome once per unit of
length instead of once per nested sub-palindrome.
```python
def count_wrong(s):
    p, _ = manacher(s)
    return sum(p)                                # BUG: should be sum((v+1)//2)

assert count_wrong("aaa") == 9                   # WRONG
assert countSubstrings_manacher("aaa") == 6      # a,a,a,aa,aa,aaa
assert count_wrong("abba") == 8                  # WRONG
assert countSubstrings_manacher("abba") == 6     # a,b,b,a,bb,abba
```
Input `"aaa"` → `sum(p)` gives 9, correct answer 6. The centre with `p = 3` contributes
palindromes of length 3 and 1 — two of them, `(3+1)//2 = 2` — not three.

**Mistake 5 — using a separator that occurs in `s`.** If `s` may contain `'#'`, the
interleaving breaks: `"#"` in `s` becomes indistinguishable from a separator. Use a character
outside the input alphabet (`'\x00'`), or the two-array odd/even variant that avoids the
transform entirely.

### 7. Interview variations

| Twist | What changes |
|---|---|
| Count palindromic substrings (LC 647) in O(n) | `sum((p[i]+1)//2)` |
| Longest palindromic **prefix** / **suffix** | `p[i]` with `i - p[i] == 0` (resp. `i + p[i] == len(t)-1`) |
| Shortest palindrome by prepending (LC 214) | longest palindromic prefix — Manacher works, but the prefix function is shorter |
| Split into two non-overlapping palindromes, maximise the product (LC 1960) | Manacher + prefix/suffix maxima arrays |
| Palindromic radii without the `#` transform | two arrays `d1` (odd) and `d2` (even), same mirror argument, twice the code |
| Longest palindrome with at most k mismatches | Manacher does not apply; use hashing + binary search on "longest common extension" |
| Queries "is `s[l..r]` a palindrome?" | hashing (forward + backward) answers each in O(1); Manacher answers only *maximal* ones |

### 8. Practice — no solutions

*Entry ticket* — 5 Longest Palindromic Substring · 647 Palindromic Substrings
*Core* — 214 Shortest Palindrome · 1400 Construct K Palindrome Strings
*Stretch* — 1960 Maximum Product of the Length of Two Palindromic Substrings · 1745 Palindrome
Partitioning IV · 336 Palindrome Pairs

---

# Part 3 — Substring search and periodicity

> Four tools, and they are **not** interchangeable:
> **KMP / prefix function** answers "what is the longest proper prefix of `s[:i+1]` that is
> also a suffix of it" — the natural quantity for *periodicity* and for resuming a match.
> **Z** answers "how far does `s` match itself starting at `i`" — the natural quantity for
> *matching from a position*. **The periodicity lemmas** turn several problems into one-liners
> with no algorithm at all. **Rolling hash** makes arbitrary substring equality O(1) and is the
> only one that generalises to "compare any two substrings".
>
> In Python, for plain "find the needle", `str.find` beats all of them by ~40× because it is C.
> Learn these for the *derived* quantities, not for LC 28.

## Pattern 6 — The prefix function and KMP

### 1. Intuition, no code

Naive matching restarts from scratch after a mismatch. Suppose the pattern is `ababc` and the
text is `ababab…`:

```
   text     a b a b a b c
   pattern  a b a b c            mismatch at text[4]: 'a' vs pattern[4]='c'
```

Naive says "shift by one, recompare from the start". But we already **know** what
`text[0..3]` is: it is `abab`, because it matched. And we can see, without touching the text
again, that the pattern's prefix `ab` is also a suffix of `abab`. So the next viable alignment
is the one that keeps that `ab`:

```
   text     a b a b a b c
   pattern      a b a b c        resume comparing at pattern[2], text[4]
```

The text pointer **never moves backwards**. All the information needed to decide the new
alignment is a property of the *pattern alone*: for each prefix length `k`, what is the
longest proper prefix of `pattern[:k]` that is also a suffix of it? That number is the
**prefix function** (also called the failure function, or the border array).

> `pi[i]` = the length of the longest **proper** prefix of `s[0..i]` that is also a suffix of
> `s[0..i]`. "Proper" means shorter than `i+1`, otherwise the answer would trivially be the
> whole thing.

```
   s   =  a  a  b  a  a  a  b
   pi  =  0  1  0  1  2  2  3
                        ^ s[0..5]="aabaaa": longest border is "aa", length 2
                              ^ s[0..6]="aabaab": border "aab", length 3
```

Such a prefix-that-is-also-a-suffix is called a **border**. The whole algorithm is: *on
mismatch, fall back to the longest border of what matched so far.*

### 2. Recognition

Reach for the prefix function when:

- the question mentions **prefix that is also a suffix**, explicitly or implicitly ("shortest
  palindrome by prepending", "longest happy prefix", "repeated substring pattern");
- you need **periodicity** — "is `s` a repetition of a shorter block", "what is the smallest
  period" (the smallest period is `n - pi[n-1]`, derived in §5);
- you need to search a **stream** — KMP is online in the text, it never looks back;
- you need **all** occurrences with overlaps, in O(n+m) worst case, in a language where
  `str.find` in a loop would be O(n·m).

**Where it looks applicable and is not:**
- **LC 28 in Python.** `haystack.find(needle)` is the intended and fastest answer. Write KMP
  only if asked to. See the measurement in §4g.
- **LC 1392 *Longest Happy Prefix*** is exactly `pi[-1]` — it *is* this pattern, in one line.
- **"Longest common substring of two strings"** is **not** KMP. That is DP (**23**) or a
  suffix automaton. KMP compares a pattern against a text; it does not find agreements between
  two arbitrary strings.
- **Wildcards in the pattern** kill KMP outright — the failure function assumes exact
  character equality. Go to Pattern 16.

### 3. Minimal template, derived from the invariant

**Invariant of the build loop:** when we begin iteration `i`, `k` holds `pi[i-1]`, i.e. the
length of the longest border of `s[0..i-1]`, and `pi[0..i-1]` are final.

Now derive each line.

*What are the candidate borders of `s[0..i]`?* If `s[0..i]` has a border of length `b > 0`,
then removing the last character of both the prefix and the suffix leaves a border of
`s[0..i-1]` of length `b−1`. So **every border of `s[0..i]` is a border of `s[0..i-1]`
extended by one matching character.** Therefore the candidates are exactly
`{ b+1 : b is a border of s[0..i-1] and s[b] == s[i] }`.

*In what order do we try them?* Largest first, because we want the longest. The borders of
`s[0..i-1]`, in decreasing order, are `pi[i-1]`, `pi[pi[i-1]-1]`, `pi[pi[pi[i-1]-1]-1]`, … —
the **border chain**. That is a fact worth proving (§5), and it is the only reason
`k = pi[k-1]` is the correct fallback rather than `k -= 1`.

*Termination.* If we reach `k == 0` and `s[i] != s[0]`, there is no border; `pi[i] = 0`.

```python
def prefix_function(s):
    """pi[i] = length of the longest proper prefix of s[:i+1] that is also its suffix."""
    pi = [0] * len(s)
    k = 0                                   # invariant: k == pi[i-1] at the top of the loop
    for i in range(1, len(s)):
        while k and s[i] != s[k]:
            k = pi[k - 1]                   # next shorter border of s[:i] -- NOT k -= 1
        if s[i] == s[k]:
            k += 1
        pi[i] = k
    return pi

assert prefix_function("aabaaab")  == [0, 1, 0, 1, 2, 2, 3]
assert prefix_function("ababcabab") == [0, 0, 1, 2, 0, 1, 2, 3, 4]
assert prefix_function("aaaa") == [0, 1, 2, 3]
assert prefix_function("abcd") == [0, 0, 0, 0]
assert prefix_function("a") == [0]
```

**Why this is O(n) — the amortisation argument, stated properly.** Look at `k` over the whole
run. The line `k += 1` executes at most once per iteration of the `for`, so `k` increases by
at most `n−1` in total. Every iteration of the `while` executes `k = pi[k-1]`, and since
`pi[k-1] < k` (borders are *proper*), each such iteration **strictly decreases** `k`. `k`
starts at 0 and is never negative. Therefore the total number of `while` iterations over the
entire run is at most the total increase, ≤ `n−1`. So the whole build is O(n) even though a
single iteration may loop many times.

Measured (`increases` = executions of `k += 1`, `while-iterations` = executions of the
fallback), n = 2000 in each row:

```
   'a'*2000        increases=1999   while-iterations=   0
   'ab'*1000       increases=1998   while-iterations=   0
   random ab       increases=1879   while-iterations= 961
   random a-z      increases=  81   while-iterations=  79
   'aab'*666       increases=1996   while-iterations=   1
```

`while-iterations ≤ increases` in every row, exactly as the argument says.

**The search loop is the same code with two strings.** Invariant: `k` = the length of the
longest prefix of `pat` that is a suffix of the text consumed so far.

```python
def kmp_search(text, pat):
    """Index of the first occurrence of pat in text, or -1. O(n + m)."""
    if not pat:
        return 0
    pi = prefix_function(pat)
    k = 0
    for i, ch in enumerate(text):
        while k and ch != pat[k]:
            k = pi[k - 1]
        if ch == pat[k]:
            k += 1
        if k == len(pat):
            return i - len(pat) + 1
    return -1

def kmp_all(text, pat):
    """All start indices, overlaps included."""
    if not pat:
        return list(range(len(text) + 1))
    pi = prefix_function(pat)
    k, out = 0, []
    for i, ch in enumerate(text):
        while k and ch != pat[k]:
            k = pi[k - 1]
        if ch == pat[k]:
            k += 1
        if k == len(pat):
            out.append(i - len(pat) + 1)
            k = pi[k - 1]                    # allow overlapping matches
    return out

assert kmp_search("sadbutsad", "sad") == 0
assert kmp_search("leetcode", "leeto") == -1
assert kmp_all("aaaa", "aa") == [0, 1, 2]
assert kmp_all("abababa", "aba") == [0, 2, 4]
```

Cross-checked against `str.find` on 5 000 random (text, pattern) pairs over `{a,b}` and
`{a,b,c,d}`, and `kmp_all` against an explicit O(nm) scan — all agree.

The **concatenation variant** trades a little memory for not writing the search loop twice:

```python
def kmp_search_concat(text, pat):
    if not pat:
        return 0
    comb = pat + '\x00' + text               # sentinel must not occur in either string
    pi = prefix_function(comb)
    m = len(pat)
    for i in range(m + 1, len(comb)):
        if pi[i] == m:                       # a full copy of pat ends here
            return i - 2 * m                 # see the index derivation just below
    return -1

assert kmp_search_concat("sadbutsad", "sad") == 0
assert kmp_search_concat("leetcode", "leeto") == -1
assert kmp_search_concat("mississippi", "issip") == 4
```

The index arithmetic: `comb` = `pat` (length `m`) + sentinel (1) + `text`. A match ending at
`comb[i]` starts at `comb[i - m + 1]`, which is `text[i - m + 1 - (m + 1)] = text[i - 2m]`.
The sentinel is essential — without it, `pi` could exceed `m` by matching across the join,
and `pi[i] == m` would fire on a partial pattern glued to text.

### 4. Worked example — LC 214 *Shortest Palindrome*

I use LC 214 rather than LC 28 because LC 28 in Python is `return haystack.find(needle)`, and
LC 214 is where the prefix function earns its place.

**a. Statement.** You can convert `s` to a palindrome by adding characters **in front of it**.
Return the shortest palindrome you can make. Constraints: `0 <= len(s) <= 5*10^4`, lowercase
letters.

**Thought process — what actually goes through your head, in order:**

1. "Add characters **in front**" — so the result is `X + s` for some `X`, and I want `X` as
   short as possible. If `X + s` is a palindrome of length `|X| + |s|`, then reading it
   backwards, its last `|X|` characters are `reverse(X)`, so `s` ends with `reverse(X)`… I
   flip it around: `X + s` is a palindrome ⟺ `X + s == reverse(s) + reverse(X)`. Since
   `|X| < |s|` (adding `reverse(s)` always works, so the answer is at most that), the first
   `|s|` characters give `X + s[:|s|-|X|] == reverse(s)`, and reading the tail,
   `s[|s|-|X|:] ` must equal... this is getting tangled. Let me think about it structurally
   instead.
2. **The structural reframing.** `X + s` is a palindrome. `s` is a *suffix* of it. So the
   part of `s` beyond `|X|` characters from the start is the palindrome's middle-and-right.
   Concretely: `X + s` palindromic and `|X| = k` means the first `k` characters mirror the
   last `k`, and what is left in the middle — `s[:len(s)-k]` — must itself be a palindrome.
   So: **I want the longest palindromic *prefix* of `s`; everything after it gets mirrored
   and prepended.**
3. **First idea: check every prefix for palindromicity.** `for k in range(n, -1, -1): if
   s[:k] == s[:k][::-1]`. That is O(n²) — 5×10⁴ squared = 2.5×10⁹. Too slow, though it is the
   correct *specification* and I keep it as the brute-force oracle.
4. **Second idea: Manacher.** It gives all radii in O(n); the longest palindromic prefix is
   the largest `p[i]` with `i - p[i] == 0` in the transformed string. Correct, O(n), but 12
   lines and I have to get the index mapping right.
5. **The observation that finds the prefix function.** "Longest palindromic prefix of `s`" =
   "longest prefix of `s` that is also a suffix of `reverse(s)`" — because a string is a
   palindrome iff it equals its own reverse, and a prefix of `s` of length `k` is a palindrome
   iff it equals the *last* `k` characters of `reverse(s)`. And "longest prefix of A that is a
   suffix of B" is **exactly** what `prefix_function(A + sentinel + B)[-1]` computes. Three
   lines.
6. **The wrong turn that costs a submission: omitting the sentinel.** Without it,
   `prefix_function(s + s[::-1])[-1]` can exceed `len(s)` — for `s = "aaa"`, `s + rev = "aaaaaa"`
   and `pi[-1] = 5`, so `k = 5 > len(s)`. Then `rev[:len(s)-k]` is `rev[:-2]`, silently wrong.
   With the sentinel the value is capped at `len(s)` by construction, because no border can
   contain the sentinel twice.
7. **The cue.** "Prefix that is also a suffix" — of *different* strings, glued with a
   sentinel. Once you have seen it, LC 214, LC 1392 and LC 459 all collapse to one line of
   post-processing on `pi`.

**b. Brute force.**

```python
def shortestPalindrome_brute(s):
    for k in range(len(s), -1, -1):
        if s[:k] == s[:k][::-1]:
            return s[k:][::-1] + s
    return s

assert shortestPalindrome_brute("aacecaaa") == "aaacecaaa"
assert shortestPalindrome_brute("abcd") == "dcbabcd"
```
**O(n²)** — n prefixes, each tested in O(n) by slicing and reversing.

**c. The key observation.** `s[:k]` is a palindrome ⟺ `s[:k] == reverse(s)[n-k:]` ⟺ the
length-`k` prefix of `s` equals the length-`k` suffix of `reverse(s)`. So the quantity wanted
is "longest prefix of `s` that is a suffix of `reverse(s)`", which is a border computation on
the concatenation.

**d. Derivation.** Let `r = reverse(s)` and `comb = s + '\x00' + r`. Then `pi[-1]` = the
longest proper border of `comb` = the longest string that is both a prefix of `comb` (hence a
prefix of `s`, since it is shorter than `len(s)+1`… see the sentinel argument) and a suffix of
`comb` (hence a suffix of `r`). The sentinel guarantees no border crosses the join: a border
of length > `len(s)` would have to contain `'\x00'` in its prefix copy, at position `len(s)`,
and the corresponding position in the suffix copy is inside `r`, which has no `'\x00'`.
So `k = pi[-1] ≤ len(s)` and `s[:k]` is the longest palindromic prefix. The answer is
`reverse(s[k:]) + s`, which is `r[:len(s)-k] + s`.

**e. Dry run** on `s = "aacecaaa"`:

`r = "aaacecaa"`, `comb = "aacecaaa\x00aaacecaa"` (length 17).

| i | `comb[i]` | `k` before | fallbacks | `pi[i]` |
|---|---|---|---|---|
| 1 | a | 0 | — | 1 |
| 2 | c | 1 | `c != a` → k=0; `c != a` | 0 |
| 3 | e | 0 | — | 0 |
| 4 | c | 0 | — | 0 |
| 5 | a | 0 | — | 1 |
| 6 | a | 1 | `a == comb[1]='a'` | 2 |
| 7 | a | 2 | `a != comb[2]='c'` → k=pi[1]=1; `a == comb[1]` | 2 |
| 8 | `\x00` | 2 | falls to 0 | 0 |
| 9 | a | 0 | — | 1 |
| 10 | a | 1 | — | 2 |
| 11 | a | 2 | `a != 'c'` → k=1; `a == 'a'` | 2 |
| 12 | c | 2 | `c == comb[2]='c'` | 3 |
| 13 | e | 3 | `e == comb[3]='e'` | 4 |
| 14 | c | 4 | `c == comb[4]='c'` | 5 |
| 15 | a | 5 | `a == comb[5]='a'` | 6 |
| 16 | a | 6 | `a == comb[6]='a'` | 7 |

`k = pi[16] = 7`, so the longest palindromic prefix is `s[:7] = "aacecaa"` (indeed a
palindrome). Answer `r[:8-7] + s = "a" + "aacecaaa" = "aaacecaaa"`. ✓

**f. Final code.**

```python
def shortestPalindrome(s):
    if not s:
        return s
    rev = s[::-1]
    pi = prefix_function(s + '\x00' + rev)      # sentinel: caps the border at len(s)
    k = pi[-1]                                  # length of the longest palindromic PREFIX
    return rev[:len(s) - k] + s

assert shortestPalindrome("aacecaaa") == "aaacecaaa"
assert shortestPalindrome("abcd") == "dcbabcd"
assert shortestPalindrome("") == ""
assert shortestPalindrome("a") == "a"
assert shortestPalindrome("aaa") == "aaa"
```

Cross-checked against `shortestPalindrome_brute` on 3 500 random strings (`{a,b}` up to
length 14, `{a,b,c}` up to length 25); additionally asserted that every output is a
palindrome and ends with `s`.

**g. Complexity.** **O(n)** time — one prefix-function pass over a string of length `2n+1`,
which is O(n) by the amortisation argument. **O(n)** space for `pi` and the concatenation.

**And the LC 28 reality check.** Here is the honest comparison on the adversarial input
`text = 'a'*200000`, `pattern = 'a'*1999 + 'b'` (no match — the naive worst case):

```
   naive     -> -1     21614.1 ms
   kmp       -> -1        27.9 ms
   str.find  -> -1         0.7 ms
```

and on random text over 10 letters, same sizes:

```
   naive     -> -1        14.9 ms
   kmp       -> -1        15.8 ms
   str.find  -> -1         0.1 ms
```

Three lessons. (1) The naive algorithm is 775× slower on adversarial input — the O(nm) is
real, not theoretical. (2) On random text the naive algorithm ties KMP, because mismatches
happen after ~1 character on average; this is why naive matching survives in practice. (3)
`str.find` beats both by two orders of magnitude because it is C. **In an interview: say KMP,
write `find` if allowed, and be ready to write KMP if not.**

### 5. Correctness / invariant proof

**Lemma (the border chain).** The set of border lengths of `s[0..i]` is exactly
`{ pi[i], pi[pi[i]-1], pi[pi[pi[i]-1]-1], … , 0 }`.

*Proof.* Let `b` be any border length of `s[0..i]` with `0 < b < pi[i]`. Then `s[0..b-1]` is
both a prefix and a suffix of `s[0..i]`. Since `s[0..pi[i]-1]` is also a suffix of `s[0..i]`
and is longer, `s[0..b-1]` is a suffix of `s[0..pi[i]-1]`; and it is a prefix of it too
(being a prefix of `s`). So `b` is a border length of `s[0..pi[i]-1]`. Conversely, any border
of `s[0..pi[i]-1]` is a border of `s[0..i]` by the same nesting. So the borders of `s[0..i]`
below `pi[i]` are precisely the borders of `s[0..pi[i]-1]`, whose maximum is `pi[pi[i]-1]`.
Induct. ∎

This is the whole justification for `k = pi[k-1]`: it moves to the **next largest** border,
skipping nothing. `k -= 1` would test lengths that are not borders at all (wasteful and,
worse, it would need a full comparison to check them).

**Build correctness.** Invariant: at the top of iteration `i`, `k == pi[i-1]` and
`pi[0..i-1]` are correct.
- The candidate border lengths of `s[0..i]` are `b+1` for borders `b` of `s[0..i-1]` with
  `s[b] == s[i]` (argument in §3), plus 0.
- The loop walks the border chain of `s[0..i-1]` in strictly decreasing order (Lemma), testing
  `s[k] == s[i]` at each. It takes the first success, hence the **largest** valid `b`, hence
  `pi[i] = b + 1` is correct. If no `b > 0` works and `s[0] != s[i]`, then `pi[i] = 0`. ✓

**Search correctness.** Invariant: after consuming `text[0..i]`, `k` is the length of the
longest prefix of `pat` that is a suffix of `text[0..i]`. Maintenance is the identical
argument with `pat` playing the role of the prefix and `text` the role of the growing string.
When `k` reaches `m`, `pat` itself is a suffix of `text[0..i]`, i.e. an occurrence ends at
`i`. ∎

**Corollary — the smallest period.** Define the period of `s` (length `n`) as the smallest
`p > 0` such that `s[j] == s[j+p]` for all valid `j`. Claim: `p = n - pi[n-1]`.
*Proof.* `s` has a border of length `b` ⟺ `s[j] == s[j + (n-b)]` for all `j ≤ b-1`
(the border condition, written out) ⟺ `n − b` is a period. Borders and periods are in
bijection via `p = n − b`, so the largest border gives the smallest period. ∎
This corollary is the whole of LC 459 and LC 1668, and it is why "repeated substring" is a
prefix-function question rather than a divisor-enumeration question.

### 6. Common mistakes, each with a concrete counterexample

**Mistake 1 — `k -= 1` instead of `k = pi[k-1]`.**
```python
def prefix_bad(s):
    pi = [0]*len(s); k = 0
    for i in range(1, len(s)):
        while k and s[i] != s[k]:
            k -= 1                      # BUG
        if s[i] == s[k]: k += 1
        pi[i] = k
    return pi

assert prefix_bad("ababb")      == [0, 0, 1, 2, 2]      # WRONG at i=4
assert prefix_function("ababb") == [0, 0, 1, 2, 0]
```
Input `"ababb"` (the smallest counterexample over `{a,b}`, found by exhaustive search) →
`pi[4]` comes out **2** instead of 0. The buggy code, having matched `"abab"` (k = 2), sees
`s[4]='b' != s[2]='a'`, decrements to `k = 1`, and finds `s[4]='b' == s[1]='b'` — so it
reports a border `"ab"` of `"ababb"`. But `"ababb"` does not end in `"ab"`. Length 1 was never
a border of `"abab"`, so testing it was meaningless; `pi[k-1] = pi[1] = 0` is the correct next
candidate. **Decrementing tests lengths that are not borders, and a lucky character match then
certifies a lie.**

**Mistake 2 — omitting the sentinel in a concatenation.**
```python
def longest_pal_prefix_bad(s):
    return prefix_function(s + s[::-1])[-1]

assert longest_pal_prefix_bad("aaa") == 5        # WRONG: > len(s)
assert prefix_function("aaa" + '\x00' + "aaa")[-1] == 3
```
Input `"aaa"` → 5, which is longer than the string. Any downstream `rev[:len(s)-k]` then
slices with a negative index and returns garbage. The sentinel must not occur in either
operand; `'\x00'`, `'#'` (if `#` is not in the alphabet), or `chr(0)` are the usual choices.

**Mistake 3 — resetting `k = 0` after a full match in `kmp_all`.** That misses overlapping
occurrences.
```python
def kmp_all_no_overlap(text, pat):
    pi = prefix_function(pat); k = 0; out = []
    for i, ch in enumerate(text):
        while k and ch != pat[k]: k = pi[k-1]
        if ch == pat[k]: k += 1
        if k == len(pat):
            out.append(i - len(pat) + 1)
            k = 0                                # BUG for overlapping matches
    return out

assert kmp_all_no_overlap("aaaa", "aa") == [0, 2]     # WRONG if overlaps count
assert kmp_all("aaaa", "aa") == [0, 1, 2]
```
Whether this is a bug depends on the problem: `k = pi[k-1]` counts overlaps, `k = 0` does not.
LC 686 and LC 1392 want overlaps; LC 28 returns after the first match so it does not matter.
**Decide explicitly.**

**Mistake 4 — building `pi` over the text instead of the pattern.** The prefix function is a
property of the *pattern*; building it over the text is O(n) memory for nothing and gives the
wrong fallbacks.

**Mistake 5 — off-by-one in `pi[i] == m` post-processing.** With `comb = pat + sep + text`,
the match start in `text` is `i - 2*m`, not `i - m`. Getting this wrong shifts every reported
index by `m + 1`.
```python
assert kmp_search_concat("mississippi", "issip") == 4
assert "mississippi".find("issip") == 4
```

### 7. Interview variations

| Twist | What changes |
|---|---|
| Return **all** occurrences | `k = pi[k-1]` after a hit, collect indices |
| Count occurrences only | same loop, `count += 1` |
| Longest prefix of `a` that is a suffix of `b` | `prefix_function(a + sep + b)[-1]` |
| LC 1392 *Longest Happy Prefix* | literally `s[:prefix_function(s)[-1]]` |
| LC 459 *Repeated Substring Pattern* | `b = pi[-1]`; answer `b > 0 and n % (n - b) == 0` — Pattern 8 |
| Smallest period of every prefix | `i + 1 - pi[i]` for each `i` |
| Match against a stream, memory O(m) | KMP as written — the text is consumed once, never stored |
| Multiple patterns at once | Aho–Corasick = KMP on a trie → **19** |
| Case-insensitive / wildcard patterns | KMP breaks; use hashing (Pattern 9) or DP (Pattern 16) |
| Pattern longer than the text | `kmp_search` handles it (never reaches `k == m`); the concatenation variant needs `m > n` guarded |

### 8. Practice — no solutions

*Entry ticket* — 28 Find the Index of the First Occurrence in a String · 1408 String Matching
in an Array
*Core* — 459 Repeated Substring Pattern · 1392 Longest Happy Prefix · 214 Shortest Palindrome ·
686 Repeated String Match
*Stretch* — 3008 Find Beautiful Indices in the Given Array II · 1044 Longest Duplicate
Substring · 1698 Number of Distinct Substrings in a String · 2223 Sum of Scores of Built Strings

---

## Pattern 7 — The Z-function

### 1. Intuition, no code

The prefix function answers a question about *prefixes of prefixes*. The Z-function answers
the question you usually actually have:

> `z[i]` = the length of the longest common prefix of `s` and `s[i:]`.
> In words: **starting at position `i`, how many characters match the beginning of `s`?**

```
   s   =  a  a  a  b  a  a  b
   z   =  7  2  1  0  2  1  0
             ^ s[1:]="aabaab" shares "aa" with s
                      ^ s[4:]="aab" shares "aa" with s
```

(`z[0]` is conventionally `n` or undefined; this file sets it to `n`.)

The algorithm is Manacher's mirror argument in a different costume. Keep the rightmost
**z-box** `[l, r)` — an interval known to equal a prefix of `s`, i.e. `s[l:r] == s[0:r-l]`.
For `i` inside it, the character at `i` corresponds to the character at `i − l` in the prefix,
so `z[i]` is at least `min(z[i - l], r - i)` — clipped at `r` because past `r` nothing is
known. Then extend by brute force; every extension pushes `r` right, so the total extension
work is O(n).

**The relationship to KMP.** They are inter-convertible in O(n), and either can be used for
matching. The practical difference:

| Question | Natural tool |
|---|---|
| "longest border of every prefix" | prefix function |
| "is `s` periodic / what is its period" | prefix function |
| "how far does the pattern match starting here" | Z |
| "for each `i`, the longest common prefix of `s` and `s[i:]`" | Z |
| streaming text, O(m) memory | prefix function (KMP is online; Z needs the concatenation) |

### 2. Recognition

Reach for Z when:

- the problem asks, for **every position**, how far something matches from the start —
  LC 3008 (*beautiful indices*), LC 2223 (*sum of scores of built strings*, which is literally
  `sum(z)`), LC 1408;
- you want a 6-line matcher and are allowed to build `pat + sep + text`;
- you need *longest common extension* between a string and its own suffixes.

**Where it looks applicable and is not:** streaming input. `z_function` needs the entire
concatenated string in memory; KMP does not. Also, Z gives you nothing about *borders*
directly, so LC 459/1392 are prefix-function problems even though Z can be post-processed into
the same answer.

### 3. Minimal template, derived from the invariant

**Invariant:** `[l, r)` is the z-box with the largest `r` found so far, meaning
`s[l:r] == s[0:r-l]`, and `z[j]` is final for all `j < i`.

Derivation, line by line:

- If `i >= r` we know nothing; start `z[i] = 0` and compare from scratch.
- If `i < r`, then `s[i:r] == s[i-l : r-l]` by the box property. So the match starting at `i`
  agrees with the match starting at `i − l` for at least `min(z[i-l], r-i)` characters. Take
  that as the seed. The clip at `r − i` is mandatory: beyond `r` the box says nothing (§6).
- Extend while `s[z[i]] == s[i + z[i]]` and in range. Each successful step increases
  `i + z[i]` beyond `r`.
- If `i + z[i] > r`, this is now the rightmost box.

```python
def z_function(s):
    """z[i] = length of the longest common prefix of s and s[i:].  z[0] = len(s)."""
    n = len(s)
    z = [0] * n
    if n:
        z[0] = n
    l = r = 0                                    # [l, r) is the rightmost z-box
    for i in range(1, n):
        if i < r:
            z[i] = min(r - i, z[i - l])          # transfer, clipped to the box
        while i + z[i] < n and s[z[i]] == s[i + z[i]]:
            z[i] += 1                            # brute force beyond the transfer
        if i + z[i] > r:
            l, r = i, i + z[i]
    return z

assert z_function("aaabaab") == [7, 2, 1, 0, 2, 1, 0]
assert z_function("aaaa") == [4, 3, 2, 1]
assert z_function("abcd") == [4, 0, 0, 0]
assert z_function("") == []
```

Verified against the O(n²) definition on 3 600 random strings (`{a,b}` length ≤ 16, `{a,b,c}`
length ≤ 30).

**Search:**

```python
def z_search(text, pat):
    if not pat:
        return 0
    comb = pat + '\x01' + text                   # sentinel not in either operand
    z = z_function(comb)
    m = len(pat)
    for i in range(m + 1, len(comb)):
        if z[i] == m:                            # a full copy of pat starts here
            return i - m - 1                     # subtract |pat| and the sentinel
    return -1

assert z_search("sadbutsad", "sad") == 0
assert z_search("mississippi", "issip") == 4
assert z_search("leetcode", "leeto") == -1
```

Cross-checked against `str.find` on 3 000 random pairs. Note the index arithmetic is
*simpler* than KMP's (`i - m - 1` vs `i - 2m`) because `z[i]` measures forward from `i`, so
`i` already **is** the match start in `comb`.

**Why `z[i] == m` and not `>= m`?** Because the sentinel `'\x01'` occurs at position `m` of
`comb` and nowhere else, `z[i]` can never exceed `m` for `i > m`: matching character `m` of
the prefix would require `comb[i+m] == '\x01'`. So `==` and `>=` are equivalent here, and
`==` documents the intent.

### 4. Worked example — LC 28 *Find the Index of the First Occurrence in a String*, done with Z

**a. Statement.** Return the index of the first occurrence of `needle` in `haystack`, or −1.
Constraints: `1 <= len(needle), len(haystack) <= 10^4`, lowercase letters.

**Thought process — what actually goes through your head, in order:**

1. In Python the answer is `haystack.find(needle)` and I say so first. Then: *"if you want me
   to implement the matching, here are two ways."* Anything else wastes the interviewer's time.
2. **First idea: naive double loop.** O(nm) = 10⁸ character comparisons at the stated limits.
   In C++ that passes; in Python it does not, and it is quadratic on `a…a` / `a…ab`. I keep it
   as the reference implementation to test against.
3. **Second idea: KMP.** Correct, O(n+m). But I have to write `prefix_function` *and* the
   search loop, and remember `pi[k-1]`.
4. **Third idea: Z on `pat + sep + text`.** One function, and the reported index is
   `i - m - 1` — no doubled offset to get wrong. The cost is O(n+m) *memory* for the
   concatenation, which KMP avoids. At n = 10⁴ that is irrelevant.
5. **The wrong turn: forgetting the sentinel.** Without it, on `pat = "aa"`,
   `text = "aaa"`, `comb = "aaaaa"` and `z[1] = 4 ≥ 2`, so I would report index `1 - 2 = -1`
   — a garbage index that happens to look like "not found". The sentinel is what makes
   `z[i] ≤ m` an invariant instead of a hope.
6. **The cue that picks Z over KMP.** "For each position, how far does the pattern match" —
   if the problem needs that array (LC 3008, 2223), Z is the natural object and KMP would
   need conversion. If the problem needs borders or periods, it is the other way round.

**b. Brute force.**

```python
def strStr_naive(haystack, needle):
    n, m = len(haystack), len(needle)
    for i in range(n - m + 1):
        j = 0
        while j < m and haystack[i + j] == needle[j]:
            j += 1
        if j == m:
            return i
    return -1

assert strStr_naive("sadbutsad", "sad") == 0
assert strStr_naive("leetcode", "leeto") == -1
```
**O(n·m)** — `n − m + 1` alignments, up to `m` comparisons each. Worst case
`haystack = 'a'*n`, `needle = 'a'*(m-1)+'b'`: every alignment compares `m` characters and
fails on the last. Measured at 21.6 s for n = 2×10⁵, m = 2×10³.

**c. The key observation.** After a partial match of length `j` at alignment `i`, the naive
version discards `j` characters of information. The Z-function precomputes, once, how much
self-overlap the pattern has — which is exactly the information needed to skip alignments
without re-reading the text.

**d. Derivation.** Build `comb = pat + sep + text`. For any position `i > m` in `comb`,
`z[i]` is the length of the longest common prefix of `comb` and `comb[i:]` — i.e. how many
characters of `pat` match starting at that point of `text`. An occurrence of `pat` in `text`
is exactly a position with `z[i] == m`. Since `z` is computed in O(|comb|), the whole search
is O(n + m).

**e. Dry run** on `pat = "aab"`, `text = "aaab"`, `comb = "aab\x01aaab"` (length 8):

| i | `comb[i]` | `i < r`? | seed | expansion | `z[i]` | `(l, r)` after |
|---|---|---|---|---|---|---|
| 0 | a | — | — | — | 8 | (0,0) |
| 1 | a | 1<0 no | 0 | `comb[0]='a'==comb[1]`→1; `comb[1]='a'==comb[2]='b'`? no | 1 | (1,2) |
| 2 | b | 2<2 no | 0 | `comb[0]='a' != 'b'` | 0 | (1,2) |
| 3 | `\x01` | no | 0 | mismatch | 0 | (1,2) |
| 4 | a | no | 0 | `a==a`→1; `a==a`→2; `b` vs `comb[6]='a'` no | 2 | (4,6) |
| 5 | a | 5<6 yes | `min(6-5, z[1]=1) = 1` | `comb[1]='a'` vs `comb[6]='a'` →2; `comb[2]='b'` vs `comb[7]='b'` →**3** | 3 | (5,8) |
| 6 | a | 6<8 yes | `min(8-6, z[1]=1) = 1` | `comb[1]='a'` vs `comb[7]='b'` no | 1 | (5,8) |
| 7 | b | 7<8 yes | `min(8-7, z[2]=0) = 0` | `comb[0]='a'` vs `'b'` no | 0 | (5,8) |

`z[5] == 3 == m`, so the answer is `5 - 3 - 1 = 1`. Check: `"aaab".find("aab") == 1`. ✓

**f. Final code** — `z_function` + `z_search` above.

**g. Complexity.** **O(n + m)** time: the `for` runs `|comb|` times; the `while` body only
runs when it increases `i + z[i]` past `r`, and `r` strictly increases each time it is
updated, is bounded by `|comb|`, and never decreases — so the `while` executes at most
`|comb|` times over the whole run. **O(n + m)** space for `comb` and `z`.

Measured confirmation of the amortisation (successful `while` steps, n = 3000):

```
   'a'*3000     -> 2999 steps
   random ab    -> 2635 steps
   'ab'*1500    -> 2998 steps
```

Always < n.

### 5. Correctness / invariant proof

**Invariant.** At the top of iteration `i`: `z[j]` is correct for all `j < i`, and `[l, r)`
satisfies `s[l:r] == s[0:r-l]` with `r` maximal among all such boxes discovered so far.

*Seed correctness (lower bound).* Suppose `i < r`. Let `k = min(z[i-l], r-i)`. For any
`d < k`: `i + d < r`, so by the box property `s[i+d] == s[i-l+d]`; and `d < z[i-l]` gives
`s[i-l+d] == s[d]`. Hence `s[i+d] == s[d]` for all `d < k`, i.e. `z[i] ≥ k`. ✓

*Seed does not overshoot.* We never *assign* more than `k`; the `while` then verifies each
further character explicitly. So `z[i]` is exactly the maximal match. (If `z[i-l] < r-i`, one
can show `z[i] == z[i-l]` exactly — because `s[i + z[i-l]] == s[i-l+z[i-l]] != s[z[i-l]]`,
the mismatch transfers — so the `while` does zero work, which is what makes the algorithm
fast. If `z[i-l] ≥ r-i`, the seed is `r-i` and the `while` immediately pushes `r`.)

*Box update.* `s[i : i+z[i]] == s[0 : z[i]]` by definition of `z[i]`, so `[i, i+z[i])` is a
valid box; we adopt it only when its right end exceeds `r`, preserving maximality. ∎

**Time bound.** Every successful `while` iteration makes `i + z[i]` exceed the current `r`
(because the seed was already at least `min(z[i-l], r-i)`, and if the seed was `r-i` then the
first successful step reaches `r+1`; if the seed was `z[i-l] < r-i` then no step succeeds, by
the exactness argument). Since `r` is then set to `i + z[i]` and never decreases, the total
number of successful iterations is at most `n`. ∎

### 6. Common mistakes, each with a concrete counterexample

**Mistake 1 — no clip: `z[i] = z[i-l]`.**
```python
def z_noclip(s):
    n = len(s); z = [0]*n
    if n: z[0] = n
    l = r = 0
    for i in range(1, n):
        if i < r:
            z[i] = z[i - l]                 # BUG: missing min(r - i, ...)
        while i + z[i] < n and s[z[i]] == s[i + z[i]]:
            z[i] += 1
        if i + z[i] > r:
            l, r = i, i + z[i]
    return z

def z_brute(s):
    n = len(s); z = [0]*n
    if n: z[0] = n
    for i in range(1, n):
        k = 0
        while i + k < n and s[k] == s[i + k]:
            k += 1
        z[i] = k
    return z

assert z_noclip("aaa")     == [3, 2, 2]                 # WRONG: z[2] should be 1
assert z_brute("aaa")      == [3, 2, 1]
assert z_noclip("aaabaaa") == [7, 2, 3, 3, 3, 2, 3]    # wrong in four places
assert z_brute("aaabaaa")  == [7, 2, 1, 0, 3, 2, 1]
assert z_function("aaabaaa") == [7, 2, 1, 0, 3, 2, 1]
```
Input `"aaa"` (the smallest counterexample) → the unclipped version reports `z[2] = 2`,
claiming `s[2:4] == s[0:2] == "aa"`, but `s[2:]` is only one character long. It copied
`z[i-l] = z[1] = 2` although the box `[1, 3)` only guaranteed `r − i = 1` character. On
`"aaabaaa"` the same bug corrupts four entries, including `z[3] = 3` for a position whose
character is `'b'` and cannot match `'a'` at all.

**Mistake 2 — `z[0] = 0`.** Many references leave `z[0]` undefined. If you then use
`max(z)` or `sum(z)` (LC 2223 wants `sum(z)` **with** `z[0] = n`), the answer is off by `n`.
Decide and document.

**Mistake 3 — missing sentinel in `z_search`.**
```python
def z_search_nosentinel(text, pat):
    comb = pat + text
    z = z_function(comb); m = len(pat)
    for i in range(m, len(comb)):
        if z[i] >= m:
            return i - m
    return -1
assert z_search_nosentinel("aaa", "aa") == 0      # accidentally right
assert z_search_nosentinel("ab", "aab") == -1
assert z_search_nosentinel("aab", "aa") == 0
# but the invariant z[i] <= m is gone:
assert z_function("aa" + "aaa")[1] == 4           # 4 > m == 2
```
The `z[i] ≤ m` invariant is what makes `z[i] == m` mean "exactly one copy of the pattern".
Without the sentinel you must use `>=` and hope the arithmetic still lands — do not.

**Mistake 4 — using Z where borders are wanted.** For LC 459, `z` needs post-processing
(`i + z[i] == n and n % i == 0` for some `i`), while `pi[-1]` answers it directly. Both work;
the prefix function is the shorter road.

**Mistake 5 — recomputing `z` inside a loop.** `z_function` is O(n); calling it per query
turns an O(n) solution into O(nq). Compute once, index many times.

### 7. Interview variations

| Twist | What changes |
|---|---|
| Count distinct substrings | Z on every suffix → O(n²); a suffix automaton is the real tool |
| LC 2223 *Sum of Scores of Built Strings* | literally `sum(z_function(s))` |
| LC 3008 *Find Beautiful Indices* | Z (or KMP) for two patterns, then two-pointer merge |
| Longest common extension of `s[i:]` and `s[j:]` | Z on `s[j:] + sep + s` |
| Pattern matching with one mismatch allowed | Z forwards + Z on reversed strings, then combine at the mismatch |
| Compress a string by its smallest period | `n - prefix_function(s)[-1]` (prefix function, not Z) |

### 8. Practice — no solutions

*Entry ticket* — 28 Find the Index of the First Occurrence in a String
*Core* — 1408 String Matching in an Array · 2223 Sum of Scores of Built Strings · 1392
Longest Happy Prefix
*Stretch* — 3008 Find Beautiful Indices in the Given Array II · 1698 Number of Distinct
Substrings in a String · 1961 Check If String Is a Prefix of Array

---

## Pattern 8 — Periodicity and rotation: the concatenation tricks

### 1. Intuition, no code

Three LeetCode problems and a dozen CP problems all reduce to one fact about **rotations**.

Write `rot_k(s) = s[k:] + s[:k]` — rotate `s` left by `k`.

> **Rotation lemma.** `b` is a rotation of `a` ⟺ `len(a) == len(b)` **and** `b` is a substring
> of `a + a`.

Why: `a + a` contains every rotation of `a` as a window — the window starting at offset `k`
of `a+a` is precisely `rot_k(a)` for `0 ≤ k < n`. Conversely any length-`n` window of `a+a`
starts at some offset `k < n` (offsets `≥ n` repeat), and is `rot_k(a)`.

From that one picture, three problems fall out.

**(i) LC 796 *Rotate String*.** Direct application: `len(s) == len(goal) and goal in s + s`.

**(ii) LC 459 *Repeated Substring Pattern*: `s in (s+s)[1:-1]`.** Derivation in two steps.

- *Step 1.* `s` occurs in `(s+s)[1:-1]` ⟺ `s` occurs in `s+s` at some offset `k` with
  `1 ≤ k ≤ n-1` ⟺ **some non-trivial rotation of `s` equals `s`**. (Stripping the first and
  last characters removes exactly the offsets `k = 0` and `k = n`, the two trivial ones.)
- *Step 2.* Some non-trivial rotation fixes `s` ⟺ `s` is a repetition of a shorter block.
  (⟸) If `s = w^t` with `t ≥ 2`, then rotating by `|w|` gives `s` back. (⟹) If
  `rot_k(s) = s` with `0 < k < n`, then `s[j] == s[(j+k) mod n]` for all `j`; the map
  `j ↦ (j+k) mod n` generates a subgroup of ℤ/n of size `n / gcd(k,n)`, and its orbits are the
  residue classes mod `g = gcd(k,n)`. So `s[j]` depends only on `j mod g`, i.e. `s = (s[:g])^(n/g)`
  with `g < n`. ∎

Both steps were verified exhaustively: over 5 000 random strings, `s in (s+s)[1:-1]` agreed
with "some non-trivial rotation fixes `s`" in every case, which in turn agreed with "`s` is a
proper repetition"; and whenever `rot_k(s) = s`, `s[:gcd(k,n)]` really did generate `s`.

**(iii) LC 1071 *GCD of Strings*: `s + t == t + s`.** The **commutation lemma**: two
non-empty strings commute under concatenation ⟺ they are both powers of a common string.
Given that, the common generator has length `gcd(|s|, |t|)` (any common generator's length
divides both, and the maximum such divisor is achievable), so the answer is
`s[:gcd(len(s), len(t))]`.

And the prefix function gives the same information exactly, without the concatenation:

> **Period corollary** (proved in Pattern 6 §5): the smallest period of `s` is
> `p = n - pi[n-1]`, and `s` is a proper repetition ⟺ `p < n` **and** `n % p == 0`.

So LC 459 has two independent one-liners, and they are worth knowing both: the `(s+s)[1:-1]`
version because it is instantly writable, the `pi` version because it also yields the *period*
when the problem asks for it (LC 1668, and every "minimum characters to append to make it
periodic" variant).

### 2. Recognition

Reach here when the statement contains:

- "**rotation**", "**shift**", "**cyclic**" — rotation lemma;
- "**repeated substring**", "**can be constructed by taking a substring and appending
  multiple copies**", "**period**", "**smallest repeating unit**" — period corollary;
- "**concatenate `a` some number of times so that `b` is a substring**" — LC 686, which needs
  the *bound* argument in §4;
- "**largest string that divides both**" — commutation lemma.

**Where it looks applicable and is not:**
- **LC 796 without the length check.** `goal in s + s` alone is wrong: `s = "abcde"`,
  `goal = "abc"` — `"abc"` is in `"abcdeabcde"` but is not a rotation. The length equality is
  half of the lemma, not decoration.
- **"Repeated *subsequence*"** — no periodicity structure; different problem entirely.
- **LC 1044 *Longest Duplicate Substring*** looks like a repetition question but the two
  copies need not be adjacent or aligned. That is Pattern 9.

### 3. Minimal template, derived from the lemmas

```python
import math

def rotateString(s, goal):                      # LC 796
    return len(s) == len(goal) and goal in s + s

def repeatedSubstringPattern_trick(s):          # LC 459, rotation form
    return s in (s + s)[1:-1]

def repeatedSubstringPattern_kmp(s):            # LC 459, period form
    n = len(s)
    b = prefix_function(s)[-1]                  # longest border
    return b > 0 and n % (n - b) == 0           # n - b is the smallest period

def smallest_period(s):
    """Length of the shortest w with s a prefix of w repeated. Equals len(s) if aperiodic."""
    return len(s) - prefix_function(s)[-1]

def gcdOfStrings(str1, str2):                   # LC 1071
    if str1 + str2 != str2 + str1:              # commutation test
        return ""
    return str1[:math.gcd(len(str1), len(str2))]

assert rotateString("abcde", "cdeab") is True
assert rotateString("abcde", "abced") is False
assert rotateString("abcde", "abc") is False               # the length check matters
assert repeatedSubstringPattern_trick("abab") is True
assert repeatedSubstringPattern_trick("aba") is False
assert repeatedSubstringPattern_kmp("abcabcabcabc") is True
assert smallest_period("abcabcabc") == 3
assert smallest_period("abcabca") == 3                     # a prefix of the repetition
assert smallest_period("abcd") == 4
assert gcdOfStrings("ABCABC", "ABC") == "ABC"
assert gcdOfStrings("ABABAB", "ABAB") == "AB"
assert gcdOfStrings("LEET", "CODE") == ""
```

Note `smallest_period` returns the period even when `n % p != 0` (`"abcabca"` has period 3 but
is not a whole number of repetitions) — that distinction is exactly what
`repeatedSubstringPattern_kmp` checks with `n % (n - b) == 0`.

Both LC 459 forms were cross-checked against the divisor brute force
(`any(n%k==0 and s[:k]*(n//k)==s for k in range(1,n))`) on 4 800 random strings; `gcdOfStrings`
against a divisor brute force on 25 000 random pairs.

### 4. Worked example — LC 686 *Repeated String Match*

**a. Statement.** Given `a` and `b`, return the **minimum** number of times you must repeat
`a` so that `b` is a substring of it, or −1 if impossible. Constraints:
`1 <= len(a), len(b) <= 10^4`, lowercase letters.

**Thought process — what actually goes through your head, in order:**

1. First: **when is it impossible?** If `b` uses a character `a` does not have, never. More
   generally, if `b` is not a substring of *enough* copies. So the real question is: how many
   copies is "enough", and can I bound it? Without a bound this is an unbounded search.
2. **First idea: keep appending `a` until `len(a*k) >= len(b)` and check, then give up.** That
   is nearly right, and it is wrong by exactly one. `a = "abcd"`, `b = "cdabcdab"`:
   `len(b) = 8`, `ceil(8/4) = 2` copies is `"abcdabcd"` (8 chars) and `b` is *not* in it —
   but 3 copies `"abcdabcdabcd"` does contain it at index 2. So "just enough length" is not
   enough; the pattern can start mid-copy.
3. **The bound, derived.** Suppose `b` occurs in `a*k`, starting at offset `o` with
   `0 ≤ o < len(a)` (if `o ≥ len(a)` we could drop a leading copy and shift `o` down by
   `len(a)`, using one fewer copy — so a *minimal* solution has `o < len(a)`). The occurrence
   ends at `o + len(b) ≤ k·len(a)`, so `k ≥ (o + len(b)) / len(a)`, and since
   `o ≤ len(a) − 1`,
   `k ≤ ceil((len(a) − 1 + len(b)) / len(a)) = ceil(len(b)/len(a)) + 1` (for the worst
   alignment). Therefore **only `q = ceil(len(b)/len(a))` and `q+1` need testing.** Adding
   more copies cannot help: any occurrence in `a*(q+2)` with `o < len(a)` already fits inside
   `a*(q+1)`.
4. **A wrong turn worth naming: `k` from 1 up to `len(b)`.** It is correct but O(len(b))
   `in` tests, each over a string of length `k·len(a)` — quadratic-ish, and it obscures the
   fact that the answer is essentially determined. The bound is the insight; the loop is not.
5. **A second wrong turn: checking `set(b) <= set(a)` first as the impossibility test.**
   Necessary but not sufficient — `a = "ab"`, `b = "ba"` passes the character test, and
   indeed `b` is a substring of `"abab"`, so that example is fine; but `a = "abc"`,
   `b = "cba"` also passes the character test and is impossible. The only correct test is the
   two `in` checks.
6. **The cue.** "Repeat `a` until `b` fits" is the rotation/periodicity family: the object is
   `a` repeated, and every window of `a*k` of length `len(a)` is a rotation of `a`. Once I see
   that, the `q, q+1` bound is forced.

**b. Brute force.**

```python
def repeatedStringMatch_brute(a, b):
    for k in range(1, len(b) // len(a) + 3):
        if b in a * k:
            return k
    return -1

assert repeatedStringMatch_brute("abcd", "cdabcdab") == 3
assert repeatedStringMatch_brute("a", "aa") == 2
assert repeatedStringMatch_brute("abc", "wxyz") == -1
```
Its "+3" is the un-derived version of the bound. Cost: O(len(b)²/len(a)) in the worst case
because each `in` scans a string of growing length.

**c. The key observation.** Stated in step 3: a minimal occurrence starts within the first
copy, so at most `ceil(len(b)/len(a)) + 1` copies can ever be needed.

**d. Derivation.** `q = ceil(len(b)/len(a))` is the smallest `k` with `k·len(a) ≥ len(b)`,
i.e. the smallest `k` for which `b` could *possibly* fit. If `b ⊆ a*q`, answer `q`. Else, if
`b ⊆ a*(q+1)`, answer `q+1`. Else −1, by the bound.

**e. Dry run** on `a = "abcd"`, `b = "cdabcdab"`:

| step | value |
|---|---|
| `len(a)=4`, `len(b)=8` | |
| `q = ceil(8/4) = 2` | `a*2 = "abcdabcd"` |
| `b in a*2`? | `"cdabcdab" in "abcdabcd"` → **False** (needs to start at index 2 and run 8 → past the end) |
| `b in a*3`? | `"cdabcdab" in "abcdabcdabcd"` → **True**, at index 2 |
| answer | 3 |

And on `a = "abc"`, `b = "wxyz"`: `q = 2`; `b in "abcabc"` False; `b in "abcabcabc"` False;
return −1.

**f. Final code.**

```python
def repeatedStringMatch(a, b):
    q = -(-len(b) // len(a))                  # ceil division, integer-only
    for k in (q, q + 1):                      # the bound: nothing beyond q+1 can help
        if b in a * k:
            return k
    return -1

assert repeatedStringMatch("abcd", "cdabcdab") == 3
assert repeatedStringMatch("a", "aa") == 2
assert repeatedStringMatch("abc", "wxyz") == -1
assert repeatedStringMatch("a", "a") == 1
assert repeatedStringMatch("abababaaba", "aabaab") == 2
```

Cross-checked against `repeatedStringMatch_brute` on 3 000 random pairs over `{a,b}`
(`len(a) ≤ 5`, `len(b) ≤ 12`) — identical everywhere.

`-(-x // y)` is the standard integer ceiling: Python's `//` floors, so negating twice rounds
the other way, with no float involved (`math.ceil(len(b)/len(a))` risks a float rounding error
at 10¹⁵-scale inputs; here it would be fine, but the habit is worth having).

**g. Complexity.** **O((|a| + |b|) )** for each `in`, since CPython's substring search is
linear-ish; two searches over a string of length ≤ `(q+1)|a| ≤ |b| + 2|a|`. So
**O(|a| + |b|)** overall. **O(|a| + |b|)** space for the built repetition. A KMP version can
do it in O(|a| + |b|) time and O(|b|) space by streaming `a` repeatedly through the automaton
without materialising `a*k`.

### 5. Correctness / invariant proof

**Rotation lemma.** `a + a` has length `2n`. Its length-`n` windows are `(a+a)[k : k+n]` for
`0 ≤ k ≤ n`. For `k < n`, `(a+a)[k:k+n] = a[k:] + a[:k] = rot_k(a)`; for `k = n` it is `a`
again. So the set of length-`n` windows is exactly the set of rotations. Hence `b` is a
rotation ⟺ `b` has length `n` and is one of those windows ⟺ `len(b) == n and b in a+a`. ∎

**Commutation lemma** (`s + t == t + s` ⟺ both are powers of a common string).
(⟸) If `s = w^p` and `t = w^q` then `s+t = w^{p+q} = t+s`. ✓
(⟹) By induction on `|s| + |t|`. If either is empty, trivial. WLOG `|s| ≤ |t|`. From
`s + t == t + s`, comparing the first `|s|` characters of both sides gives `s == t[:|s|]`, so
`s` is a prefix of `t`. Write `t = s + u`. Substituting: `s + s + u == s + u + s`, so
`s + u == u + s`. By induction `s` and `u` are powers of a common `w`, hence so is
`t = s + u`. ∎
The `gcd` length: if `w` generates both, `|w|` divides `|s|` and `|t|`, so `|w| | g = gcd`.
Conversely `s[:g]` does generate both — because `s` and `t` are powers of a common `w` with
`|w| | g`, so `s[:g] = w^{g/|w|}` and `s = (s[:g])^{|s|/g}`. Maximal is `g`. ∎

Concretely, the lemma's necessity: `"AB" + "BA" != "BA" + "AB"` (`"ABBA"` vs `"BAAB"`), and
indeed `gcdOfStrings("AB","BA") == ""`. Whereas `"ABAB" + "ABABAB" == "ABABAB" + "ABAB"` and
`gcdOfStrings("ABAB","ABABAB") == "AB"`.

**Why the commutation test cannot be replaced by "gcd length divides both and `s[:g]`
generates `s`".** It can, actually — checking `s == s[:g]*(len(s)//g) and t == s[:g]*(len(t)//g)`
is an equally correct O(n) test and needs no lemma. The commutation test is shorter to write
and impossible to get wrong; the explicit test is easier to explain. Know both.

### 6. Common mistakes, each with a concrete counterexample

**Mistake 1 — LC 796 without the length check.**
```python
def rotate_bad(s, goal):
    return goal in s + s
assert rotate_bad("abcde", "abc") is True       # WRONG
assert rotateString("abcde", "abc") is False
```

**Mistake 2 — LC 459 written as `s in (s+s)` or `(s+s)[1:]`.**
```python
def rsp_bad1(s): return s in (s + s)           # always True (offset 0)
def rsp_bad2(s): return s in (s + s)[1:]       # strips only the left trivial offset
assert rsp_bad1("aba") is True                 # WRONG, "aba" is not a repetition
assert rsp_bad2("aba") is True                 # WRONG too: offset n-1 == n is still present
assert repeatedSubstringPattern_trick("aba") is False
```
Why does `rsp_bad2("aba")` return `True`? `(s+s)[1:]` is `"baaba"`, and `"aba"` occurs in it
at index 2 — which corresponds to offset 3 = `n` in `s+s`, the *other* trivial rotation.
Stripping only the left end removes offset 0 and leaves offset `n`. **Both** ends must go,
which is exactly what `[1:-1]` does.

**Mistake 3 — the period test without `b > 0`.**
```python
def rsp_bad3(s):
    n = len(s); b = prefix_function(s)[-1]
    return n % (n - b) == 0                    # missing b > 0
assert rsp_bad3("abcd") is True                # WRONG: b=0, n-b=n, n%n==0
assert repeatedSubstringPattern_kmp("abcd") is False
```
Input `"abcd"` → returns `True`; correct answer `False`. When `b == 0` the "period" is the
whole string, which is the trivial single copy.

**Mistake 4 — LC 686 stopping at `q` copies.**
```python
def rsm_bad(a, b):
    q = -(-len(b) // len(a))
    return q if b in a * q else -1
assert rsm_bad("abcd", "cdabcdab") == -1       # WRONG
assert repeatedStringMatch("abcd", "cdabcdab") == 3
```

**Mistake 5 — LC 1071 with `math.gcd` on the *strings* rather than the lengths**, or
returning `str2[:g]`. The latter is actually fine (once they commute, both prefixes of length
`g` are equal), but only *after* the commutation test — before it, `str1[:g]` and `str2[:g]`
may differ.
```python
assert gcdOfStrings("ABABAB", "ABAB") == "AB"
assert "ABABAB"[:2] == "ABAB"[:2] == "AB"
```

### 7. Interview variations

| Twist | What changes |
|---|---|
| Smallest repeating unit (not just yes/no) | `s[: len(s) - prefix_function(s)[-1]]` |
| Minimum characters to append to make `s` periodic | `p = smallest_period(s)`; append `(-n) % p` characters |
| LC 1668 *Maximum Repeating Substring* | `k` such that `word*k in sequence` — increment while it fits |
| Rotation *distance* (by how much?) | `(a+a).find(b)` gives the offset |
| Is `b` a rotation of `a` in O(n) worst case | `find` is already linear-ish; or KMP over `a+a` |
| LC 1360-style "shift each letter by k" | not a rotation of positions but of the alphabet — `translate` |
| Circular array problems (LC 918, 503) | the same "duplicate the array" trick, on numbers → **11** |

### 8. Practice — no solutions

*Entry ticket* — 796 Rotate String · 1668 Maximum Repeating Substring
*Core* — 459 Repeated Substring Pattern · 686 Repeated String Match · 1071 Greatest Common
Divisor of Strings · 1392 Longest Happy Prefix
*Stretch* — 1698 Number of Distinct Substrings in a String · 2223 Sum of Scores of Built
Strings · 3327 Check if DFS Strings Are Palindromes

---

## Pattern 9 — Rabin–Karp and the rolling hash

### 1. Intuition, no code

Every algorithm so far compares characters. A rolling hash replaces the comparison with
arithmetic: give every string a number, so that

- equal strings get equal numbers (always), and
- different strings get different numbers (with high probability), and
- **the number for `s[i+1 : i+1+m]` can be computed from the number for `s[i : i+m]` in
  O(1)**.

The last property is what "rolling" means, and it is what makes the whole thing worth doing.

**The polynomial hash.** Treat the string as the digits of a number in base `B`, modulo `M`:

```
   H(s[0..m-1]) = ( s[0]·B^(m-1) + s[1]·B^(m-2) + … + s[m-1]·B^0 )  mod M
```

Slide the window one step: drop the leading term, multiply everything by `B` (shifting each
character up one power), add the new character:

```
   H_next = ( (H - s[i]·B^(m-1)) · B + s[i+m] )  mod M
```

Two multiplications, one subtraction, one addition, one modulo. O(1).

**Choosing `B` and `M`.**
- `B` must be **larger than any character value** you map to, or two different strings collide
  deterministically. With `B = 1` every anagram collides; with `B` ≤ alphabet size, carries
  overlap and collisions become systematic.
- `B` should be **random**, chosen at run time. A fixed `B` (31, 131, 257) can be attacked:
  for any fixed base and a 64-bit modulus there are known short "anti-hash" strings that
  collide, and judges have used them. `random.randrange` at import time fixes this.
- `M` should be a **large prime**. `(1 << 61) - 1` is the standard choice: it is prime
  (a Mersenne prime), Python's big ints handle it exactly, and it is large enough that
  collisions are negligible.
- Do **not** use `M = 2^64` (implicit overflow in C++): Thue–Morse strings of length ~2048
  collide under *every* base for that modulus. Python has no overflow, so this trap is a
  C++ one — but the habit of using a prime carries over.

**Collision probability, honestly.** For a single pair of distinct strings of length `m`, the
difference of their hashes is a nonzero polynomial of degree < `m` evaluated at `B` mod `M`;
a nonzero degree-`d` polynomial has at most `d` roots mod a prime, so
`P(collision) ≤ (m-1)/M` over the random choice of `B`. That is tiny. **But you rarely compare
one pair.** If you insert `k` hashes into a dictionary, the birthday bound gives
`P(some collision) ≈ 1 - exp(-k²/(2M))`:

```
   mod        1e9+7  k=  100000: 9.933e-01   k= 1000000: 1.000e+00
   mod       2^31-1  k=  100000: 9.025e-01   k= 1000000: 1.000e+00
   mod       2^61-1  k=  100000: 2.168e-09   k= 1000000: 2.168e-07
   mod   double 1e9  k=  100000: 5.000e-09   k= 1000000: 5.000e-07
```

**Read the first row.** With the popular modulus `10^9 + 7` and 100 000 substrings, a
collision happens with probability **99.3%** — essentially always. That is why LC 1044
solutions using a single `10^9+7` hash and no verification fail on large tests. Fixes, in
order of preference:

1. **Verify every hit with a real string comparison.** Costs O(m) per *hit*; hits are rare
   when the answer is rare, and this makes the algorithm always-correct (Las Vegas) instead of
   probably-correct (Monte Carlo).
2. **Use `M = 2^61 - 1`** — the third row: 2 × 10⁻⁹ for 100 000 items.
3. **Double hashing** — two independent moduli, key = the pair. Effective modulus ≈ 10¹⁸, the
   fourth row.

Here is a real collision, to make it concrete rather than theoretical (deliberately small
modulus so it is findable by hand):

```python
def poly_hash(s, base, mod):
    v = 0
    for c in s:
        v = (v * base + ord(c)) % mod
    return v

assert poly_hash("abbaaaaa", 31, 1009) == poly_hash("baaaabab", 31, 1009) == 800
assert "abbaaaaa" != "baaaabab"
assert poly_hash("ab", 1, 10**9 + 7) == poly_hash("ba", 1, 10**9 + 7)      # base too small
```

### 2. Recognition

Reach for a rolling hash when:

- you must compare **many** substrings for equality, at **arbitrary** positions and lengths —
  this is the only tool in this file that does that;
- the predicate "there exist two equal substrings of length L" needs to be tested for many L
  (then wrap it in a **binary search**, since the predicate is monotone: if a duplicate of
  length L exists, its prefixes of length L−1 are duplicates too);
- the window has fixed length and you want O(1) per shift (LC 187);
- the alphabet is tiny and fixed, in which case a **bitpacked** hash is exact, not
  probabilistic (LC 187 with 2 bits per base — no collisions at all).

**Where it looks applicable and is not:**
- **LC 28 / 459** — KMP, Z, or `str.find` are exact and simpler. A hash buys nothing.
- **Anything with a wildcard or an edit distance** — hashes are exact-equality only.
- **When the answer is "the longest common substring of two strings"** — hashing + binary
  search works and is the standard O(n log n) solution, but suffix automata are exact.
- **LC 1044 with a single 10⁹ modulus and no verification** — see the birthday table. It is
  not "applicable but slow"; it is *wrong* often enough to fail.

### 3. Minimal template, derived from the invariant

**Invariant:** `h` equals `H(s[i : i+m])` at the top of each iteration.

Derivation of the update. Write `H_i = Σ_{j=0}^{m-1} s[i+j]·B^{m-1-j}`. Then

```
   H_{i+1} = Σ_{j=0}^{m-1} s[i+1+j]·B^{m-1-j}
           = B·( H_i − s[i]·B^{m-1} ) + s[i+m]
```

because multiplying `H_i` by `B` raises every exponent by one, which is right for the shared
characters but wrong for `s[i]` (whose term becomes `s[i]·B^m`, out of the window) — so
subtract it *before* multiplying. Hence the precomputed constant `high = B^{m-1} mod M`.

```python
def rabin_karp(text, pat, base=257, mod=(1 << 61) - 1):
    """First index of pat in text, or -1.  O(n + m) expected."""
    n, m = len(text), len(pat)
    if m == 0:
        return 0
    if m > n:
        return -1
    high = pow(base, m - 1, mod)                    # value of the leading position
    hp = ht = 0
    for i in range(m):
        hp = (hp * base + ord(pat[i])) % mod
        ht = (ht * base + ord(text[i])) % mod
    for i in range(n - m + 1):
        if ht == hp and text[i:i + m] == pat:       # VERIFY -- hashes can collide
            return i
        if i + m < n:
            ht = ((ht - ord(text[i]) * high) * base + ord(text[i + m])) % mod
    return -1

assert rabin_karp("sadbutsad", "sad") == 0
assert rabin_karp("mississippi", "issip") == 4
assert rabin_karp("leetcode", "leeto") == -1
assert rabin_karp("abc", "") == 0
assert rabin_karp("a", "aa") == -1
```

Python's `%` returns a non-negative result for a positive modulus even when the left operand
is negative, so `(ht - ord(...) * high)` needs no manual correction — a real difference from
C/C++/Java, where you must add `mod` back.

```python
assert (-7) % 5 == 3            # Python: always in [0, mod)
```

Cross-checked against `str.find` on 4 500 random pairs.

**The general-purpose version** — precompute prefix hashes once, then any substring hash in
O(1). This is what you actually want when the problem asks many questions:

```python
import random

class SubstringHasher:
    """h(i, j) = hash of s[i:j], O(1) per query after O(n) preprocessing."""
    MOD = (1 << 61) - 1

    def __init__(self, s, base=None):
        self.base = base if base is not None else random.randrange(300, self.MOD - 1)
        M = self.MOD
        n = len(s)
        self.pw = [1] * (n + 1)
        self.h = [0] * (n + 1)
        for i, ch in enumerate(s):
            self.pw[i + 1] = self.pw[i] * self.base % M
            self.h[i + 1] = (self.h[i] * self.base + ord(ch)) % M

    def hash(self, i, j):
        """hash of s[i:j]"""
        return (self.h[j] - self.h[i] * self.pw[j - i]) % self.MOD

s = "abracadabra"
H = SubstringHasher(s)
assert H.hash(0, 4) == H.hash(7, 11)          # "abra" == "abra"
assert H.hash(0, 3) != H.hash(1, 4)           # "abr" != "bra"  (whp)
for i in range(len(s)):
    for j in range(i, len(s) + 1):
        for k in range(len(s)):
            for l in range(k, len(s) + 1):
                if s[i:j] == s[k:l]:
                    assert H.hash(i, j) == H.hash(k, l)
```

The prefix formula: `h[j] = H(s[:j])`, so `H(s[i:j]) = h[j] - h[i]·B^{j-i}` — subtract the
prefix's contribution after shifting it into the right position.

### 4. Worked example — LC 1044 *Longest Duplicate Substring*

**a. Statement.** Given `s`, return **any** longest substring that occurs at least twice
(occurrences may overlap); return `""` if none. Constraints: `2 <= len(s) <= 3*10^4`,
lowercase letters.

**Thought process — what actually goes through your head, in order:**

1. `n = 3 × 10⁴` so `n² = 9 × 10⁸` — an O(n²) *character* algorithm is out, but an O(n log n)
   or O(n²) *with tiny constant* might squeak by. The answer is a substring, so I am looking
   for the largest L such that some length-L substring repeats.
2. **First idea: for every pair of start positions, extend.** O(n²) pairs × O(n) extension =
   O(n³). Dead instantly. Even the O(n²) DP for longest repeated substring (like LCS of `s`
   with itself, forbidding the diagonal) is 9 × 10⁸ cells — dead in Python.
3. **Second idea: suffix array + LCP.** The longest repeated substring is `max(LCP)` of the
   suffix array. Correct, O(n log n) with a good construction, and it is *the* textbook
   answer. Rejected for interview purposes: 40+ lines, and I will not get the doubling
   construction right under time pressure. (In a CP setting, this is the right answer.)
4. **The observation that opens the door.** Define `P(L)` = "some substring of length L occurs
   twice". `P` is **monotone**: if a length-L substring occurs at positions `i ≠ j`, then its
   length-(L−1) prefix occurs at `i` and `j` too. So `P(L) ⟹ P(L−1)`, and I can **binary
   search on L**. That converts the problem into: *given L, does any length-L substring
   repeat?* — one pass with a set.
5. **Testing `P(L)` naively is still O(n·L)** because hashing each window means reading L
   characters. That is where the rolling hash comes in: O(1) per window, O(n) per test, so
   O(n log n) overall.
6. **A wrong turn I have made: using Python's built-in `hash(s[i:i+L])`.** It is not rolling
   — building the slice is O(L) — so the whole thing degrades to O(n L log n). Also, `hash`
   for `str` is randomised per process (good for security, irrelevant here) and is *not*
   incremental. Use the polynomial hash.
7. **A second wrong turn: a single modulus and no verification.** With `n = 3 × 10⁴` there are
   up to 3 × 10⁴ windows per test and ~15 tests, so ~4.5 × 10⁵ hashes. Under `10^9+7` the
   birthday probability is essentially 1 — I *will* get a false positive, report a substring
   that does not actually repeat, and fail. Fix: store candidate start positions per hash key
   and confirm with a real slice comparison. This costs nothing when there are no collisions
   and makes the algorithm exact.
8. **The cue.** "Longest X such that a property holds" + "the property is monotone in the
   length" ⟹ **binary search on the answer**. The inner test being "are there two equal
   windows" ⟹ **rolling hash**. Both cues are generic; neither is about palindromes or
   patterns.

**b. Brute force.**

```python
def longestDupSubstring_brute(s):
    n = len(s); best = ""
    for i in range(n):
        for j in range(i + 1, n + 1):
            t = s[i:j]
            if len(t) > len(best) and s.find(t, i + 1) != -1:
                best = t
    return best

assert longestDupSubstring_brute("banana") == "ana"
assert longestDupSubstring_brute("abcd") == ""
```
**O(n³)**-ish: O(n²) substrings, each `find` costing O(n). Fine as an oracle up to n ≈ 30.

**c. The key observation.** Monotonicity of "a duplicate of length L exists" (step 4) plus
O(1)-per-window hashing (step 5).

**d. Derivation.**
- Binary search `L` in `[1, n-1]`. Maintain the best found start index.
- `search(L)`: roll a hash over all `n − L + 1` windows. Keep `seen: hash → [start indices]`.
  For each window, if its key is present, compare the actual slices against the stored starts;
  on a real match return that start. Otherwise record the index.
- Verification makes a hash collision harmless: it can only cost an extra O(L) comparison, never
  a wrong answer.
- Use **two** moduli, so that the number of *verifications* stays ~0 in practice; use
  verification, so that correctness does not depend on that.

**e. Dry run** on `s = "banana"` (n = 6). Binary search over `L ∈ [1, 5]`.

| L | windows of length L | duplicate? | action |
|---|---|---|---|
| 3 | `ban aan? ` → `ban, ana, nan, ana` | `ana` at 1 and 3 ✓ | `ans = "ana"`, `lo = 4` |
| 4 | `bana, anan, nana` | all distinct | `hi = 3` → loop ends (`lo=4 > hi=3`) |

Answer `"ana"`. (The first probe is `mid = (1+5)//2 = 3`; the second is `mid = (4+5)//2 = 4`.)

**f. Final code.**

```python
import random

def longestDupSubstring(s):
    n = len(s)
    nums = [ord(c) - 97 for c in s]
    MOD1, MOD2 = (1 << 61) - 1, 1_000_000_007
    B1 = random.randrange(200, MOD1 - 1)          # random bases: no anti-hash test can target us
    B2 = random.randrange(200, MOD2 - 1)

    def search(L):
        """Start index of some length-L substring that occurs twice, else -1."""
        if L == 0:
            return 0
        p1, p2 = pow(B1, L, MOD1), pow(B2, L, MOD2)
        h1 = h2 = 0
        for i in range(L):
            h1 = (h1 * B1 + nums[i]) % MOD1
            h2 = (h2 * B2 + nums[i]) % MOD2
        seen = {(h1, h2): [0]}
        for i in range(1, n - L + 1):
            h1 = (h1 * B1 - nums[i - 1] * p1 + nums[i + L - 1]) % MOD1
            h2 = (h2 * B2 - nums[i - 1] * p2 + nums[i + L - 1]) % MOD2
            key = (h1, h2)
            if key in seen:
                cand = s[i:i + L]
                for j in seen[key]:
                    if s[j:j + L] == cand:        # VERIFY: a collision can never lie
                        return j
                seen[key].append(i)
            else:
                seen[key] = [i]
        return -1

    lo, hi, ans = 1, n - 1, ""
    while lo <= hi:                               # binary search on the answer length
        mid = (lo + hi) // 2
        j = search(mid)
        if j != -1:
            ans = s[j:j + mid]; lo = mid + 1      # a length-mid duplicate exists: try longer
        else:
            hi = mid - 1
    return ans

assert longestDupSubstring("banana") == "ana"
assert longestDupSubstring("abcd") == ""
assert longestDupSubstring("aaaaa") == "aaaa"
t = "nnpxouomcofdjuujloanjimymadkuepightrfodmauhrsy"
d = longestDupSubstring(t)
assert len(d) == 2 and t.count(d) >= 2          # several length-2 answers tie; any is accepted
```

Cross-checked against `longestDupSubstring_brute` on 600 random strings (`{a,b}` length ≤ 14,
`{a,b,c,d}` length ≤ 30): lengths always agree, and the returned substring is always a genuine
duplicate.

Note the rolling update uses `h1 * B1 - nums[i-1] * p1 + nums[i+L-1]`, which is the same
recurrence as in the template with `p1 = B^L` rather than `B^{L-1}` — because here the
subtraction happens *after* the multiply-by-`B`. Both forms are correct; be consistent about
which one you write, since mixing them is the classic silent bug.

**g. Complexity.** **O(n log n)** expected time — `log n` binary-search steps, each an O(n)
rolling pass with O(1) dictionary work per window; verification adds O(L) only on a hash hit,
and hits are O(1) in expectation. **O(n)** space for the dictionary. Worst case (adversarial
collisions) would be O(n² log n), which the random bases make unreachable in practice.

### 5. Correctness / invariant proof

**Rolling update.** By the algebra in §3, `H_{i+1} = B·(H_i − s[i]·B^{m-1}) + s[i+m]`, all
mod `M`. Since Python's `%` normalises to `[0, M)`, the invariant "`h == H(window)` as an
element of ℤ/M" is preserved exactly. ∎

**No false positives.** Every reported duplicate is confirmed by `s[j:j+L] == cand`, a real
string comparison. So the algorithm never returns a non-duplicate — *regardless of the hash*.
This is the property that makes it Las Vegas, and it is why the verification line is not
optional.

**No false negatives (whp).** A duplicate is missed only if two equal substrings hash
*differently*, which is impossible — equal strings always have equal hashes. So the algorithm
misses nothing, ever. (The randomness only affects *running time*, via spurious verifications.)
Combined: **the algorithm is deterministically correct; only its running time is randomised.**
That is a much stronger guarantee than the usual "Rabin–Karp is probabilistic" framing, and it
comes entirely from the verify line.

**Binary search validity.** `P(L)` = "a length-L duplicate exists" is monotone decreasing in
`L`: if `s[i:i+L] == s[j:j+L]` with `i ≠ j` and `L ≥ 1`, then `s[i:i+L-1] == s[j:j+L-1]` with
`i ≠ j`. So the predicate is a step function and binary search finds the largest true `L`. ∎

**Collision bound.** For fixed distinct strings `x ≠ y` of length `m`, `H(x) − H(y)` is
`Q(B) mod M` where `Q` is a nonzero polynomial of degree ≤ `m−1` with coefficients in
`(−M, M)`. Over a uniformly random `B ∈ [0, M)`, `P(Q(B) ≡ 0) ≤ (m−1)/M` since a nonzero
polynomial of degree `d` over the field ℤ/M (M prime) has at most `d` roots. With
`M = 2^61−1` and `m ≤ 3×10⁴`, that is `< 1.3 × 10⁻¹⁴` per pair. ∎

### 6. Common mistakes, each with a concrete counterexample

**Mistake 1 — no verification.** With a small modulus this is immediately visible:
```python
def find_dup_L_noverify(s, L, base=31, mod=1009):
    seen = {}
    for i in range(len(s) - L + 1):
        h = poly_hash(s[i:i+L], base, mod)
        if h in seen:
            return seen[h], i            # reported WITHOUT checking
        seen[h] = i
    return None

s = "abbaaaaabaaaabab"
i, j = find_dup_L_noverify(s, 8)
print("reported duplicate:", repr(s[i:i+8]), repr(s[j:j+8]), " equal?", s[i:i+8] == s[j:j+8])
assert s[i:i+8] != s[j:j+8]              # a lie, produced by a hash collision
```
Input `"abbaaaaabaaaabab"` with L = 8 → the unverified version reports positions 0 and 8, i.e.
`"abbaaaaa"` and `"baaaabab"`, which are **different strings that hash to 800**. With
`mod = 10^9+7` the same thing happens at scale, just less visibly.

**Mistake 2 — base smaller than the alphabet.**
```python
assert poly_hash("ab", 1, 10**9+7) == poly_hash("ba", 1, 10**9+7)
assert poly_hash("ab", 2, 10**9+7) != poly_hash("ba", 2, 10**9+7)
```
With `base = 1` the hash is the sum of the character codes — every anagram collides. Use
`base > max(char value)`; with `ord(c)-97` mapping to `0..25`, any base ≥ 27 is structurally
safe (and larger + random is better).

**Mistake 3 — mapping characters to `0` and losing leading characters.** If `'a' → 0`, then
`"a"`, `"aa"`, `"aaa"` all hash to 0. That is harmless when all compared substrings have the
**same length** (which is the case inside `search(L)`), and catastrophic when they do not.
```python
def h0(s, B=31, M=10**9+7):
    v = 0
    for c in s: v = (v*B + (ord(c) - 97)) % M
    return v
assert h0("a") == h0("aa") == h0("aaa") == 0        # all zero
```
Fix by mapping to `ord(c) - 96` (i.e. `1..26`), or by only ever comparing equal lengths.

**Mistake 4 — recomputing `pow(B, L, M)` inside the window loop.** `pow` with three arguments
is O(log L); calling it n times adds a log factor for nothing. Hoist it.

**Mistake 5 — mixing the two update forms.** These are both right:
```python
B, M = 257, (1 << 61) - 1
s = "abcdef"; L = 3
# form A: subtract before multiplying, using B^(L-1)
hi_A = pow(B, L - 1, M)
hA = 0
for c in s[:L]: hA = (hA * B + ord(c)) % M
hA = ((hA - ord(s[0]) * hi_A) * B + ord(s[L])) % M
# form B: multiply first, subtract using B^L
hi_B = pow(B, L, M)
hB = 0
for c in s[:L]: hB = (hB * B + ord(c)) % M
hB = (hB * B - ord(s[0]) * hi_B + ord(s[L])) % M
direct = 0
for c in s[1:1+L]: direct = (direct * B + ord(c)) % M
assert hA == hB == direct
```
but writing `B^(L-1)` with form B (or vice versa) produces a hash that is *self-consistent
nowhere*, and the bug is invisible until a wrong answer on a big test.

### 7. Interview variations

| Twist | What changes |
|---|---|
| Fixed window, tiny alphabet (LC 187) | pack 2 bits/char into an int and mask — **exact**, no collisions |
| Longest common substring of two strings | binary search on L + hash both strings, compare sets |
| Count distinct substrings | hash all O(n²) substrings into a set (n ≤ 2000), or a suffix automaton |
| Palindrome queries "is `s[l..r]` a palindrome" | forward hash + reverse hash, compare in O(1) |
| Compare two substrings for `<` (not just `==`) | binary search on the longest common prefix using hashes, then compare one character |
| 2-D pattern matching | hash each row, then hash the column of row-hashes |
| Adversarial judge | randomise the base at run time; never ship a fixed 31/131 |
| Must be deterministic | KMP/Z (exact) or suffix automaton; hashing is the wrong tool |

**LC 187 in both forms**, because the bitpacked one is exact:

```python
def findRepeatedDnaSequences(s):
    seen, out = set(), set()
    for i in range(len(s) - 9):
        w = s[i:i + 10]
        if w in seen: out.add(w)
        else: seen.add(w)
    return list(out)

def findRepeatedDnaSequences_roll(s):
    """2 bits per base, 10 bases -> a 20-bit integer. Exact: no collisions possible."""
    if len(s) < 10:
        return []
    code = {'A': 0, 'C': 1, 'G': 2, 'T': 3}
    MASK = (1 << 20) - 1
    h = 0
    seen, out = set(), set()
    for i, ch in enumerate(s):
        h = ((h << 2) | code[ch]) & MASK          # shift in, drop the top base
        if i >= 9:
            if h in seen: out.add(s[i - 9:i + 1])
            else: seen.add(h)
    return list(out)

assert sorted(findRepeatedDnaSequences("AAAAACCCCCAAAAACCCCCCAAAAAGGGTTT")) == \
       ["AAAAACCCCC", "CCCCCAAAAA"]
assert sorted(findRepeatedDnaSequences_roll("AAAAACCCCCAAAAACCCCCCAAAAAGGGTTT")) == \
       ["AAAAACCCCC", "CCCCCAAAAA"]
assert findRepeatedDnaSequences_roll("AAAAAAAAAAA") == ["AAAAAAAAAA"]
```
The two were compared on 2 000 random DNA strings of length ≤ 40 — identical results.
The bitpacked version is a rolling hash with **modulus 2²⁰ and base 4**, and it is exact
precisely because `4^10 = 2^20` means the mapping from 10-mers to integers is a *bijection*.
That is the general principle: **when `base^window ≤ your integer width`, the hash is not a
hash, it is an encoding.**

### 8. Practice — no solutions

*Entry ticket* — 187 Repeated DNA Sequences · 28 Find the Index of the First Occurrence in a
String
*Core* — 1044 Longest Duplicate Substring · 718 Maximum Length of Repeated Subarray ·
1147 Longest Chunked Palindrome Decomposition
*Stretch* — 1698 Number of Distinct Substrings in a String · 1923 Longest Common Subpath ·
2168 Unique Substrings With Equal Digit Frequency · 3213 Construct String with Minimum Cost

---

# Part 4 — Parsing and simulation

> These problems have no clever algorithm. They are all O(n), one pass, and they are
> *still* the ones people fail — because the difficulty is in the **specification**, not the
> code. The discipline in this part is: **write the states down before you write code.**

## The procedure — "write the states down before writing code"

Do these five things, on paper or in a comment block, **before** typing a single line of the
solution. It takes ninety seconds and it is the difference between one submission and five.

1. **List the token classes.** What are the atomic things the scanner sees? For LC 65:
   `digit`, `sign`, `dot`, `exp`, `other`. Five classes, not 128 characters. Anything not in
   your list is an immediate reject — which is itself a state transition.
2. **List the states, each with a one-line English meaning.** Not "state 3" — "*after the
   decimal point, having already seen at least one digit*". If you cannot name a state in
   English, it is not a state; you are confusing yourself with a flag.
3. **Mark the accepting states.** A parser that forgets this accepts `"3e"`. For LC 65 the
   accepting states are "seen integer digits", "seen a dot after digits", "seen fraction
   digits", "seen exponent digits" — four of nine.
4. **Fill the transition table**, one row per state, one column per token class. Missing cell
   = reject. Doing this on paper surfaces the cases you would otherwise discover from a failed
   submission: is `"."` valid (no)? Is `"4."` valid (yes)? Is `".1"` valid (yes)? Is `"+.8"`
   valid (yes)? Is `"e9"` valid (no)?
5. **Write down 6 accept examples and 6 reject examples from the statement**, and turn them
   into asserts *before* writing the parser. This is the cheapest test suite you will ever
   build, and it catches the transition you forgot in step 4.

Then write the code. If the table is small (≤ 3 flags with no interaction), an `if` chain is
fine and shorter. If it is not, encode the table literally — it is impossible to get the
control flow wrong when the control flow *is* the data.

---

## Pattern 10 — The explicit state machine

### 1. Intuition, no code

A parser is a machine with a **finite memory of "where am I"**, reading one character at a
time and never looking back. That memory is the *state*. Everything else — accumulated value,
sign, digit count — is an accumulator carried alongside, not part of the state.

The reason to separate them: **the state controls what is legal next; the accumulator only
records what you have seen.** Mixing them is what produces the tangle of booleans that makes
LC 65 feel hard.

```
   LC 8 (atoi), as a machine:

   [spaces] --non-space--> [sign?] --digit--> [digits] --non-digit--> STOP
       |                      |                   |
    ' ' loops           at most one           accumulate, clamp
```

Every valid-number/parse problem looks like this. The only variation is how many states.

### 2. Recognition

Reach for an explicit state machine when:

- the statement enumerates a **grammar** — "a valid number is …", "the string consists of …
  optionally followed by …";
- the input may be **malformed** and you must say so, rather than assume well-formedness;
- there are **ordering constraints** between token classes ("the sign, if present, must come
  first"; "there must be at least one digit after `e`");
- you find yourself adding a fourth boolean flag.

**Where it looks applicable and is not:**
- **LC 20 *Valid Parentheses*, LC 394 *Decode String*, LC 224 *Basic Calculator*.** These need
  a **stack**, not a finite state — nesting is unbounded, and no finite machine counts
  unbounded nesting. File **11**. The tell: the grammar is *recursive*.
- **LC 227 *Basic Calculator II***: also a stack (operator precedence), though a state machine
  handles the tokenising sub-step.
- **`int(s)` / `float(s)` in a `try/except`** — sometimes the honest answer, but it accepts
  things LeetCode rejects (`"  12  "`, `"1_0"`, `"inf"`, `"nan"`), so it is a trap on LC 65.

```python
assert int("  12  ") == 12      # int() strips whitespace...
assert int("1_0") == 10         # ...and allows underscores
assert float("inf") == float("inf")
try:
    int("+-12")
except ValueError as e:
    print("int() rejects:", e)
```

### 3. Minimal template, derived from the states

The invariant: **`state` summarises everything about the prefix consumed so far that can
affect whether the rest is legal.** Two consequences:

- if two different prefixes allow exactly the same continuations, they are the same state
  (this is how you know your state list is not too long);
- the accumulator is *never* consulted to decide legality (that is how you know it is not too
  short).

Two shapes. **The ad-hoc chain**, for small machines:

```python
def parse_signed_int(s, lo=-2**31, hi=2**31 - 1):
    i, n = 0, len(s)
    while i < n and s[i] == ' ':          # state: leading whitespace
        i += 1
    sign = 1
    if i < n and s[i] in '+-':            # state: at most one sign, and only here
        sign = -1 if s[i] == '-' else 1
        i += 1
    val = 0
    while i < n and s[i].isdigit():       # state: digits
        val = val * 10 + (ord(s[i]) - 48)
        if sign == 1 and val > hi: return hi          # clamp as we go, not at the end
        if sign == -1 and -val < lo: return lo
        i += 1
    return sign * val

assert parse_signed_int("   -042") == -42
assert parse_signed_int("words 987") == 0
assert parse_signed_int("+-12") == 0
```

**The table**, for anything larger:

```python
def run_dfa(s, transitions, accepting, classify, start=0):
    st = start
    for ch in s:
        k = classify(ch)
        if k is None or k not in transitions[st]:
            return False                  # no edge == reject, no special case needed
        st = transitions[st][k]
    return st in accepting
```

Every line of both is forced by the invariant: the loop reads one character, computes its
class, and either follows the unique edge or rejects. There is no branching to get wrong
because the branching lives in `transitions`.

### 4. Worked example — LC 65 *Valid Number*

**a. Statement.** A valid number is, in order: an optional sign, then either (i) one or more
digits optionally followed by `'.'` optionally followed by more digits, or (ii) `'.'` followed
by one or more digits; then optionally an exponent: `'e'` or `'E'`, an optional sign, and one
or more digits. Return whether `s` is a valid number. Constraints: `1 <= len(s) <= 20`, ASCII.

Concretely: `"2"`, `"0089"`, `"-0.1"`, `"+3.14"`, `"4."`, `"-.9"`, `"2e10"`, `"-90E3"`,
`"3e+7"`, `"+6e-1"`, `"53.5e93"`, `"-123.456e789"` are **valid**; `"abc"`, `"1a"`, `"1e"`,
`"e3"`, `"99e2.5"`, `"--6"`, `"-+3"`, `"95a54e53"`, `"."`, `"+."`, `"e"`, `" 1"`, `"1 "`,
`"1e+"`, `".e1"` are **invalid**.

**Thought process — what actually goes through your head, in order:**

1. My first reaction is *"this is easy, it's just a regex"* — and it is: `^[+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?$`.
   That is a fine answer if the interviewer allows it and a zero-signal answer if they wanted
   to see the state machine. So I write the regex to have a **reference oracle**, then write
   the machine.
2. **First idea: a pile of booleans** — `seen_digit`, `seen_dot`, `seen_exp` — with rules
   sprinkled through a loop. I start writing it and immediately hit the question: is `"1e2.5"`
   valid? No, because the exponent must be an integer. So `'.'` after `'e'` is illegal, which
   means `seen_dot` alone is not enough — I need `if seen_dot or seen_exp: return False`. Then:
   is `"e3"` valid? No, digits are required *before* `e`, so `if not seen_digit: return False`
   at the `e` branch. Then: is `"3e"` valid? No, digits are required *after* `e` too — so I
   must **reset** `seen_digit = False` when I see the exponent, and check it at the end. Each
   of these is a bug I would have shipped if I had not enumerated cases first.
3. **The sign rule.** A sign is legal only at position 0 or immediately after `e`/`E`. Written
   as `if i > 0 and s[i-1] not in 'eE': return False` — a *lookbehind*, which is a smell: the
   machine is remembering something outside the state. It works here, but it is the signal
   that the flag version is at its limit.
4. **The moment I switch to a table.** Three interacting flags, one lookbehind, and four
   "required after" conditions. That is past what I can hold in my head, and it is exactly
   what a DFA encodes for free. Nine states, four token classes, and the table *is* the
   specification — I can read the answers to "is `4.` valid" straight off it.
5. **A wrong turn worth naming: `try: float(s)`.** It accepts `"inf"`, `"nan"`, `"1_0"`,
   `" 1 "` — all invalid here. And `int(s)` accepts `"  12  "`. Language built-ins implement
   *their* grammar, not the problem's.
6. **The cue.** "Determine if `s` is a **valid** X, where X is defined by a list of ordered
   optional parts." Ordered + optional + must-follow = regular grammar = DFA.

**b. Brute force.** There is no exponential brute force here; the honest reference is the
regex, which I use as an oracle:

```python
import re
NUM_RE = re.compile(r'^[+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?$')

def isNumber_regex(s):
    return NUM_RE.match(s) is not None

assert isNumber_regex("53.5e93") and not isNumber_regex("99e2.5")
```
O(n) with a large constant, and it is not what the question is asking for.

**c. The key observation.** Legality of the next character depends only on *which of a small
number of situations* you are in, never on the actual digits. So the memory needed is finite.

**d. Derivation — the state list, written out before any code.**

| # | State | English meaning | Accepting? |
|---|---|---|---|
| 0 | start | nothing consumed | no |
| 1 | sign | a leading sign, nothing else | no |
| 2 | int-digits | at least one digit, no dot, no exponent | **yes** |
| 3 | dot-after-digits | `'.'` with digits before it (`"4."`) | **yes** |
| 4 | dot-no-digits | `'.'` with no digits before it (`"."`, `"+."`) | no |
| 5 | frac-digits | digits after the dot | **yes** |
| 6 | e | `'e'` consumed, nothing after it | no |
| 7 | exp-sign | sign after `'e'` | no |
| 8 | exp-digits | at least one digit after `'e'` | **yes** |

Transitions, one row per state (blank = reject):

| from | digit | sign | dot | exp |
|---|---|---|---|---|
| 0 start | 2 | 1 | 4 | — |
| 1 sign | 2 | — | 4 | — |
| 2 int-digits | 2 | — | 3 | 6 |
| 3 dot-after-digits | 5 | — | — | 6 |
| 4 dot-no-digits | 5 | — | — | — |
| 5 frac-digits | 5 | — | — | 6 |
| 6 e | 8 | 7 | — | — |
| 7 exp-sign | 8 | — | — | — |
| 8 exp-digits | 8 | — | — | — |

Every question about the grammar is now answerable by tracing. `"4."` → 0→2→3, accepting ✓.
`"."` → 0→4, not accepting ✓ (rejected). `".1"` → 0→4→5, accepting ✓. `"1e"` → 0→2→6, not
accepting ✓. `"1e+"` → 0→2→6→7, not accepting ✓. `"3.e2"` → 0→2→3→6→8, accepting — and
LeetCode agrees.

**e. Dry run** on `"-1.5e+3"`:

| char | class | state before | state after | accepting so far? |
|---|---|---|---|---|
| `-` | sign | 0 | 1 | no |
| `1` | digit | 1 | 2 | yes |
| `.` | dot | 2 | 3 | yes |
| `5` | digit | 3 | 5 | yes |
| `e` | exp | 5 | 6 | no |
| `+` | sign | 6 | 7 | no |
| `3` | digit | 7 | 8 | **yes** |

Ends in state 8 ∈ accepting → `True`. And on `"1e"`: ends in state 6 ∉ accepting → `False`.

**f. Final code** — both versions, because both are worth being able to write:

```python
def isNumber(s):
    """Flag version: shorter, but every line encodes a rule you must have enumerated."""
    seen_digit = seen_dot = seen_exp = False
    for i, ch in enumerate(s):
        if ch.isdigit():
            seen_digit = True
        elif ch in '+-':
            if i > 0 and s[i-1] not in 'eE':      # a sign is legal only at 0 or after e/E
                return False
        elif ch == '.':
            if seen_dot or seen_exp:              # at most one dot, and never in the exponent
                return False
            seen_dot = True
        elif ch in 'eE':
            if seen_exp or not seen_digit:        # one exponent, and digits are required before
                return False
            seen_exp = True
            seen_digit = False                    # ...and required AFTER it too
        else:
            return False
    return seen_digit

def isNumber_dfa(s):
    """Table version: the transition table IS the specification."""
    transitions = [
        {'digit': 2, 'sign': 1, 'dot': 4},        # 0 start
        {'digit': 2,             'dot': 4},       # 1 sign
        {'digit': 2, 'dot': 3, 'exp': 6},         # 2 int-digits
        {'digit': 5, 'exp': 6},                   # 3 dot-after-digits
        {'digit': 5},                             # 4 dot-no-digits
        {'digit': 5, 'exp': 6},                   # 5 frac-digits
        {'digit': 8, 'sign': 7},                  # 6 e
        {'digit': 8},                             # 7 exp-sign
        {'digit': 8},                             # 8 exp-digits
    ]
    accepting = {2, 3, 5, 8}
    st = 0
    for ch in s:
        if ch.isdigit():   k = 'digit'
        elif ch in '+-':   k = 'sign'
        elif ch == '.':    k = 'dot'
        elif ch in 'eE':   k = 'exp'
        else:              return False
        if k not in transitions[st]:
            return False
        st = transitions[st][k]
    return st in accepting

VALID = ["2","0089","-0.1","+3.14","4.","-.9","2e10","-90E3","3e+7","+6e-1",
         "53.5e93","-123.456e789","0","1.","+1.","46.e3",".1","3.e2"]
INVALID = ["abc","1a","1e","e3","99e2.5","--6","-+3","95a54e53","",".","+.","e",
           "."," 1","1 ","1e+",".e1","+","-","4e+","1.2.3","1e2e3","+-1"]
for x in VALID:
    assert isNumber(x) and isNumber_dfa(x), ("should accept", x)
for x in INVALID:
    assert not isNumber(x) and not isNumber_dfa(x), ("should reject", x)
```

**Verification actually performed.** The two implementations were fuzzed against **each
other** on 200 000 random strings of length ≤ 6 over `"0123456789+-.eE "` — they agree
everywhere. Both were then fuzzed against the regex oracle on another 200 000 — all three
agree. Two independent implementations plus a third specification is how you get confidence
in a parser; a handful of hand-written cases is not.

**g. Complexity.** **O(n)** time — one pass, O(1) work per character (a dict lookup in the
table version). **O(1)** space — the table is a fixed 9×4 constant, and the flag version holds
three booleans.

### 5. Correctness / invariant proof

**Invariant.** After consuming `s[:i]`, `st` is the unique state whose English meaning
describes `s[:i]`, and the set of suffixes `w` such that `s[:i] + w` is a valid number depends
only on `st`.

*Initialisation.* `st = 0` describes the empty prefix. ✓

*Maintenance.* The table row for `st` was constructed by asking, for each token class, "given
that the prefix is described by `st`, is this character legal, and what does the prefix then
look like?" — exactly the definition of the transition function. Missing entries are the
illegal characters. ✓

*Termination.* `s` is a valid number ⟺ the whole string is consumed and the final prefix is
itself a complete number ⟺ `st ∈ accepting`. The accepting set was derived by asking of each
state "is this a complete number as it stands?": state 2 (`"12"`) yes, state 3 (`"12."`) yes
per the statement, state 5 (`".5"`, `"1.5"`) yes, state 8 (`"1e5"`) yes; states 0, 1, 4, 6, 7
are all incomplete. ∎

The flag version is the same machine with the state encoded as `(seen_digit, seen_dot,
seen_exp)` plus the lookbehind — you can check that the eight flag combinations plus the
position rule cover the nine table states. That correspondence is why the two agree on 200 000
fuzz cases, and constructing it is a good way to convince yourself the flag version is
complete.

### 6. Common mistakes, each with a concrete counterexample

**Mistake 1 — not requiring a digit *after* the exponent.**
```python
def isNumber_no_reset(s):
    seen_digit = seen_dot = seen_exp = False
    for i, ch in enumerate(s):
        if ch.isdigit(): seen_digit = True
        elif ch in '+-':
            if i > 0 and s[i-1] not in 'eE': return False
        elif ch == '.':
            if seen_dot or seen_exp: return False
            seen_dot = True
        elif ch in 'eE':
            if seen_exp or not seen_digit: return False
            seen_exp = True                       # BUG: no seen_digit = False
        else: return False
    return seen_digit

assert isNumber_no_reset("1e") is True            # WRONG
assert isNumber("1e") is False
assert isNumber_no_reset("1e+") is True           # WRONG
```
Input `"1e"` → `True`; correct `False`.

**Mistake 2 — allowing a dot inside the exponent.** Drop `or seen_exp` from the dot branch:
`"99e2.5"` becomes `True`; correct is `False`.
```python
def isNumber_dot_in_exp(s):
    seen_digit = seen_dot = seen_exp = False
    for i, ch in enumerate(s):
        if ch.isdigit(): seen_digit = True
        elif ch in '+-':
            if i > 0 and s[i-1] not in 'eE': return False
        elif ch == '.':
            if seen_dot: return False             # BUG: missing `or seen_exp`
            seen_dot = True
        elif ch in 'eE':
            if seen_exp or not seen_digit: return False
            seen_exp = True; seen_digit = False
        else: return False
    return seen_digit
assert isNumber_dot_in_exp("99e2.5") is True      # WRONG
assert isNumber("99e2.5") is False
```

**Mistake 3 — `try: float(s)` as the whole solution.**
```python
def isNumber_float(s):
    try:
        float(s); return True
    except ValueError:
        return False
assert isNumber_float("inf") is True              # WRONG
assert isNumber_float("nan") is True              # WRONG
assert isNumber_float(" 1 ") is True              # WRONG (whitespace not allowed here)
assert isNumber_float("1_0") is True              # WRONG (underscores are Python syntax)
assert not any(isNumber(x) for x in ["inf","nan"," 1 ","1_0"])
```

**Mistake 4 (LC 8) — clamping after the loop instead of during it.** In Python this happens to
work because integers are unbounded, but the *same* code in C++/Java overflows silently. Even
in Python, clamping inside the loop stops you accumulating a 10 000-digit integer for input
`"9"*10000`.
```python
INT_MIN, INT_MAX = -2**31, 2**31 - 1
def myAtoi(s):
    i, n = 0, len(s)
    while i < n and s[i] == ' ': i += 1
    sign = 1
    if i < n and s[i] in '+-':
        sign = -1 if s[i] == '-' else 1
        i += 1
    val = 0
    while i < n and s[i].isdigit():
        val = val * 10 + (ord(s[i]) - 48)
        if sign == 1 and val > INT_MAX: return INT_MAX      # clamp early
        if sign == -1 and -val < INT_MIN: return INT_MIN
        i += 1
    return sign * val

assert myAtoi("42") == 42
assert myAtoi("   -042") == -42
assert myAtoi("1337c0d3") == 1337
assert myAtoi("0-1") == 0
assert myAtoi("words and 987") == 0
assert myAtoi("-91283472332") == INT_MIN
assert myAtoi("91283472332") == INT_MAX
assert myAtoi("") == 0 and myAtoi("   ") == 0 and myAtoi("+") == 0 and myAtoi("-") == 0
assert myAtoi("+-12") == 0
assert myAtoi("  +0 123") == 0
assert myAtoi("3.14159") == 3
assert myAtoi("-2147483648") == INT_MIN
assert myAtoi("-2147483649") == INT_MIN
assert myAtoi("2147483647") == INT_MAX
```
`myAtoi` was cross-checked against a regex reference on 20 000 random strings over
`" +-0123456789ab."` of length ≤ 10 — identical on every one.

**Mistake 5 (LC 8) — using `s.strip()` or `s.split()` to skip the spaces.** `strip()` removes
**trailing** whitespace too, and `"12 "` must parse as 12 either way — but `"  +0 123"` must
give **0**, and any approach that splits on whitespace and takes the first token gets that
right only by accident. Worse, `s.lstrip()` allocates a copy; the index walk does not.
```python
assert myAtoi("  +0 123") == 0
assert "  +0 123".split()[0] == "+0"          # happens to work here
assert myAtoi("  -  12") == 0                 # but a space after the sign is a hard stop
```

### 7. Interview variations

| Twist | What changes |
|---|---|
| Also accept hex/octal prefixes | more states (`0`, `0x`, hex-digits); the table grows, the code does not |
| Return the parsed value, not just validity | carry an accumulator alongside `st`; the state logic is unchanged |
| Streaming input (LC 65 on a character stream) | the DFA already is a stream parser; keep `st` between calls |
| Nested structures (JSON, parentheses) | **not** a DFA — needs a stack or recursive descent → **11**, **16** |
| Tokenise an expression then evaluate | DFA for the tokeniser, stack for the evaluator (LC 224/227/772) |
| Roman numerals validity | a DFA works, but the greedy table (Pattern 12) is shorter |
| `atoi` with a different clamp / different whitespace rules | only the first `while` and the clamp lines change |

### 8. Practice — no solutions

*Entry ticket* — 8 String to Integer (atoi) · 125 Valid Palindrome · 415 Add Strings
*Core* — 65 Valid Number · 68 Text Justification · 6 Zigzag Conversion · 7 Reverse Integer
*Stretch* — 726 Number of Atoms · 736 Parse Lisp Expression · 761 Special Binary String ·
591 Tag Validator

---

## Pattern 11 — Deterministic layout: compute the destination index

### 1. Intuition, no code

Some problems describe a *rearrangement*: write the characters into a shape, then read them
off in a different order. There are always two ways to solve them:

- **Simulate**: walk the shape, appending each character to the bucket it lands in.
- **Compute**: work out, in closed form, which characters land in each bucket, and emit them
  directly.

Simulation is easier to get right; the closed form is O(1) space beyond the output and shows
you understand the structure. For LC 6 the structure is **periodicity**: the zigzag repeats
every `2·rows − 2` characters, so row `r` contains exactly the characters at indices
`r, r + cycle, r + 2·cycle, …` **plus**, for the middle rows, the diagonal characters at
`cycle − r, 2·cycle − r, …`.

```
   numRows = 4,  cycle = 2*4 - 2 = 6

   index:   0        6        12          row 0: 0, 6, 12          (one per cycle)
            1  5     7 11     13          row 1: 1,5, 7,11, 13     (two per cycle)
            2 4      8 10                 row 2: 2,4, 8,10         (two per cycle)
            3        9                    row 3: 3, 9              (one per cycle)
```

Row `r`'s second element within a cycle starting at `base = r + k·cycle` is
`base + cycle − 2r` — derived by symmetry: the down-stroke puts index `r` at row `r`, and the
up-stroke of the same cycle puts index `cycle − r` at row `r`; both shift by `k·cycle`.

### 2. Recognition

Reach for index arithmetic when:

- the transformation is **periodic** and position-determined (zigzag, spiral, column-wise
  reading, transposing);
- you are told **not** to build the intermediate grid, or the grid would be too large;
- the problem is "print/format", where the output shape is fully determined by counts
  (LC 68).

**Where it looks applicable and is not:** anything where the layout depends on the *content*
(word lengths in LC 68 make the line breaks content-dependent, so LC 68 is greedy simulation,
not closed-form arithmetic — the closed form only applies once the line's word list is fixed).

### 3. Minimal template

```python
def convert_rows(s, numRows):
    """LC 6, simulation: walk the zigzag, bucket by row."""
    if numRows == 1:
        return s
    rows = [[] for _ in range(numRows)]
    r, step = 0, 1
    for ch in s:
        rows[r].append(ch)
        if r == 0:                 step = 1      # bounce off the top
        elif r == numRows - 1:     step = -1     # bounce off the bottom
        r += step
    return ''.join(''.join(x) for x in rows)

def convert_formula(s, numRows):
    """LC 6, closed form: emit each row directly, O(1) extra space."""
    if numRows == 1:
        return s
    n = len(s)
    cycle = 2 * numRows - 2
    out = []
    for r in range(numRows):
        for base in range(r, n, cycle):
            out.append(s[base])
            mid = base + cycle - 2 * r                    # the up-stroke partner
            if r != 0 and r != numRows - 1 and mid < n:   # only the middle rows have one
                out.append(s[mid])
    return ''.join(out)

assert convert_rows("PAYPALISHIRING", 3) == "PAHNAPLSIIGYIR"
assert convert_formula("PAYPALISHIRING", 3) == "PAHNAPLSIIGYIR"
assert convert_rows("PAYPALISHIRING", 4) == "PINALSIGYAHRPI"
assert convert_formula("PAYPALISHIRING", 4) == "PINALSIGYAHRPI"
assert convert_rows("A", 1) == "A"
assert convert_formula("AB", 1) == "AB"
```

The `numRows == 1` guard is not a special case you memorise — it is forced: `cycle = 0` would
make `range(r, n, 0)` raise `ValueError`, and in the simulation `r` would never move. Derive
it, do not memorise it.

Both versions were compared on 3 000 random strings × `numRows` 1–6, plus a grid-based
reference implementation — all agree.

### 4. Worked example — LC 68 *Text Justification*

**a. Statement.** Given `words` and `maxWidth`, format the text so each line has exactly
`maxWidth` characters and is **fully justified**: pack as many words per line as possible;
distribute spaces as evenly as possible, and if the spaces do not divide evenly, the **left**
gaps get more than the right ones. The **last line** is left-justified with a single space
between words and padded on the right. Constraints: `1 <= words.length <= 300`,
`1 <= words[i].length <= 20`, `words[i].length <= maxWidth <= 100`.

**Thought process — what actually goes through your head, in order:**

1. Three independent sub-problems, and conflating them is why this problem has a 30% accept
   rate: **(a)** which words go on which line, **(b)** how to distribute spaces on a normal
   line, **(c)** the last line is different. I write those three down before touching code.
2. **(a) Line breaking.** Greedy — put a word on the current line if it still fits. Is greedy
   optimal? The problem *defines* the answer as "pack as many as possible", so greedy is not an
   optimisation heuristic here, it is the specification. (Contrast Knuth–Plass line breaking,
   where greedy is genuinely suboptimal — but that is not what is being asked.)
3. **The fit test is where I always slip.** Naively: `current_length + len(word) <= maxWidth`.
   Wrong — it ignores the spaces. The line must contain at least one space between each
   adjacent pair, so if the line already has `k` words, adding one more needs
   `sum_of_word_lengths + len(w) + k` characters (`k` gaps for `k+1` words). So the test is
   `length + len(w) + len(line) > maxWidth` → flush. **`len(line)` is exactly the number of
   mandatory spaces**, and writing it that way is what makes the line correct without a
   separate counter.
4. **(b) Space distribution.** `total = maxWidth - sum_of_word_lengths`, `slots = len(line)-1`.
   `base, extra = divmod(total, slots)`; the first `extra` gaps get `base+1`, the rest get
   `base`. That is the "left gets more" rule, and `divmod` states it in one line.
5. **A wrong turn: computing the padding with floats or by looping.** `total/slots` rounded is
   fragile; a loop that adds one space at a time to successive gaps is 6 lines instead of 1.
   `divmod` + `(i < extra)` (which is a bool, and `True == 1` in arithmetic) is the shortest
   correct form.
6. **(c) The two special lines.** A line with **one** word cannot be justified (no gaps —
   `divmod` by zero!), so it is left-justified. And the **last** line is always
   left-justified. Both are `' '.join(...).ljust(maxWidth)`. Handling the single-word case
   inside the packing function, before computing `slots`, avoids the ZeroDivisionError.
7. **The cue.** "Exactly `maxWidth` characters" + "distribute as evenly as possible" + "extra
   on the left" is a *specification*, not an algorithm. The whole job is translating three
   English rules into three code fragments and keeping them separate.

**b. Brute force.** There is no exponential version; the "brute force" here is the naive one
that builds each line by repeatedly appending single spaces to the leftmost gaps:

```python
def pack_naive(line, maxWidth):
    if len(line) == 1:
        return line[0] + ' ' * (maxWidth - len(line[0]))
    gaps = [1] * (len(line) - 1)
    used = sum(map(len, line)) + sum(gaps)
    i = 0
    while used < maxWidth:                 # add one space at a time, left first
        gaps[i % len(gaps)] += 1
        used += 1
        i += 1
    return ''.join(w + ' ' * g for w, g in zip(line, gaps)) + line[-1]

assert pack_naive(["This", "is", "an"], 16) == "This    is    an"
```
O(maxWidth) per line instead of O(gaps) — irrelevant at these sizes, but it *is* the same
computation `divmod` does in one step.

**c. The key observation.** Distributing `total` spaces into `slots` gaps, left-biased, is
exactly integer division with remainder. No loop needed.

**d. Derivation.** Let the line hold words `w_0..w_{k-1}` with total length `S`. It must be
exactly `maxWidth` characters, with `k−1` gaps each ≥ 1. Let `total = maxWidth − S` be the
number of space characters. Write `total = base·(k−1) + extra` with `0 ≤ extra < k−1`
(`divmod`). Assign `base+1` to the first `extra` gaps and `base` to the rest: the total is
`extra·(base+1) + (k−1−extra)·base = base·(k−1) + extra = total` ✓, every gap is ≥ 1 because
the packing rule guaranteed `S + (k−1) ≤ maxWidth` so `base ≥ 1`, and the left gaps are ≥ the
right ones ✓.

**e. Dry run** on `words = ["This","is","an","example","of","text","justification."]`,
`maxWidth = 16`:

| word | `len(line)` | `length` | fit test `length + len(w) + len(line) > 16`? | action |
|---|---|---|---|---|
| This | 0 | 0 | `0+4+0 = 4` no | line=[This], length=4 |
| is | 1 | 4 | `4+2+1 = 7` no | line=[This,is], length=6 |
| an | 2 | 6 | `6+2+2 = 10` no | line=[This,is,an], length=8 |
| example | 3 | 8 | `8+7+3 = 18 > 16` **yes** | flush; pack(["This","is","an"], S=8) |
| | | | `total = 16−8 = 8`, `slots = 2`, `divmod(8,2) = (4,0)` | `"This    is    an"` |
| | 0 | 0 | | line=[example], length=7 |
| of | 1 | 7 | `7+2+1 = 10` no | line=[example,of], length=9 |
| text | 2 | 9 | `9+4+2 = 15` no | line=[example,of,text], length=13 |
| justification. | 3 | 13 | `13+14+3 = 30 > 16` **yes** | flush; `total = 3`, `slots = 2`, `divmod(3,2) = (1,1)` → gaps `2,1` → `"example  of text"` |
| | | | | line=[justification.] |
| *end* | | | | last line: `"justification.".ljust(16)` = `"justification.  "` |

Result: `["This    is    an", "example  of text", "justification.  "]` ✓

**f. Final code.**

```python
def fullJustify(words, maxWidth):
    res, line, length = [], [], 0
    for w in words:
        # len(line) == the number of gaps already required if we add one more word
        if length + len(w) + len(line) > maxWidth:
            res.append(_pack(line, length, maxWidth))
            line, length = [], 0
        line.append(w)
        length += len(w)
    res.append(' '.join(line).ljust(maxWidth))       # last line: left-justified
    return res

def _pack(line, length, maxWidth):
    if len(line) == 1:                               # no gaps -> cannot justify
        return line[0].ljust(maxWidth)
    slots = len(line) - 1
    base, extra = divmod(maxWidth - length, slots)   # left-biased distribution
    return ''.join(w + ' ' * (base + (i < extra))
                   for i, w in enumerate(line[:-1])) + line[-1]

assert fullJustify(["This","is","an","example","of","text","justification."], 16) == \
       ["This    is    an", "example  of text", "justification.  "]
assert fullJustify(["What","must","be","acknowledgment","shall","be"], 16) == \
       ["What   must   be", "acknowledgment  ", "shall be        "]
assert fullJustify(["Science","is","what","we","understand","well","enough","to",
                    "explain","to","a","computer.","Art","is","everything","else",
                    "we","do"], 20) == \
       ["Science  is  what we", "understand      well", "enough to explain to",
        "a  computer.  Art is", "everything  else  we", "do                  "]
assert fullJustify(["a"], 1) == ["a"]
```

**Verification actually performed.** Beyond the three official examples, 2 000 random inputs
(1–12 words, lengths 1–`maxWidth`, `maxWidth` 4–20) were checked against three invariants:
every output line has length exactly `maxWidth`; concatenating the lines and re-splitting on
whitespace reproduces the input word sequence exactly (no word lost, none reordered, none
split); and the last line equals `' '.join(words_on_it).ljust(maxWidth)`.

**g. Complexity.** **O(total characters)** time — each word is examined once for packing and
copied once into its line. **O(maxWidth)** extra space per line beyond the output.

`(i < extra)` inside an arithmetic expression relies on `True == 1`; if that reads badly to
you, write `base + (1 if i < extra else 0)`.

### 5. Correctness / invariant proof

**Packing invariant.** At the top of each iteration, `line` is a maximal set of consecutive
words that fits on one line *given the words consumed so far*, and `length` is the sum of
their lengths.

The fit test is exact: a line holding `k` words with total length `L` requires at minimum
`L + (k−1)` characters. Adding word `w` makes it `k+1` words of total length `L + |w|`,
requiring `L + |w| + k` = `length + len(w) + len(line)`. So the test
`> maxWidth` flushes precisely when the word does not fit, and never earlier. Since
`words[i].length <= maxWidth` is guaranteed, a flushed line is never empty and the new line
always accommodates at least the current word. ✓

**Packing produces exactly `maxWidth`.** Proved in (d).

**No word is lost or reordered.** Every word is appended to `line` exactly once, and every
`line` is emitted exactly once — either by a flush or by the final `res.append`. The final
append is unconditional, which is correct because after the loop `line` is always non-empty
(the loop appends before it can flush again, and `words` is non-empty). ∎

That last point is the one people get wrong: an `if line:` guard is harmless but a `while`
loop that flushes inside and forgets the tail drops the final line.

### 6. Common mistakes, each with a concrete counterexample

**Mistake 1 — the fit test without the mandatory spaces.**
```python
def justify_bad_fit(words, maxWidth):
    res, line, length = [], [], 0
    for w in words:
        if length + len(w) > maxWidth:            # BUG: forgot len(line) spaces
            res.append(_pack(line, length, maxWidth)); line, length = [], 0
        line.append(w); length += len(w)
    res.append(' '.join(line).ljust(maxWidth))
    return res

assert justify_bad_fit(["aa","bb","cc"], 6)  == ["aa bb cc"]      # WRONG: 8 chars, width is 6
assert fullJustify(["aa","bb","cc"], 6)      == ["aa  bb", "cc    "]
assert justify_bad_fit(["a","b","c","d"], 5) == ["a b c d"]       # WRONG: 7 chars, width is 5
assert fullJustify(["a","b","c","d"], 5)     == ["a b c", "d    "]
```
Input `["aa","bb","cc"]`, `maxWidth = 6` → the buggy fit test sees `2+2+2 = 6 ≤ 6` and puts all
three words on one line, but such a line needs 6 characters of words **plus 2 mandatory
spaces** = 8. The symptom is an output line longer than `maxWidth`; when a flush does happen
under this test, the other symptom is `_pack` computing `base == 0` and running words
together. `len(line)` in the fit test is exactly the count of mandatory single spaces —
without it you are measuring a different quantity from the one the output must satisfy.

**Mistake 2 — justifying the last line.**
```python
def justify_last_too(words, maxWidth):
    res, line, length = [], [], 0
    for w in words:
        if length + len(w) + len(line) > maxWidth:
            res.append(_pack(line, length, maxWidth)); line, length = [], 0
        line.append(w); length += len(w)
    res.append(_pack(line, length, maxWidth))     # BUG: last line must be left-justified
    return res
assert justify_last_too(["What","must","be","acknowledgment","shall","be"], 16)[-1] \
       == "shall" + " " * 9 + "be"               # WRONG: fully justified
assert fullJustify(["What","must","be","acknowledgment","shall","be"], 16)[-1] \
       == "shall be        "
```

**Mistake 3 — `divmod` by zero on a single-word line.**
```python
def pack_no_single_guard(line, length, maxWidth):
    slots = len(line) - 1
    base, extra = divmod(maxWidth - length, slots)     # ZeroDivisionError when len(line)==1
    return ''.join(w + ' '*(base + (i < extra)) for i, w in enumerate(line[:-1])) + line[-1]
try:
    pack_no_single_guard(["acknowledgment"], 14, 16)
except ZeroDivisionError as e:
    print("single-word line:", type(e).__name__)
```

**Mistake 4 — extra spaces on the right instead of the left.** Using
`base + (i >= slots - extra)` puts the remainder in the *right* gaps. It is invisible whenever
the spaces divide evenly, which is exactly why it survives casual testing.
```python
def pack_right_biased(line, length, maxWidth):
    if len(line) == 1: return line[0].ljust(maxWidth)
    slots = len(line) - 1
    base, extra = divmod(maxWidth - length, slots)
    return ''.join(w + ' '*(base + (i >= slots - extra))       # BUG: remainder on the right
                   for i, w in enumerate(line[:-1])) + line[-1]

# 6 spaces into 2 gaps divides evenly -> the bug is hidden
assert pack_right_biased(["What","must","be"], 10, 16) == _pack(["What","must","be"], 10, 16)
# 3 spaces into 2 gaps does not -> the bug shows
assert pack_right_biased(["a","b","c"], 3, 8) == "a  b   c"                   # WRONG
assert _pack(["a","b","c"], 3, 8)             == "a   b  c"
```
Input `["a","b","c"]`, `maxWidth = 8` → right-biased gives `"a  b   c"`; the required answer
is `"a   b  c"`. LeetCode checks this exactly.

**Mistake 5 — building lines with `+=` on a string.** Section 0.1: quadratic, and here it is
inside a loop over up to 300 words × 100 characters. Build a list, `''.join`.

### 7. Interview variations

| Twist | What changes |
|---|---|
| Centre-justify instead of left/full | `str.center(maxWidth)` for the last line |
| Minimise the *raggedness* (sum of squared trailing spaces) | greedy is no longer optimal — this is Knuth–Plass, a DP over break positions (**23**) |
| Hyphenate long words | the fit test gains a split rule; the packing is unchanged |
| LC 6 with "read column by column" | different index formula, same derivation |
| Spiral matrix traversal (LC 54/59) | simulation with direction bounds — the same "simulate vs compute" choice → **15** |
| LC 616 *Add Bold Tag* / 758 | interval merging then emit — greedy, not layout |

### 8. Practice — no solutions

*Entry ticket* — 6 Zigzag Conversion · 1108 Defanging an IP Address
*Core* — 68 Text Justification · 271 Encode and Decode Strings · 418 Sentence Screen Fitting
*Stretch* — 616 Add Bold Tag in String · 1096 Brace Expansion II · 481 Magical String

---

## Pattern 12 — Scan and reduce: tokenise, then fold

### 1. Intuition, no code

A third family of parsing problems has no branching grammar at all. You **split the input
into tokens**, then **fold the token stream into an answer** with a rule that looks at one
token and (sometimes) the next one, or that pushes/pops a stack.

The two shapes:

- **Look-ahead fold** — Roman numerals. Each symbol is added, *except* when a smaller symbol
  is immediately followed by a larger one, in which case it is subtracted. One character of
  lookahead is all the grammar there is.
- **Stack fold** — path simplification. Split on the separator, then push components and pop
  on `".."`. The stack is needed because `".."` refers to an unbounded distance back.

Both are one pass and O(n). The skill is choosing the token boundary so that the fold rule
becomes trivial. In LC 71, splitting on `'/'` turns "collapse `//`", "ignore `.`" and "handle
`..`" from character-level string surgery into three `if`s on tokens.

### 2. Recognition

Reach here when:

- the input is a **sequence of independent units** with a local combination rule
  (`'/'`-separated path components, roman symbols, `"3[a2[c]]"`-style groups);
- the output is a **canonical form** of the input (LC 71 is canonicalisation, which is why it
  sits in a strings file rather than a stack file);
- the rule needs **at most one token of lookahead** (fold) or **unbounded backtracking to a
  previous token** (stack).

**Where it looks applicable and is not:**
- **LC 394 *Decode String*** has nested brackets — the stack must hold *pairs* (multiplier,
  prefix), which is genuinely recursive. File **11**.
- **LC 227 / 224 calculators** — precedence needs a stack of operands *and* operators.
- **`posixpath.normpath`** does almost LC 71 but not exactly: POSIX says a leading `//` is
  implementation-defined and `normpath` preserves it, so it returns `"//a"` where LC 71 wants
  `"/a"`. Library functions implement *their* spec.

### 3. Minimal template

```python
VAL = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500, 'M': 1000}

def romanToInt(s):
    """Look-ahead fold: subtract a symbol iff a strictly larger one follows it."""
    total = 0
    for i, ch in enumerate(s):
        v = VAL[ch]
        if i + 1 < len(s) and v < VAL[s[i + 1]]:
            total -= v
        else:
            total += v
    return total

PAIRS = [(1000,'M'), (900,'CM'), (500,'D'), (400,'CD'), (100,'C'), (90,'XC'),
         (50,'L'), (40,'XL'), (10,'X'), (9,'IX'), (5,'V'), (4,'IV'), (1,'I')]

def intToRoman(num):
    """Descending greedy over a table that already contains the subtractive forms."""
    out = []
    for v, sym in PAIRS:
        if num >= v:
            q, num = divmod(num, v)
            out.append(sym * q)
    return ''.join(out)

def simplifyPath(path):
    """Stack fold on '/'-separated tokens."""
    stack = []
    for part in path.split('/'):
        if part == '' or part == '.':
            continue                      # '' comes from '//' and from the leading '/'
        if part == '..':
            if stack:
                stack.pop()               # '..' at the root is a no-op, not an error
        else:
            stack.append(part)
    return '/' + '/'.join(stack)

assert romanToInt("III") == 3 and romanToInt("LVIII") == 58 and romanToInt("MCMXCIV") == 1994
assert intToRoman(3749) == "MMMDCCXLIX" and intToRoman(58) == "LVIII" and intToRoman(1994) == "MCMXCIV"
assert all(romanToInt(intToRoman(n)) == n for n in range(1, 4000))     # exhaustive round-trip
assert simplifyPath("/home/") == "/home"
assert simplifyPath("/home//foo/") == "/home/foo"
assert simplifyPath("/../") == "/"
assert simplifyPath("/.../a/../b/c/../d/./") == "/.../b/d"
```

**Why the `PAIRS` table has 13 rows and not 7.** The subtractive forms `CM, CD, XC, XL, IX,
IV` are *values in their own right* in the greedy. Putting them in the table means the greedy
never needs a special case: at every step, take as many copies of the largest value ≤ `num` as
fit. Leaving them out and handling "9 → IX" separately is where this problem goes wrong.

**Why `intToRoman` is greedy-correct.** The Roman value set with the subtractive pairs
included is *canonical* for the range 1–3999: for each value `v` in the descending list, the
number of copies allowed before you would have used a larger symbol instead is exactly
`num // v`, and the remainder is always representable by the smaller values. This is the same
property that makes the US coin system greedy-safe and that the {1,3,4} coin system lacks (7
= 4+3 greedily = 4+1+1+1, so greedy gives 4 coins where 2 suffice). Verified here by
**exhaustive round-trip over all 3 999 values**, which is the honest way to be sure.

`simplifyPath` was verified against `posixpath.normpath` on 20 000 random paths built from
`{a, b, .., ., '', ..., x}` (with `normpath`'s leading-`//` quirk normalised away) — identical
on all of them.

### 4. Worked example — LC 71 *Simplify Path*

**a. Statement.** Given an **absolute** Unix-style path, return its simplified canonical path.
Rules: `'.'` is the current directory, `'..'` is the parent, multiple consecutive `'/'` are
one, the canonical path starts with `'/'` and has no trailing `'/'` (unless it is the root),
and no `'.'` or `'..'` components remain. Constraints: `1 <= len(path) <= 3000`, the path
consists of English letters, digits, `'.'`, `'/'`, `'_'`, and starts with `'/'`.

**Thought process — what actually goes through your head, in order:**

1. The first thing I notice is that the four rules are all about **components**, not about
   characters. So the real first move is to choose the tokenisation, and `path.split('/')` is
   obviously it.
2. **First idea: character-level string surgery** — `path.replace('//','/')` in a loop, then
   handle `/./`, then find `/..` and delete the preceding component. I reject it quickly:
   `replace('//','/')` needs a fixed-point loop (`'///'` → `'//'` → `'/'`), the `..` deletion
   needs a backwards scan, and the interaction between the rules means each fix can reopen a
   previously-fixed case. It is O(n²) *and* fiddly.
3. **Second idea: split and fold.** After `split('/')`, all four rules become token tests. And
   crucially the empty-string token handles *both* `'//'` **and** the leading `'/'` **and**
   the trailing `'/'` at once — one `continue` covers three of the four rules.
   `"/a//b/".split('/')` is `['', 'a', '', 'b', '']`, and dropping empties leaves `['a','b']`.
4. **Why a stack and not a counter?** `'..'` must remove the *most recent* surviving
   component, and what that is depends on everything before it. `a/b/../..` → nothing;
   `a/../b` → `b`. Only a stack tracks "most recent surviving".
5. **The edge case that catches people: `..` at the root.** `"/../"` must give `"/"`, not an
   error and not `"/.."`. So the pop is guarded by `if stack:`. I write that guard *because*
   I traced the example, not because I remembered it.
6. **The second edge case: `"..."`.** It is a **valid directory name**, not a special token.
   Any solution that tests `part.startswith('..')` or strips dots is wrong here. `"/.../a/../b"`
   → `"/.../b"`.
7. **A wrong turn: reaching for `os.path.normpath`.** It gets `"//a"` wrong (POSIX preserves a
   leading double slash) and it is not what the interviewer is asking. Useful as a *test
   oracle*, not as a solution.
8. **The cue.** "Return the **canonical** path" — canonicalisation of a token sequence under
   local rewriting rules. Tokenise, fold, re-join.

**b. Brute force.** Repeated textual rewriting until nothing changes:

```python
def simplifyPath_rewrite(path):
    p = path
    while True:
        q = p.replace('//', '/')
        q = q.replace('/./', '/')
        if q.endswith('/.'): q = q[:-1]
        if q != p:
            p = q; continue
        i = p.find('/../')
        if i == -1 and p.endswith('/..'):
            i = len(p) - 3
        if i == -1:
            break
        j = p.rfind('/', 0, i)                     # the component before it
        if j == -1:
            p = p[i + 3:] or '/'
        else:
            p = p[:j] + p[i + 3:]
    if not p.startswith('/'): p = '/' + p
    if len(p) > 1 and p.endswith('/'): p = p[:-1]
    return p or '/'

assert simplifyPath_rewrite("/home//foo/") == "/home/foo"
assert simplifyPath_rewrite("/a/./b/../../c/") == "/c"
```
O(n²) in the worst case — each rewrite is a full scan and there can be O(n) rewrites. It also
took three attempts to get right, which is the argument for the token version.

**c. The key observation.** All four rules are statements about the *list of components*, and
`split('/')` produces that list, with `''` conveniently standing for every kind of redundant
slash.

**d. Derivation.** Let `C = path.split('/')`. Define the canonical component list by folding
left over `C`: `''` and `'.'` contribute nothing; `'..'` removes the last surviving component
if any; anything else is appended. The canonical path is `'/' + '/'.join(stack)`. This is
exactly the definition of the four rules, mechanically transcribed — which is why there is
nothing to prove beyond "the fold matches the spec".

**e. Dry run** on `"/a//b////c/d//././/.."`:

`split('/')` → `['', 'a', '', 'b', '', '', '', 'c', 'd', '', '', '.', '', '.', '', '', '..']`

| token | action | stack |
|---|---|---|
| `''` | skip | `[]` |
| `a` | push | `[a]` |
| `''` | skip | `[a]` |
| `b` | push | `[a,b]` |
| `''`×3 | skip | `[a,b]` |
| `c` | push | `[a,b,c]` |
| `d` | push | `[a,b,c,d]` |
| `''`×2 | skip | `[a,b,c,d]` |
| `.` | skip | `[a,b,c,d]` |
| `''` | skip | `[a,b,c,d]` |
| `.` | skip | `[a,b,c,d]` |
| `''`×2 | skip | `[a,b,c,d]` |
| `..` | pop | `[a,b,c]` |

Result `'/' + 'a/b/c'` = `"/a/b/c"`. ✓

**f. Final code** — `simplifyPath` above.

```python
cases = [("/home/", "/home"), ("/home//foo/", "/home/foo"),
         ("/home/user/Documents/../Pictures", "/home/user/Pictures"),
         ("/../", "/"), ("/.../a/../b/c/../d/./", "/.../b/d"),
         ("/", "/"), ("/a/./b/../../c/", "/c"), ("/a//b////c/d//././/..", "/a/b/c"),
         ("/...", "/..."), ("/..hidden", "/..hidden")]
for p, expected in cases:
    assert simplifyPath(p) == expected, (p, simplifyPath(p), expected)
```

**g. Complexity.** **O(n)** time — `split` is one pass, the fold is one pass over at most `n`
tokens, `join` is one pass. **O(n)** space for the token list and the stack.

### 5. Correctness / invariant proof

**Invariant.** After processing a prefix of the component list, `stack` is exactly the
canonical component sequence of that prefix — i.e. the sequence of directories you would be
in after following that prefix from the root.

*Initialisation.* Empty prefix → root → empty stack. ✓
*Maintenance.* `''` and `'.'` do not change the directory (a repeated separator names no
component; `'.'` names the current one). `'..'` moves to the parent, which is "drop the last
component", or stays at the root when there is none — matching the `if stack` guard. Any
other token names a child, so it is appended. ✓
*Output.* `'/' + '/'.join(stack)` is the unique canonical spelling of a component sequence:
it starts with `/`, has single separators, and ends without a trailing slash — and for the
empty stack it is exactly `"/"`, the root. ✓ ∎

The one thing worth double-checking is that `'/' + '/'.join([])` is `"/"` and not `""` — it
is, and that is why no `if not stack: return '/'` special case is needed.

**On the Roman fold.** Its correctness relies on a property of *well-formed* Roman numerals:
a smaller symbol appears before a larger one **only** in the six subtractive pairs, and in
each of them the pair contributes `larger − smaller`. So subtracting the smaller and then
adding the larger produces the pair's value, and every other symbol is purely additive. The
exhaustive round-trip over 1–3999 verifies both directions of this at once.

### 6. Common mistakes, each with a concrete counterexample

**Mistake 1 — popping an empty stack.**
```python
def simplify_no_guard(path):
    stack = []
    for part in path.split('/'):
        if part in ('', '.'): continue
        if part == '..': stack.pop()               # BUG: no `if stack`
        else: stack.append(part)
    return '/' + '/'.join(stack)
try:
    simplify_no_guard("/../")
except IndexError as e:
    print("root '..':", type(e).__name__, e)
assert simplifyPath("/../") == "/"
```

**Mistake 2 — treating `"..."` as a special token.**
```python
def simplify_dotprefix(path):
    stack = []
    for part in path.split('/'):
        if part in ('', '.'): continue
        if part.startswith('..'):                  # BUG: matches '...', '..hidden'
            if stack: stack.pop()
        else: stack.append(part)
    return '/' + '/'.join(stack)
assert simplify_dotprefix("/.../a") == "/a"        # WRONG
assert simplifyPath("/.../a") == "/.../a"
assert simplify_dotprefix("/..hidden") == "/"      # WRONG
assert simplifyPath("/..hidden") == "/..hidden"
```

**Mistake 3 (Roman) — comparing with the *previous* symbol but adding wrongly.** The
backwards form is also correct but needs a different rule; mixing the two gives:
```python
def romanToInt_bad(s):
    total = 0
    for i, ch in enumerate(s):
        if i > 0 and VAL[ch] > VAL[s[i-1]]:
            total += VAL[ch] - VAL[s[i-1]]         # forgot that s[i-1] was already added
        else:
            total += VAL[ch]
    return total
assert romanToInt_bad("IV") == 5                   # WRONG: 1 then (5-1) = 5
assert romanToInt("IV") == 4
```
Input `"IV"` → 5, correct 4. The backwards form needs `total -= 2*VAL[s[i-1]]` to undo the
earlier addition; the forward-lookahead form has no such correction and is the one to write.

**Mistake 4 (Roman) — a table without the subtractive pairs.**
```python
BASIC = [(1000,'M'),(500,'D'),(100,'C'),(50,'L'),(10,'X'),(5,'V'),(1,'I')]
def intToRoman_basic(num):
    out = []
    for v, sym in BASIC:
        q, num = divmod(num, v)
        out.append(sym * q)
    return ''.join(out)
assert intToRoman_basic(4) == "IIII"               # WRONG
assert intToRoman(4) == "IV"
assert intToRoman_basic(1994) == "MDCCCCLXXXXIIII" # WRONG
assert intToRoman(1994) == "MCMXCIV"
```

**Mistake 5 — `path.split('/')` vs `path.split()`.** The second splits on whitespace and
returns the whole path as one token, silently producing `'/' + path`. And `path.strip('/')`
before splitting looks tidy but breaks nothing here — while `path.strip('.')` (a plausible
typo) destroys `"/..."`.
```python
assert "/a/b".split('/') == ['', 'a', 'b']
assert "/a/b".split()    == ['/a/b']
assert "/...".strip('.') == "/"                    # strip takes a character SET
```

### 7. Interview variations

| Twist | What changes |
|---|---|
| Relative paths allowed (no leading `/`) | leading `..` must be **kept** in the stack, not dropped |
| Windows separators / drive letters | tokenise on both `/` and `\`; the drive is a token that `..` cannot pop past |
| Symlink resolution | no longer a pure string problem — needs the filesystem |
| Roman numerals up to 3 999 999 (with overlines) | extend `PAIRS`; the fold is unchanged |
| Validate a Roman numeral (not just parse) | a DFA (Pattern 10) or a regex; the fold accepts `"IIIIIIIII"` |
| LC 394 *Decode String* | nested — stack of `(count, prefix)` pairs → **11** |
| LC 726 *Number of Atoms* | tokenise + stack of `Counter`s + sort at the end |

### 8. Practice — no solutions

*Entry ticket* — 13 Roman to Integer · 12 Integer to Roman · 1108 Defanging an IP Address
*Core* — 71 Simplify Path · 20 Valid Parentheses · 394 Decode String · 468 Validate IP Address
*Stretch* — 726 Number of Atoms · 736 Parse Lisp Expression · 1096 Brace Expansion II ·
591 Tag Validator

---

# Part 5 — Building and encoding

## Pattern 13 — In-place building with read/write pointers

### 1. Intuition, no code

When the problem hands you a **mutable array of characters** and demands O(1) extra space, the
move is two independent indices over the same array:

- `read` — where you are consuming from;
- `write` — where you are producing to.

It is safe precisely when **`write ≤ read` at all times**: you never overwrite a cell you have
not yet consumed. For run-length compression that holds because a run of length `k ≥ 1` is
consumed as `k` cells and produced as `1 + len(str(k))` cells, and `1 + len(str(k)) ≤ k` for
every `k ≥ 1`… check the small cases: `k=1` → 1 ≤ 1 ✓ (the count is omitted), `k=2` → 2 ≤ 2 ✓,
`k=3` → 2 ≤ 3 ✓, `k=10` → 3 ≤ 10 ✓, `k=100` → 4 ≤ 100 ✓. The tightest cases are `k = 1` and
`k = 2`, both exactly tight — which is why the algorithm is correct but has **no slack**, and
why writing the count before the character (instead of after) breaks it.

### 2. Recognition

Reach for read/write pointers when:

- the input is a **list** (mutable) and the problem says "modify in place", "O(1) extra
  space", or "return the new length";
- the output is never longer than the input at any prefix (verify this! — it is the
  invariant);
- it is a compaction: remove duplicates, remove a value, compress runs, move zeroes.

**Where it looks applicable and is not:** any transformation that can *expand*. LC 38 *Count
and Say* grows the string every round, so it must build a new list each time. LC 443 works
only because compression never expands.

### 3. Minimal template, derived from the invariant

**Invariant:** `chars[:write]` is the finished output for `chars[:read]` of the original
input, and `write <= read`.

```python
def compress(chars):
    """LC 443. Compress runs in place; return the new length."""
    write = 0                       # next slot to write
    read = 0                        # start of the current run
    n = len(chars)
    while read < n:
        ch = chars[read]
        run = 0
        while read < n and chars[read] == ch:      # consume the whole run first
            read += 1
            run += 1
        chars[write] = ch                          # then produce
        write += 1
        if run > 1:                                # a run of 1 writes no digits
            for d in str(run):                     # multi-digit counts: '12' -> '1','2'
                chars[write] = d
                write += 1
    return write

c = list("aabbccc"); k = compress(c); assert (k, c[:k]) == (6, list("a2b2c3"))
c = list("a");       k = compress(c); assert (k, c[:k]) == (1, list("a"))
c = list("abbbbbbbbbbbb"); k = compress(c); assert (k, c[:k]) == (4, list("ab12"))
c = list("");        k = compress(c); assert (k, c[:k]) == (0, [])
```

**Why the run is consumed before anything is written.** If you wrote the character first and
then scanned, `read` would still point inside the run and `write` could pass it for a run of
length 1 followed by... actually it could not, but the *reason* to consume first is simpler:
you cannot write the count until you know it. Consume-then-produce keeps `write ≤ read`
automatically, because after consuming a run of `k` you have `read` advanced by `k` and you
write at most `k` cells.

Verified against `itertools.groupby` on 5 500 random inputs (`{a,b}` up to length 30, plus
long single-character runs up to 300) — the compressed prefix always matches, and
`write ≤ len(input)` always holds.

### 4. Worked example — LC 443 *String Compression*

**a. Statement.** Given `chars: list[str]`, compress it: for each group of consecutive
repeating characters, write the character, and if the group length is > 1, append the length
**as digits, one per cell**. Modify the array in place and return the new length. Constraints:
`1 <= len(chars) <= 2000`; must use **O(1) extra space**.

**Thought process — what actually goes through your head, in order:**

1. "Modify in place" + "O(1) extra space" + the input is a `list` (mutable) rather than a
   `str`. Those three together are the read/write-pointer signal; nothing else in the
   statement matters yet.
2. **First idea: build a new list and copy it back.** `out = []; …; chars[:len(out)] = out`.
   It is correct and it is what I would write in production, but it is O(n) extra space, which
   the problem explicitly forbids. Rejected on the constraint (and an interviewer will ask).
3. **The worry that stops me for a moment: can the output ever be longer than the input at
   some prefix?** If it can, in-place writing would clobber unread data. I check the extremes:
   a run of 1 produces 1 cell from 1 cell (tight); a run of 2 produces `c2` = 2 cells from 2
   (tight); a run of 12 produces `c12` = 3 cells from 12. So it is never longer, but it is
   *exactly equal* in the two smallest cases, meaning there is zero slack. Good — safe, but I
   must consume before I produce.
4. **A wrong turn: writing the count before the character** (`"2a"` instead of `"a2"`). Beyond
   being the wrong format, it breaks the `write ≤ read` invariant reasoning, because you would
   need the count before consuming the run.
5. **The multi-digit trap.** `chars[write] = run` puts the **integer** 12 into a cell that must
   hold a one-character string. `for d in str(run)` is the fix, and it is the single most
   common failure on this problem. A run of 12 becomes `'1','2'` — two cells.
6. **The run of length 1 has no digits at all.** `"abc"` → `"abc"`, not `"a1b1c1"`. So the
   digit-writing is guarded by `run > 1`.
7. **The cue.** "in place" + "return the new length" is the whole signal; the same shape solves
   LC 26, 27, 80, 283.

**b. Brute force.**

```python
import itertools

def compress_newlist(chars):
    out = []
    for ch, grp in itertools.groupby(chars):
        k = sum(1 for _ in grp)
        out.append(ch)
        if k > 1:
            out.extend(str(k))
    chars[:len(out)] = out          # copy back
    return len(out)

c = list("aabbccc"); k = compress_newlist(c); assert (k, c[:k]) == (6, list("a2b2c3"))
```
**O(n)** time but **O(n)** extra space — violates the stated constraint. Perfect as the
reference oracle.

**c. The key observation.** The compressed prefix is never longer than the consumed prefix, so
the output can be written over the input as you go.

**d. Derivation.** Maintain `write ≤ read`. Consume a maximal run (advance `read` by `k`),
then write `1 + (0 if k == 1 else len(str(k)))` cells at `write`. Since that quantity is ≤ `k`
for all `k ≥ 1`, `write` after the step is ≤ `read` after the step. By induction the invariant
holds throughout, so no unconsumed input is ever overwritten. `write` at the end is the new
length.

**e. Dry run** on `chars = list("aabbbbbbbbbbbbb")` (2 a's, 13 b's):

| step | `read` | run | writes | `write` | `chars[:write]` |
|---|---|---|---|---|---|
| start | 0 | — | — | 0 | `` |
| run of `a` | 0→2 | 2 | `'a'`, `'2'` | 2 | `a2` |
| run of `b` | 2→15 | 13 | `'b'`, `'1'`, `'3'` | 5 | `a2b13` |

Return 5, `chars[:5] == list("a2b13")`. Note `read = 15` and `write = 5` — plenty of slack
here; the tight cases are all-distinct input (`"abc"`: read 3, write 3) and all-pairs input
(`"aabb"`: read 4, write 4).

**f. Final code** — `compress` above.

**g. Complexity.** **O(n)** time — `read` advances monotonically from 0 to n and each cell is
visited once by the inner run scan; `write` advances at most as fast. **O(1)** extra space —
three integers and `str(run)`, which is at most 4 characters for n ≤ 2000.

### 5. Correctness / invariant proof

**Invariant.** At the top of the outer loop: `chars[:write]` is the correct compression of the
*original* `chars[:read]`, and `write ≤ read`.

*Initialisation.* `read = write = 0`, both trivially true.

*Maintenance.* The inner loop consumes the maximal run of `ch` starting at `read`, of length
`k ≥ 1`; because it is maximal, the correct compression of the extended prefix is the old
output followed by `ch` and (if `k > 1`) the digits of `k`. That is exactly what is written.
The number of cells written is `w(k) = 1 + (0 if k==1 else len(str(k)))`, and
`w(1) = 1 ≤ 1`, `w(2) = 2 ≤ 2`, `w(k) ≤ 1 + ⌈log₁₀(k+1)⌉ ≤ k` for `k ≥ 3` (check `k=3`:
2 ≤ 3 ✓; the left side grows logarithmically, the right linearly). So `write` increases by at
most `k` while `read` increases by exactly `k`, preserving `write ≤ read`. ✓

*Safety.* Because `write ≤ read` **before** the writes and the writes fill positions
`write .. write + w(k) - 1 ≤ read - 1` (the new `read`), no cell at index ≥ the new `read` is
touched — and every cell strictly below the new `read` has already been consumed. So the
algorithm never destroys unread input. ∎

*Termination.* Each outer iteration advances `read` by at least 1.

### 6. Common mistakes, each with a concrete counterexample

**Mistake 1 — writing the count as an integer.**
```python
def compress_int_count(chars):
    write = read = 0; n = len(chars)
    while read < n:
        ch = chars[read]; run = 0
        while read < n and chars[read] == ch:
            read += 1; run += 1
        chars[write] = ch; write += 1
        if run > 1:
            chars[write] = run                  # BUG: an int, not digit characters
            write += 1
    return write

c = list("a" * 12); k = compress_int_count(c)
assert (k, c[:k]) == (2, ['a', 12])             # WRONG: expected ['a','1','2'], length 3
c2 = list("a" * 12); k2 = compress(c2)
assert (k2, c2[:k2]) == (3, ['a', '1', '2'])
```

**Mistake 2 — emitting `'1'` for runs of length 1.**
```python
def compress_always_count(chars):
    write = read = 0; n = len(chars)
    while read < n:
        ch = chars[read]; run = 0
        while read < n and chars[read] == ch:
            read += 1; run += 1
        chars[write] = ch; write += 1
        for d in str(run):                      # BUG: no `if run > 1`
            chars[write] = d; write += 1
    return write
c = list("abc")
try:
    compress_always_count(c)
except IndexError as e:
    print("expansion:", type(e).__name__)       # writes 6 cells into a 3-cell list
```
`"abc"` would need `"a1b1c1"` — six cells in a three-cell array. In Python the assignment to
`chars[3]` raises `IndexError`; in C++ it is undefined behaviour. **The invariant `write ≤ read`
is what this violates**, which is why proving it matters.

**Mistake 3 — scanning the run with a `while` that forgets the bound.** `while chars[read] ==
ch` without `read < n` raises `IndexError` on the last run. Concretely on `list("aa")`.

**Mistake 4 — returning `chars` instead of the length.** LC 443 grades `chars[:returned]`, so
returning the list gives a `TypeError` on the judge, and returning `len(chars)` gives the
*original* length and the wrong answer for `"aabbccc"` (7 instead of 6).

**Mistake 5 — using `chars[write:] = []` or `del chars[write:]` to truncate.** Harmless
locally but it changes the list length, and some judges compare the first `k` elements of the
original-length array. Just return `write`.

### 7. Interview variations

| Twist | What changes |
|---|---|
| Decompress `"a2b13"` | one pass, accumulate digits; **not** in place (it expands) |
| Remove duplicates from a sorted array (LC 26) | same two pointers, no count |
| Remove all instances of a value (LC 27) | same, with a predicate |
| At most 2 of each (LC 80) | `write - 2` comparison instead of `write - 1` |
| Move zeroes to the end (LC 283) | write non-zeroes, then fill the tail |
| Compress with counts *before* the character | the invariant fails — you would need a second array |
| Unicode / multi-character "characters" | the cell-per-character assumption breaks |

### 8. Practice — no solutions

*Entry ticket* — 26 Remove Duplicates from Sorted Array · 27 Remove Element · 283 Move Zeroes
*Core* — 443 String Compression · 80 Remove Duplicates from Sorted Array II · 38 Count and Say
*Stretch* — 604 Design Compressed String Iterator · 1531 String Compression II · 2825 Make
String a Subsequence Using Cyclic Increments

**LC 38 *Count and Say*, for contrast** — the same run-length idea, but it **expands**, so
in-place is impossible and the list-and-join pattern from §0.1 is mandatory:

```python
import itertools

def countAndSay(n):
    s = "1"
    for _ in range(n - 1):
        out = []
        i = 0
        while i < len(s):
            j = i
            while j < len(s) and s[j] == s[i]:
                j += 1
            out.append(str(j - i)); out.append(s[i])       # count THEN character
            i = j
        s = ''.join(out)
    return s

def countAndSay_groupby(n):
    s = "1"
    for _ in range(n - 1):
        s = ''.join(str(sum(1 for _ in g)) + c for c, g in itertools.groupby(s))
    return s

assert [countAndSay(i) for i in range(1, 7)] == ["1","11","21","1211","111221","312211"]
assert all(countAndSay(i) == countAndSay_groupby(i) for i in range(1, 26))
assert len(countAndSay(30)) == 4462
```
The length grows by a factor of ~1.3035 per step (Conway's constant), so `countAndSay(30)` is
4 462 characters. With `s += ...` instead of the list, that inner build would be quadratic —
and this is a rare case where the LeetCode constraint (`n ≤ 30`) is small enough that you get
away with it, which is exactly why the habit matters more than the instance.

---

## Pattern 14 — Self-delimiting encoding (length prefixes)

### 1. Intuition, no code

You must pack several strings into one string and get them back. The naive idea is a
**delimiter**: join with `'#'` and split on `'#'`. This is **unconditionally broken** when the
payload can contain any character, because the decoder cannot tell a payload `'#'` from a
separator `'#'`.

There is no rescue by picking a rarer character: the problem says the strings may contain *any*
characters, so *every* choice of separator is in the payload's alphabet.

The fix is to make each record **self-delimiting**: say how long it is, in a form the decoder
can read without ambiguity.

```
   ["neet", "code", "love", "you"]
   ->  "4#neet4#code4#love3#you"
        ^ ^^^^
        |  the payload, read by length -- its content is never scanned
        the length, terminated by the FIRST '#' after the cursor
```

The `'#'` here is not a separator between records; it terminates the **length field**, whose
alphabet is digits only. Since the length field contains no `'#'`, the first `'#'` after the
cursor is unambiguous. After reading `L`, the decoder takes exactly `L` characters — whatever
they are, `'#'` included — and lands exactly on the next length field.

This is the same idea as netstrings, HTTP `Content-Length`, and every binary framing protocol.

### 2. Recognition

Reach for length-prefix framing when:

- you must serialise a **list of strings** (or of anything variable-length) into one string;
- the payload alphabet is **unrestricted** (or merely "unknown");
- the problem is a design question ("encode / decode", "serialise / deserialise").

**Where it looks applicable and is not:** when the alphabet is genuinely restricted and you can
prove a character is unused (e.g. "lowercase letters only" ⟹ `'#'` is safe). Then a delimiter
is fine and simpler. Say the assumption out loud; that is what is being tested.

Also: **LC 297 *Serialize and Deserialize Binary Tree*** is the same family but the structure
is a tree, so the framing is per-node and the shape is carried by null markers.

### 3. Minimal template

```python
def encode(strs):
    return ''.join(f"{len(s)}#{s}" for s in strs)

def decode(s):
    out, i = [], 0
    while i < len(s):
        j = s.index('#', i)              # the FIRST '#' at or after i ends the length field
        L = int(s[i:j])
        out.append(s[j + 1: j + 1 + L])  # take exactly L characters, whatever they are
        i = j + 1 + L
    return out

assert encode(["neet","code","love","you"]) == "4#neet4#code4#love3#you"
assert decode(encode(["neet","code","love","you"])) == ["neet","code","love","you"]
assert decode(encode([])) == []
assert decode(encode([""])) == [""]
assert decode(encode(["", "", ""])) == ["", "", ""]
assert decode(encode(["4#hi", "###", "12#x"])) == ["4#hi", "###", "12#x"]
```

Round-tripped on 5 000 random lists (0–6 strings, each 0–8 characters drawn from
`"ab#012 "` — i.e. deliberately containing digits, `'#'`, and spaces) — every list decoded
back to itself.

Every line is forced: `s.index('#', i)` because the length field is digits-only so the first
`'#'` must be its terminator; `s[j+1 : j+1+L]` because the payload length is known exactly and
must not be searched; `i = j + 1 + L` because the next record starts immediately after.

### 4. Worked example — LC 271 *Encode and Decode Strings*

**a. Statement.** Design an algorithm to encode a list of strings into a single string, and to
decode it back. The strings may contain **any possible characters** from `0` to `255`.
Constraints: `1 <= strs.length <= 200`, `0 <= strs[i].length <= 200`.

**Thought process — what actually goes through your head, in order:**

1. The load-bearing sentence is *"may contain any possible characters"*. That single clause is
   the entire problem. Without it, `'#'.join` is the answer.
2. **First idea: join with a delimiter.** `'#'.join(strs)` / `s.split('#')`. Concrete failure:
   `["a#b", "c"]` encodes to `"a#b#c"` and decodes to `["a","b","c"]` — three strings from two.
   Rejected in ten seconds by trying the adversarial input.
3. **Second idea: a rarer delimiter,** `'\x00'` or `'☃'`. Same failure with a different
   input: `["a\x00b"]` → `["a","b"]`. There is *no* safe character, by the statement's own
   quantifier. This is the moment to stop searching for a clever separator and change the
   framing.
4. **Third idea: escaping.** Replace `'#'` with `'##'` in the payload and use `'#|'` as the
   separator. It works, and it is what real formats do — but the decoder becomes a small state
   machine, and encoding doubles in the worst case. More code, more bugs, no benefit here.
5. **The insight: make the *length* the metadata, not a character.** The decoder never needs to
   *scan* the payload, so nothing in the payload can confuse it. The length field itself must be
   self-delimiting, which the `'#'` terminator handles — and that is unambiguous precisely
   because the length field is digits only.
6. **A wrong turn: fixed-width lengths, e.g. 4 digits zero-padded.** `f"{len(s):04d}{s}"` also
   works, is even simpler to decode (`s[i:i+4]`), and caps the string length at 9999. It is a
   perfectly good answer if you state the bound. The `L#` form has no bound.
7. **The cue.** "Any possible characters" + "encode/decode" ⟹ framing, not delimiting. The same
   reasoning applies to any serialisation question.

**b. Brute force.** The delimiter version, kept to be broken:

```python
def encode_delim(strs): return '#'.join(strs)
def decode_delim(s):    return s.split('#')

assert encode_delim(["a#b", "c"]) == "a#b#c"
assert decode_delim("a#b#c") == ["a", "b", "c"]       # 3 strings from an input of 2
assert decode_delim(encode_delim(["a#b", "c"])) != ["a#b", "c"]
```
O(total) and wrong.

**c. The key observation.** Ambiguity comes from the decoder having to *search* the payload.
If the payload length is known in advance, the decoder never searches it.

**d. Derivation.** A prefix code / framed record has the property that the decoder's cursor is
always at a record boundary. Encode record `s` as `len(s)` in decimal, then `'#'`, then `s`.
Decoding from a boundary: the digits up to the first `'#'` are unambiguous (digits ≠ `'#'`),
so `L` is recovered exactly; the next `L` characters are `s` exactly; the cursor is then at the
next boundary. Induction gives the round-trip. ∎

**e. Dry run** decoding `"4#neet4#code3#you"`:

| `i` | `s.index('#', i)` | `s[i:j]` | `L` | payload `s[j+1:j+1+L]` | next `i` |
|---|---|---|---|---|---|
| 0 | 1 | `"4"` | 4 | `"neet"` | 6 |
| 6 | 7 | `"4"` | 4 | `"code"` | 12 |
| 12 | 13 | `"3"` | 3 | `"you"` | 17 |
| 17 = len | — | — | — | loop ends | — |

And the adversarial one, `["4#hi"]` → `"4#4#hi"`:

| `i` | `j` | `L` | payload | next `i` |
|---|---|---|---|---|
| 0 | 1 | 4 | `s[2:6] = "4#hi"` | 6 = len ✓ |

The `'#'` inside the payload is never examined, because the decoder counts rather than
searches.

**f. Final code** — `encode`/`decode` above.

**g. Complexity.** **Encode O(total length)** — one f-string per record, one `join`.
**Decode O(total length)** — `index` scans only the digit field (≤ 3 characters here), and
each payload is copied once. **O(total length)** space for the output.

### 5. Correctness / invariant proof

**Invariant.** At the top of the decode loop, `i` is the index of the first character of an
un-decoded record, and `out` holds exactly the records already decoded, in order.

*Initialisation.* `i = 0`, `out = []`. ✓
*Maintenance.* By the encoding, `s[i:]` begins with the decimal digits of some `L`, then `'#'`,
then `L` characters of payload, then (possibly) more records. Since decimal digits never
include `'#'`, `s.index('#', i)` returns exactly the end of the digit field, so `L` is
recovered exactly. The payload is then `s[j+1 : j+1+L]` by construction, and the next record
begins at `j+1+L`. ✓
*Termination.* Each iteration advances `i` by at least 2 (one digit plus `'#'`), and the loop
ends exactly when `i == len(s)` because the last record ends the string. ∎

**Why no delimiter can work.** Suppose a decoder `D` and encoder `E` use a fixed separator
character `c`, with `E(strs) = c.join(strs)`. Then `E(["a" + c + "b"]) == "a" + c + "b" ==
E(["a", "b"])`. Two different inputs, one output — so `D` cannot be correct on both. The
argument is a counting/pigeonhole one and applies to *any* separator, which is why the search
for a "safe" character is doomed rather than merely difficult.

```python
sep = '\x00'
assert sep.join(["a" + sep + "b"]) == sep.join(["a", "b"])      # same encoding, different input
```

### 6. Common mistakes, each with a concrete counterexample

**Mistake 1 — any delimiter.**
```python
assert decode_delim(encode_delim(["a#b", "c"])) == ["a", "b", "c"]      # WRONG (3 vs 2)
assert decode(encode(["a#b", "c"])) == ["a#b", "c"]
```

**Mistake 2 — `s.split('#')` on the framed format.**
```python
enc = encode(["4#hi", "x"])
assert enc == "4#4#hi1#x"
assert enc.split('#') == ['4', '4', 'hi1', 'x']       # meaningless
assert decode(enc) == ["4#hi", "x"]
```

**Mistake 3 — `s.find('#')` from 0 instead of from `i`.** Always finds the first `'#'` of the
whole string; the second record then decodes garbage.
```python
def decode_bad_find(s):
    out, i = [], 0
    while i < len(s):
        j = s.find('#')                       # BUG: not s.find('#', i)
        L = int(s[i:j]); out.append(s[j+1:j+1+L]); i = j + 1 + L
    return out
try:
    r = decode_bad_find(encode(["ab", "cd"]))
    print("bad find ->", r)
except ValueError as e:
    print("bad find raises:", e)
```

**Mistake 4 — the empty string.** `encode([""])` is `"0#"`, and `decode` must return `[""]`,
not `[]`. Code that skips zero-length payloads (`if L: out.append(...)`) drops them.
```python
assert encode([""]) == "0#"
assert decode("0#") == [""]
assert decode(encode(["", "a", ""])) == ["", "a", ""]
```

**Mistake 5 — fixed-width lengths without stating the bound.** `f"{len(s):03d}{s}"` silently
corrupts any string of length ≥ 1000. If you use it, assert the bound.
```python
def encode_fixed(strs, w=3):
    assert all(len(s) < 10**w for s in strs), "payload too long for the fixed width"
    return ''.join(f"{len(s):0{w}d}{s}" for s in strs)
def decode_fixed(s, w=3):
    out, i = [], 0
    while i < len(s):
        L = int(s[i:i+w]); out.append(s[i+w:i+w+L]); i += w + L
    return out
assert decode_fixed(encode_fixed(["a#b", "", "xyz"])) == ["a#b", "", "xyz"]
try:
    encode_fixed(["a" * 1000])
except AssertionError as e:
    print("fixed width:", e)
```

### 7. Interview variations

| Twist | What changes |
|---|---|
| Binary output (`bytes`) allowed | 4-byte big-endian length: `len(s).to_bytes(4,'big') + s.encode()` |
| Nested lists | frame recursively — each element is itself a framed record |
| Serialise a binary tree (LC 297) | pre-order with explicit `null` markers; framing per node |
| Payload is guaranteed lowercase | a delimiter is fine — say the assumption out loud |
| Must be human-readable | escaping (`'#' -> '##'`) instead of framing |
| Streaming decode (unknown total length) | length prefix works unchanged; a delimiter does not |

### 8. Practice — no solutions

*Entry ticket* — 271 Encode and Decode Strings
*Core* — 297 Serialize and Deserialize Binary Tree · 449 Serialize and Deserialize BST ·
535 Encode and Decode TinyURL
*Stretch* — 428 Serialize and Deserialize N-ary Tree · 1948 Delete Duplicate Folders in System

---

# Part 6 — Order

## Pattern 15 — A comparator that is not the natural order

### 1. Intuition, no code

Sorting solves a problem when the required order **is** the natural order. When it is not, the
whole difficulty moves into defining the comparison — and defining it wrongly gives an answer
that looks plausible on the examples and is wrong on a case you will not think of.

Two shapes:

- **Re-key.** Map each item to a value that the natural order sorts correctly, then sort by
  that key. LC 953 (map the alien alphabet onto `0..25`, then compare lists of ints) is this
  shape. Preferred whenever it is possible: `sort(key=...)` is O(n log n) with a C-level
  comparison and no Python callback per comparison.
- **Compare pairwise.** When no key exists — when "is `a` before `b`" genuinely depends on
  *both* — wrap a comparison function with `functools.cmp_to_key`. LC 179 is this shape, and
  it is the interesting one, because the comparison used is not obviously an order at all and
  needs a real proof.

For LC 179 *Largest Number* the comparison is:

> `a` should come before `b` **iff** `a + b > b + a` (as strings).

That is: whichever *concatenation order* produces the bigger string is the order to use. It is
one line, it is correct, and the reason it is correct — that it is a genuine total order, and
that locally-optimal swaps give a globally-optimal arrangement — is a real argument that this
section makes properly.

### 2. Recognition

Reach for a custom comparator when:

- the problem says "**arrange** the items to maximise/minimise something about the
  concatenation / the sequence as a whole";
- the ordering rule is stated in terms of **pairs** ("`a` should come before `b` if …");
- the natural order is explicitly overridden ("in this alien language, the order of letters
  is …");
- a greedy over an ordering is the algorithm, and choosing the ordering *is* the problem
  (LC 1029, 881, 452 are the same shape on numbers → **09**).

**Where it looks applicable and is not:**
- **LC 937 *Reorder Data in Log Files*** — a *key* exists (`(is_digit_log, content, identifier)`),
  so `cmp_to_key` is unnecessary and slower.
- **LC 269 *Alien Dictionary*** (derive the alphabet order from a word list) — that is a
  **topological sort**, not a comparator. LC 953 (verify a given order) is the comparator one.
  The tell: 269 asks you to *find* the order, 953 gives it to you.
- Anything where the "comparison" is not transitive: then no sort can express it, and
  `sorted` will silently produce garbage rather than error. Always check transitivity.

### 3. Minimal template, derived from the requirement

`functools.cmp_to_key` turns a 3-way comparison into a sort key object. The comparison must
return a negative number if `a` sorts first, positive if `b` does, zero if tied.

```python
from functools import cmp_to_key

def largestNumber(nums):
    s = list(map(str, nums))
    # a before b  iff  a+b > b+a. Return negative when a should come first.
    s.sort(key=cmp_to_key(lambda a, b: (a + b < b + a) - (a + b > b + a)))
    out = ''.join(s)
    return '0' if out[0] == '0' else out          # ["0","0"] must give "0", not "00"

assert largestNumber([10, 2]) == "210"
assert largestNumber([3, 30, 34, 5, 9]) == "9534330"
assert largestNumber([0, 0]) == "0"
assert largestNumber([1]) == "1"
assert largestNumber([432, 43, 43, 43, 432]) == "434343432432"
```

The `(x < y) - (x > y)` idiom is the standard branch-free 3-way comparison: it is `-1` when
`a+b > b+a` (so `a` first), `+1` when smaller, `0` when equal. Writing it as an `if/elif/else`
is equally fine and easier to read under pressure.

**The leading-zero guard is not cosmetic.** After sorting, if the largest string starts with
`'0'`, then *every* element is `"0"` (nothing can be larger than `"0"` and start with `0`
under this order), so the answer is `"0"` — but `''.join` gives `"00"`, and LeetCode rejects
it.

**The re-key shape**, for LC 953:

```python
def isAlienSorted(words, order):
    rank = {c: i for i, c in enumerate(order)}
    keys = [[rank[c] for c in w] for w in words]        # list-of-int comparison IS the rule
    return all(keys[i] <= keys[i + 1] for i in range(len(keys) - 1))

assert isAlienSorted(["hello", "leetcode"], "hlabcdefgijkmnopqrstuvwxyz") is True
assert isAlienSorted(["word", "world", "row"], "worldabcefghijkmnpqstuvxyz") is False
assert isAlienSorted(["apple", "app"], "abcdefghijklmnopqrstuvwxyz") is False
assert isAlienSorted(["app", "apple"], "abcdefghijklmnopqrstuvwxyz") is True
```

Python's list comparison is lexicographic with the "a prefix is smaller" rule built in, which
is exactly the dictionary rule — so `["apple","app"]` is correctly rejected without any
special-casing of prefixes. That is the payoff of re-keying: you inherit a correct comparison
instead of writing one.

An even shorter re-key uses `translate`:

```python
import string

def isAlienSorted_translate(words, order):
    tbl = str.maketrans(order, string.ascii_lowercase)   # alien letter -> its rank as a letter
    t = [w.translate(tbl) for w in words]
    return t == sorted(t)

assert isAlienSorted_translate(["hello","leetcode"], "hlabcdefgijkmnopqrstuvwxyz") is True
assert isAlienSorted_translate(["word","world","row"], "worldabcefghijkmnpqstuvxyz") is False
```
Both versions were fuzzed against an explicit pairwise implementation on 20 000 random
(word-list, order) pairs over a 5-letter alphabet — all three agree.

### 4. Worked example — LC 179 *Largest Number*

**a. Statement.** Given a list of non-negative integers `nums`, arrange them so that they form
the largest number, and return it as a string. Constraints: `1 <= nums.length <= 100`,
`0 <= nums[i] <= 10^9`. The result may be very large, so return a string.

**Thought process — what actually goes through your head, in order:**

1. `n ≤ 100` — so O(n!) is out (100! is absurd) but O(n² ) or O(n log n) with an expensive
   comparison is completely fine. The constraint tells me the *sort* is the intended
   solution, not a DP.
2. **First idea: sort numerically, descending.** `[3,30,34,5,9]` → `[34,30,9,5,3]` →
   `"3430953"`. The right answer is `"9534330"`. Wrong immediately — bigger *numbers* do not
   make a bigger *concatenation*, because concatenation compares digit by digit from the left.
3. **Second idea: sort the strings lexicographically, descending.** `["3","30"]` sorts as
   `["30","3"]` (because `"3" < "30"`: a prefix is smaller), giving `"303"`, but `"330"` is
   larger. Also wrong. **This one is worth dwelling on** because it is *almost* right — plain
   lexicographic order fails exactly when one string is a prefix of the other, and that is the
   only case where it fails.
4. **The observation.** What I actually want to know, for two candidates `a` and `b`, is
   which of `a+b` and `b+a` is larger. That is the question, stated literally. So make it the
   comparator. `"3"+"30" = "330"` vs `"30"+"3" = "303"` → `"3"` comes first ✓.
5. **The doubt that has to be resolved before I trust it.** A comparator that is not a valid
   *total order* makes `sorted` produce arbitrary output — Timsort assumes transitivity and
   will happily return a non-sorted list without complaining. So: is `a ≺ b ⟺ a+b > b+a`
   transitive? It is not obvious. I prove it in §5 (the proof is short once you view the
   strings as numbers), and I also verify it by exhaustive check over all 39 strings of length
   ≤ 3 on `{0,1,2}` — 59 319 triples, **zero** violations.
6. **A second doubt: even a valid order need not give the optimum.** Sorting by a pairwise rule
   gives a *locally* optimal arrangement (no adjacent swap improves it). Why is that globally
   optimal? Because of an **exchange argument** — also in §5. Skipping this step is how people
   "know" LC 179 without being able to defend it.
7. **The edge case.** `[0,0]` → the sort gives `["0","0"]` → `"00"`. Must be `"0"`. The guard
   is `if out[0] == '0': return '0'`.
8. **The cue.** "Arrange them to form the largest X" — arrangement + a pairwise criterion =
   comparator sort. The same shape appears whenever a greedy needs an order and the order is
   defined by comparing two items directly.

**b. Brute force.**

```python
import itertools

def largestNumber_brute(nums):
    best = max(''.join(p) for p in itertools.permutations(map(str, nums)))
    return '0' if best[0] == '0' else best

assert largestNumber_brute([3, 30, 34, 5, 9]) == "9534330"
assert largestNumber_brute([10, 2]) == "210"
```
**O(n! · n)** — every permutation, each joined. Usable up to n ≈ 7, and it is exactly the
oracle used to validate the comparator version.

**c. The key observation.** The value of an arrangement depends only on the *pairwise order
of adjacent elements* — swapping two adjacent elements changes only their contribution, and
the direction of that change is decided by `a+b` vs `b+a`.

**d. Derivation.** Sorting with a comparator produces an arrangement in which no **adjacent**
pair is out of order. §5 shows (i) the comparator is a total order, so `sorted` is meaningful,
and (ii) an arrangement with no improving adjacent swap is globally maximal — because any
arrangement can be transformed into the sorted one by adjacent swaps, none of which decreases
the value.

**e. Dry run** on `nums = [3, 30, 34, 5, 9]`, as strings `["3","30","34","5","9"]`.

Pairwise decisions (`a` before `b` iff `a+b > b+a`):

| `a` | `b` | `a+b` | `b+a` | `a` first? |
|---|---|---|---|---|
| `3` | `30` | `330` | `303` | yes |
| `3` | `34` | `334` | `343` | no |
| `34` | `30` | `3430` | `3034` | yes |
| `5` | `34` | `534` | `345` | yes |
| `9` | `5` | `95` | `59` | yes |

Sorted: `["9","5","34","3","30"]` → `"9534330"`. Check against the brute force over all 120
permutations: it is the maximum. ✓

Note that `["3","30"]` and `["34","3"]` together *force* `34` before `3` before `30`, and the
sort finds that without ever comparing `34` with `30` directly — which only works because the
relation is transitive.

**f. Final code** — `largestNumber` above.

**Verification actually performed.** `largestNumber` was compared against
`largestNumber_brute` (max over all permutations) on 3 500 random inputs: 3 000 with 1–6
values drawn from `0..60`, and 500 with 1–6 values drawn from the adversarial set
`{0, 3, 30, 34, 5, 9, 1, 10, 100, 101, 110}` (chosen for prefix relationships). Identical on
every one. Transitivity was checked exhaustively on all 39³ = 59 319 triples of strings of
length ≤ 3 over `{0,1,2}`: zero violations.

**g. Complexity.** **O(n log n · L)** time, where `L` is the maximum number length — the sort
does O(n log n) comparisons and each comparison builds and compares two strings of length
≤ `2L`. **O(n · L)** space for the string copies. With `n ≤ 100` and `L ≤ 10` this is trivial;
the reason to state it is that `cmp_to_key` adds a Python-level function call per comparison,
which is ~10× a native key comparison — relevant if `n` were 10⁶.

### 5. Correctness / invariant proof

Write `|x|` for the length of string `x` and treat digit strings as numbers where convenient.
Define `a ≺ b` iff `a+b > b+a` (string comparison of equal-length strings, which for digit
strings of equal length is the same as numeric comparison).

**Step 1 — the comparison is really numeric.** For digit strings `a, b`, the concatenation
`a+b` has length `|a|+|b|`, and as a number `val(a+b) = val(a)·10^{|b|} + val(b)`. So

```
   a+b > b+a   ⟺   val(a)·10^{|b|} + val(b)  >  val(b)·10^{|a|} + val(a)
```

(the two sides have the same length, so string comparison equals numeric comparison).
Rearranging:

```
   val(a)·(10^{|b|} − 1)  >  val(b)·(10^{|a|} − 1)
   ⟺   val(a) / (10^{|a|} − 1)  >  val(b) / (10^{|b|} − 1)          [both denominators > 0 for |a|,|b| ≥ 1]
```

**So the comparator is exactly "sort descending by the real number `f(x) = val(x) / (10^{|x|} − 1)`".**
That is a *key*! And a comparator induced by a real-valued key is automatically a total
preorder: **transitive** (because `>` on reals is), **total** (because any two reals compare),
and **antisymmetric up to ties** (`f(a) = f(b)` means the two orders give equal strings).

Note `f(x) = 0.\overline{x}` — the repeating decimal formed by repeating `x` forever
(`f("3") = 3/9 = 0.333…`, `f("30") = 30/99 = 0.3030…`, and indeed `0.333… > 0.303…` so `3`
comes first). That is the clean way to remember it: **compare the infinite repetitions.**

```python
def f(x):
    return int(x) / (10 ** len(x) - 1)
assert f("3") > f("30")            # 0.333... > 0.3030...
assert f("34") > f("3")            # 0.343434... > 0.333...
assert f("9") > f("5") > f("34") > f("3") > f("30")
```

Transitivity, confirmed empirically over every triple of strings of length ≤ 3 on `{0,1,2}`:

```python
import itertools
strs = [''.join(p) for L in (1, 2, 3) for p in itertools.product('012', repeat=L)]
def prec(a, b): return a + b > b + a
violations = sum(1 for a in strs for b in strs for c in strs
                 if prec(a, b) and prec(b, c) and not prec(a, c))
assert violations == 0, violations
print(f"transitivity violations over {len(strs)**3} triples: {violations}")
```

**Step 2 — a locally optimal arrangement is globally optimal (exchange argument).**
Let `A = x_1 x_2 … x_n` be any arrangement and let `S` be the sorted-by-`≺` arrangement.
Claim: `concat(S) ≥ concat(A)`.

Take any arrangement in which some **adjacent** pair is out of order — positions `i, i+1` with
`x_{i+1} ≺ x_i` false, i.e. `x_i + x_{i+1} < x_{i+1} + x_i`. Swap them. The concatenation is
`P + x_i + x_{i+1} + Q` before and `P + x_{i+1} + x_i + Q` after, with the same `P` and `Q`
and the same total length; the two strings agree on `P`, so the comparison is decided by
`x_i+x_{i+1}` versus `x_{i+1}+x_i`, and the swap **strictly increases** the value. Repeating,
we can bubble any arrangement into `S` by adjacent swaps, each non-decreasing (strictly
increasing except on ties). Hence `concat(S) ≥ concat(A)` for every `A`. ∎

The two steps are both necessary. Step 1 makes `sorted` well-defined; step 2 makes the sorted
order the answer. Neither implies the other.

**Step 3 — the leading-zero case.** If the sorted arrangement begins with `"0"`, then for
every other element `y`, `"0" ≺ y` is false or tied; from step 1, `f("0") = 0 ≥ f(y)` forces
`val(y) = 0`, so every element is a string of zeros and the maximum arrangement is a run of
zeros, whose canonical numeric form is `"0"`. ∎

### 6. Common mistakes, each with a concrete counterexample

**Mistake 1 — sorting numerically, descending.**
```python
def largest_numeric(nums):
    out = ''.join(str(x) for x in sorted(nums, reverse=True))
    return '0' if out[0] == '0' else out
assert largest_numeric([3, 30, 34, 5, 9]) == "3430953"     # WRONG
assert largestNumber([3, 30, 34, 5, 9]) == "9534330"
```

**Mistake 2 — sorting the strings lexicographically, descending.**
```python
def largest_lex(nums):
    out = ''.join(sorted(map(str, nums), reverse=True))
    return '0' if out[0] == '0' else out
assert largest_lex([3, 30]) == "303"       # WRONG: "3" < "30" lexicographically
assert largestNumber([3, 30]) == "330"
assert largest_lex([1, 10]) == "101"       # WRONG
assert largestNumber([1, 10]) == "110"
```
It fails **exactly** when one string is a prefix of the other — which is why it passes so many
test cases and then fails on `[3, 30]`.

**Mistake 3 — no leading-zero guard.**
```python
from functools import cmp_to_key
def largest_no_zero_guard(nums):
    s = sorted(map(str, nums), key=cmp_to_key(lambda a, b: (a+b < b+a) - (a+b > b+a)))
    return ''.join(s)
assert largest_no_zero_guard([0, 0]) == "00"        # WRONG
assert largestNumber([0, 0]) == "0"
assert largest_no_zero_guard([0, 0, 0]) == "000"    # WRONG
```

**Mistake 4 — the comparator's sign backwards.** `cmp(a,b)` must be **negative** when `a` goes
first. Returning `(a+b > b+a) - (a+b < b+a)` sorts ascending and gives the *smallest* number.
```python
def largest_backwards(nums):
    s = sorted(map(str, nums), key=cmp_to_key(lambda a, b: (a+b > b+a) - (a+b < b+a)))
    out = ''.join(s)
    return out
assert largest_backwards([3, 30, 34, 5, 9]) == "3033459"     # the SMALLEST arrangement
assert largestNumber([3, 30, 34, 5, 9]) == "9534330"
```

**Mistake 5 — "just repeat each string a few times and sort descending".** Repeating each
string approximates the repeating-decimal key `f`, and it is correct only if the repetition is
long enough to separate every pair. Under-repeat and it silently loses:
```python
def largest_repeat_key(nums, k):
    s = sorted(map(str, nums), key=lambda x: x * k, reverse=True)
    out = ''.join(s)
    return '0' if out[0] == '0' else out

assert largest_repeat_key([1, 10], 1)  == "101"      # WRONG (this is plain lexicographic)
assert largest_repeat_key([1, 110], 2) == "1101"     # WRONG
assert largest_repeat_key([4, 440, 53], 2) == "534404"   # WRONG
assert largestNumber([1, 10])      == "110"
assert largestNumber([1, 110])     == "1110"
assert largestNumber([4, 440, 53]) == "534440"
```
Input `[4, 440, 53]` with `k = 2` → `"534404"`; correct `"534440"`. The rule that makes it safe
is `k · min_len ≥ 2 · max_len` (so that comparing the repetitions decides the same way the
concatenations do), and nobody remembers that under pressure. Use the comparator, or the exact
key `f(x) = val(x)/(10^len(x) − 1)` — the latter is a float, so at `nums[i] ≤ 10^9` you would
also owe a double-precision argument.

### 7. Interview variations

| Twist | What changes |
|---|---|
| **Smallest** number instead of largest | flip the comparator; the leading-zero rule changes (strip, do not collapse) |
| Numbers may repeat | nothing — the order is a total preorder, ties are genuinely interchangeable |
| Very large `n` (10⁶) | `cmp_to_key` is too slow; use the float key `val(x)/(10^len(x)-1)` and argue the precision, or pad to `k = 2·max_len` |
| LC 953 *Verifying an Alien Dictionary* | re-key with `rank`, then a single pass of `<=` comparisons |
| LC 269 *Alien Dictionary* (derive the order) | topological sort on a character graph → **21** |
| Sort logs / versions / IPs | build a **key** (tuple), not a comparator — `"1.10.2" -> (1,10,2)` |
| "Arrange to minimise total waiting time" | the same exchange-argument shape on numbers → **09** |
| Sort by frequency then lexicographically | `key=lambda c: (-cnt[c], c)` — tuple keys give multi-level orders for free |

### 8. Practice — no solutions

*Entry ticket* — 953 Verifying an Alien Dictionary · 937 Reorder Data in Log Files ·
451 Sort Characters By Frequency
*Core* — 179 Largest Number · 1636 Sort Array by Increasing Frequency · 791 Custom Sort String ·
165 Compare Version Numbers
*Stretch* — 1054 Distant Barcodes · 2418 Sort the People · 1859 Sorting the Sentence ·
269 Alien Dictionary

---

# Part 7 — Two-string DP with a pattern language

> General two-string DP — edit distance, LCS, delete-operation, interleaving — lives in
> **23** (linear/grid DP) and **24** (advanced DP). It is not repeated here. What *is* here is
> the pair of problems where the second string is a **pattern language** rather than data:
> LC 44 (`?`, `*`) and LC 10 (`.`, `x*`). They belong in a strings file because the whole
> difficulty is in translating the pattern's semantics into a recurrence, and because the two
> problems look identical and have **different** recurrences.

## Pattern 16 — Wildcard and regex matching

### 1. Intuition, no code

Both problems ask: does the whole of `s` match the whole of `p`? Both have the same state:

> `dp[i][j]` = does `s[:i]` match `p[:j]`?

with `dp[0][0] = True` and the answer at `dp[len(s)][len(p)]`. The **only** difference is what
the special characters mean, and therefore which cells `dp[i][j]` depends on.

**LC 44 — `*` matches any sequence of characters, including empty.** At `p[j-1] == '*'` there
are two ways to be true:

- the `*` matches nothing: `dp[i][j-1]` (drop the `*` from the pattern);
- the `*` matches at least one character, and `s[i-1]` is the last of them: `dp[i-1][j]`
  (drop one character from `s`, **keep** the `*` because it can absorb more).

So `dp[i][j] = dp[i][j-1] or dp[i-1][j]`.

**LC 10 — `*` is a quantifier attached to the previous pattern character.** `p[j-1] == '*'`
means the two-character unit `p[j-2] p[j-1]` = "zero or more of `p[j-2]`". Two ways:

- zero copies: `dp[i][j-2]` — drop **two** pattern characters;
- one more copy, if `p[j-2]` matches `s[i-1]`: `dp[i-1][j]`.

So `dp[i][j] = dp[i][j-2] or (matches(p[j-2], s[i-1]) and dp[i-1][j])`.

**`j-1` versus `j-2` is the entire difference between the two problems.** If you remember one
thing from this pattern, remember that: in LC 44 `*` is a *symbol*; in LC 10 `*` is a
*modifier* and always travels with the character before it.

```
   LC 44:  "a*b"  is  a , (anything) , b        -- three units, '*' stands alone
   LC 10:  "a*b"  is  (zero or more a) , b      -- two units, '*' binds to 'a'
```

That difference also explains the base row. In LC 44, `p` matches the empty string iff `p` is
all `*`s: `dp[0][j] = dp[0][j-1] and p[j-1] == '*'`. In LC 10, `p` matches the empty string
iff it is a sequence of `x*` units: `dp[0][j] = dp[0][j-2] if p[j-1] == '*' else False`.

### 2. Recognition

Reach for this DP when:

- one of the two strings is a **pattern** with quantifiers or wildcards, and the match must
  cover the **whole** string ("`s` should be covered **entirely**");
- greedy scanning has a case you cannot resolve locally (which `*` should absorb which
  characters);
- `len(s) · len(p)` fits: LC 44 allows 2000 × 2000 = 4 × 10⁶, LC 10 allows 20 × 30.

**Where it looks applicable and is not:**
- **KMP / Z / rolling hash** — all assume exact character equality; a wildcard destroys the
  prefix-function argument (the "border" relation stops being transitive under `?`). Do not
  try to patch KMP.
- **`re.fullmatch`** solves LC 10 exactly and LC 44 after translating `?`→`.`, `*`→`.*`. It is
  a legitimate answer to state, and never the one being asked for.
- **LC 44 has an O(n+m) greedy** (below) that LC 10 does **not**, because `x*` units cannot be
  reordered or deferred the same way. Do not assume the trick transfers.

### 3. Minimal template, derived from the recurrence

The invariant: `dp[i][j]` is true iff `s[:i]` matches `p[:j]` *completely*. Everything follows
from enumerating, for the last pattern unit, the mutually exclusive and exhaustive ways it can
be satisfied.

```python
def isMatch44(s, p):
    """LC 44: '?' = any single char, '*' = any sequence (possibly empty)."""
    m, n = len(s), len(p)
    dp = [[False] * (n + 1) for _ in range(m + 1)]
    dp[0][0] = True
    for j in range(1, n + 1):                      # empty s matches only a run of '*'
        dp[0][j] = dp[0][j - 1] and p[j - 1] == '*'
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if p[j - 1] == '*':
                dp[i][j] = dp[i][j - 1] or dp[i - 1][j]        # star eats nothing | one more
            else:
                dp[i][j] = dp[i - 1][j - 1] and (p[j - 1] == '?' or p[j - 1] == s[i - 1])
    return dp[m][n]

def isMatch10(s, p):
    """LC 10: '.' = any single char, 'x*' = zero or more of the preceding element x."""
    m, n = len(s), len(p)
    dp = [[False] * (n + 1) for _ in range(m + 1)]
    dp[0][0] = True
    for j in range(2, n + 1):                      # 'x*' can vanish, so skip TWO
        if p[j - 1] == '*':
            dp[0][j] = dp[0][j - 2]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if p[j - 1] == '*':
                dp[i][j] = dp[i][j - 2]                                  # zero copies
                if p[j - 2] == '.' or p[j - 2] == s[i - 1]:
                    dp[i][j] = dp[i][j] or dp[i - 1][j]                  # one more copy
            else:
                dp[i][j] = dp[i - 1][j - 1] and (p[j - 1] == '.' or p[j - 1] == s[i - 1])
    return dp[m][n]

assert isMatch44("aa", "a") is False
assert isMatch44("aa", "*") is True
assert isMatch44("cb", "?a") is False
assert isMatch44("adceb", "*a*b") is True
assert isMatch44("acdcb", "a*c?b") is False
assert isMatch44("", "*") is True and isMatch44("", "") is True and isMatch44("", "?") is False

assert isMatch10("aa", "a") is False
assert isMatch10("aa", "a*") is True
assert isMatch10("ab", ".*") is True
assert isMatch10("aab", "c*a*b") is True
assert isMatch10("mississippi", "mis*is*p*.") is False
assert isMatch10("", ".*") is True and isMatch10("", "") is True
```

Every loop bound is derived, not chosen: LC 10's base row starts at `j = 2` because a `'*'` at
`j = 1` has no preceding element (and the problem guarantees it cannot occur); LC 44's starts
at `j = 1` because `'*'` is a complete unit on its own.

Both were fuzz-tested against Python's `re` module: LC 44 on 30 000 random `(s, p)` pairs with
`s` over `{a,b}` (length ≤ 7) and `p` over `{a,b,?,*}` (length ≤ 7), translated to a regex;
LC 10 on 60 000 pairs with `p` over `{a,b,.,*}` filtered to the legal ones (no leading `*`, no
`**`), against `re.fullmatch`. Zero disagreements.

### 4. Worked example — LC 10 *Regular Expression Matching*

**a. Statement.** Implement matching with support for `'.'` (any single character) and `'*'`
(zero or more of the **preceding** element). The match must cover the **entire** input string.
Constraints: `1 <= len(s) <= 20`, `1 <= len(p) <= 20`, `s` is lowercase; `p` is lowercase plus
`'.'` and `'*'`, and it is **guaranteed** that every `'*'` has a valid preceding element.

**Thought process — what actually goes through your head, in order:**

1. *"Zero or more of the preceding element."* I re-read that three times, because it is the
   whole problem. `"a*"` is one unit meaning "any number of `a`s, including none". So the
   pattern is a sequence of units, each either a single character/`.` or a
   character/`.` followed by `*`. **I write that sentence down before coding.**
2. **First idea: two pointers, greedy.** Advance both; when the pattern has `x*`, consume as
   many matching characters as possible, then continue. Fails on `s = "aab"`, `p = "a*ab"`:
   greedy lets `a*` eat both `a`s, then `"ab"` has nothing left to match. The right answer
   takes only one. Greedy cannot know how many to take without looking ahead — **rejected**.
3. **Second idea: recursion with backtracking.** `match(i, j)`: if `p[j+1] == '*'`, either skip
   the unit (`match(i, j+2)`) or, if `p[j]` matches `s[i]`, consume one character and keep the
   unit (`match(i+1, j)`). That is correct and it is *exactly* the recurrence — recursion first,
   table second, always. Exponential without memoisation (`"aaaaaaaaaaaaaaaaaaaa"` against
   `"a*a*a*a*a*a*a*a*a*a*"` is the classic blow-up), so memoise on `(i, j)` — at most 21 × 21
   states.
4. **A wrong turn I want to name loudly: treating `*` like LC 44's `*`.** They *look* the
   same and they are not. `isMatch44("ab", ".*")` — under LC 44 semantics `.` is a literal dot
   and `*` is any sequence, so `".*"` requires `s` to start with a literal `'.'` → `False`.
   Under LC 10 semantics `".*"` is "zero or more of any character" → `True`. If you copy the
   LC 44 recurrence into LC 10 you get `False` for `("ab", ".*")` and `False` for
   `("aab","c*a*b")`. Both are wrong. **The `j-2` is not a detail.**
5. **The next wrong turn: checking `p[j] == '*'` instead of `p[j+1] == '*'`.** The quantifier
   *follows* its element, so when standing at pattern index `j` you must look **ahead** to see
   whether `j` is part of a starred unit. Getting this backwards makes `"a*"` behave like
   `"*a"`.
6. **The empty-string row.** `dp[0][j]` must be true for `"a*"`, `"a*b*"`, `".*"` and false for
   `"a"`, `"a*b"`. The `dp[0][j] = dp[0][j-2] if p[j-1]=='*'` rule gives exactly that, and it
   is *derived* from "an `x*` unit can vanish", not memorised.
7. **The cue.** Two strings, one of them a pattern, "cover the entire string", small
   constraints ⟹ a 2-D boolean DP over prefixes. Write the recursion, memoise, then flatten to
   a table if asked.

**b. Brute force.** The un-memoised recursion:

```python
def isMatch10_recursive(s, p):
    def go(i, j):
        if j == len(p):
            return i == len(s)
        first = i < len(s) and p[j] in (s[i], '.')
        if j + 1 < len(p) and p[j + 1] == '*':
            return go(i, j + 2) or (first and go(i + 1, j))
        return first and go(i + 1, j + 1)
    return go(0, 0)

assert isMatch10_recursive("aab", "c*a*b") is True
assert isMatch10_recursive("mississippi", "mis*is*p*.") is False
```
**Exponential** in the worst case — each `x*` unit branches two ways and the branches overlap
heavily. On `s = "a"*20`, `p = "a*"*10` this explores an enormous number of paths.

**c. The key observation.** `go(i, j)` depends only on `(i, j)`, and there are only
`(m+1)(n+1)` such pairs. Every overlapping subproblem is recomputed; memoise.

**d. Derivation.** For `(i, j)` with `j < n`, the pattern's next unit is either

- **`p[j]` alone** (when `p[j+1]` is not `*`): the unit must consume exactly one character, so
  `go(i,j) = (p[j] matches s[i]) and go(i+1, j+1)`;
- **`p[j] p[j+1] = x*`**: the unit consumes `k ≥ 0` copies of `x`. Splitting on `k = 0` versus
  `k ≥ 1` is exhaustive and mutually exclusive as a *disjunction*:
  `go(i,j) = go(i, j+2) or (x matches s[i] and go(i+1, j))`.
  The second branch is right because after consuming one copy the *same* unit is still
  available for more.

Base case `j == n`: the pattern is exhausted, so the match succeeds iff `s` is too.
Indexing the table by *lengths consumed* rather than positions (`dp[i][j]` = `s[:i]` vs
`p[:j]`) turns the forward recursion into the backward table above, with `j-2`/`j-1` in place
of `j+2`/`j+1`.

**e. Dry run** on `s = "aab"`, `p = "c*a*b"` (m = 3, n = 5). Table `dp[i][j]`, rows `i = 0..3`
(prefix of `"aab"`), columns `j = 0..5` (prefix of `"c*a*b"`):

| i \ j | 0 `` | 1 `c` | 2 `c*` | 3 `c*a` | 4 `c*a*` | 5 `c*a*b` |
|---|---|---|---|---|---|---|
| 0 `` | **T** | F | **T** | F | **T** | F |
| 1 `a` | F | F | F | **T** | **T** | F |
| 2 `aa` | F | F | F | F | **T** | F |
| 3 `aab` | F | F | F | F | F | **T** |

Spot checks:
- `dp[0][2]`: `p[1] == '*'` → `dp[0][0]` = T. (`"c*"` can vanish.) ✓
- `dp[1][3]`: `p[2] == 'a'`, not a star → `dp[0][2] and 'a'=='a'` = T. ✓
- `dp[2][4]`: `p[3] == '*'` → `dp[2][2]` (F) **or** (`p[2]='a' == s[1]='a'` and `dp[1][4]`=T)
  = T. ✓ — this is the cell where "one more copy" fires.
- `dp[3][5]`: `p[4] == 'b'` → `dp[2][4] and 'b'=='b'` = T. ✓

Answer `True`.

**f. Final code** — `isMatch10` above, plus the memoised recursion, which is what most people
should write in an interview:

```python
from functools import lru_cache

def isMatch10_memo(s, p):
    @lru_cache(None)
    def go(i, j):
        if j == len(p):
            return i == len(s)
        first = i < len(s) and p[j] in (s[i], '.')
        if j + 1 < len(p) and p[j + 1] == '*':
            return go(i, j + 2) or (first and go(i + 1, j))     # zero copies | one more
        return first and go(i + 1, j + 1)
    r = go(0, 0)
    go.cache_clear()                       # avoid holding s, p alive across calls
    return r

assert isMatch10_memo("aa", "a") is False
assert isMatch10_memo("aa", "a*") is True
assert isMatch10_memo("ab", ".*") is True
assert isMatch10_memo("aab", "c*a*b") is True
assert isMatch10_memo("mississippi", "mis*is*p*.") is False
```
Both `isMatch10` and `isMatch10_memo` were checked against `re.fullmatch` on 60 000 random
legal pairs (see §3).

**g. Complexity.** **O(m·n)** time — one constant-work cell per `(i, j)` pair; the memoised
version has the same bound because each state is computed once. **O(m·n)** space for the
table, reducible to O(n) with two rolling rows since `dp[i][*]` depends only on `dp[i][*]` and
`dp[i-1][*]`.

### 5. Correctness / invariant proof

**Invariant.** `dp[i][j]` is `True` **iff** `s[:i]` is matched in full by `p[:j]`.

*Base.* `dp[0][0]` = the empty string matches the empty pattern ✓.
`dp[0][j]` for LC 10: `p[:j]` matches `""` iff `p[:j]` is a concatenation of `x*` units. The
rule `dp[0][j] = dp[0][j-2]` when `p[j-1] == '*'` (and `False` otherwise) is exactly that
statement, by induction on the number of units. ✓

*Step, non-star.* `p[:j]` ends with a unit that must consume exactly one character, so
`s[:i]` matches iff `s[:i-1]` matches `p[:j-1]` **and** the last characters agree (under `.`
or literal equality). The two conditions are independent, giving the conjunction. ✓

*Step, star.* `p[:j]` ends with the unit `p[j-2]p[j-1] = x*`, which consumes some suffix of
`s[:i]` consisting of `k ≥ 0` copies of characters each matching `x`.
- If `k = 0`, `s[:i]` must be matched by `p[:j-2]` — the term `dp[i][j-2]`.
- If `k ≥ 1`, the last character `s[i-1]` must match `x`, and `s[:i-1]` must be matched by
  `p[:j]` (the same pattern, since the unit is still available for the remaining `k-1`
  copies) — the term `matches(x, s[i-1]) and dp[i-1][j]`.
These two cases are **exhaustive** (`k` is either 0 or positive) and their disjunction is what
the code computes. They are not disjoint, but that is fine: we are computing a boolean OR, not
a count. ✓

*Termination / order.* `dp[i][j]` reads `dp[i][j-2]`, `dp[i][j-1]`, `dp[i-1][j]`,
`dp[i-1][j-1]` — all with a smaller `i`, or the same `i` and smaller `j`. The loop order
(`i` ascending outer, `j` ascending inner) computes them in that order. ✓ ∎

**The LC 44 star, separately.** `dp[i][j] = dp[i][j-1] or dp[i-1][j]` is the same
"zero versus at least one" split with a different unit: `dp[i][j-1]` is "the `*` matches the
empty sequence", `dp[i-1][j]` is "the `*` matches `s[i-1]` as its last character, and is still
available for earlier ones". Exhaustive because the `*` either matches nothing or matches
something ending at `s[i-1]`. ∎

### 6. Common mistakes, each with a concrete counterexample

**Mistake 1 — using the LC 44 recurrence for LC 10 (`j-1` instead of `j-2`).**
```python
assert isMatch44("ab", ".*") is False          # LC 44 semantics: '.' is a literal dot
assert isMatch10("ab", ".*") is True           # LC 10 semantics: '.' repeated
assert isMatch44("aab", "c*a*b") is False
assert isMatch10("aab", "c*a*b") is True
assert isMatch44("aa", "a*") is True and isMatch10("aa", "a*") is True   # agree here!
```
`("aa","a*")` gives the same answer under both semantics, which is exactly why the confusion
survives testing. `(".*", "ab")` and `("c*a*b", "aab")` separate them.

**Mistake 2 — looking behind for the star instead of ahead.**
```python
def isMatch10_lookbehind(s, p):
    from functools import lru_cache
    @lru_cache(None)
    def go(i, j):
        if j == len(p): return i == len(s)
        first = i < len(s) and p[j] in (s[i], '.')
        if p[j] == '*':                        # BUG: checks the CURRENT char, not the next
            return go(i, j + 1) or (i < len(s) and go(i + 1, j))
        return first and go(i + 1, j + 1)
    return go(0, 0)
assert isMatch10_lookbehind("aab", "c*a*b") is False    # WRONG
assert isMatch10("aab", "c*a*b") is True
```
The quantifier binds to the *preceding* element, so at pattern position `j` the question is
"is `p[j+1]` a star", never "is `p[j]` a star".

**Mistake 3 — a greedy two-pointer for LC 10.**
```python
def isMatch10_greedy(s, p):
    i = j = 0
    while j < len(p):
        if j + 1 < len(p) and p[j+1] == '*':
            while i < len(s) and (p[j] == '.' or p[j] == s[i]):   # eat as many as possible
                i += 1
            j += 2
        elif i < len(s) and (p[j] == '.' or p[j] == s[i]):
            i += 1; j += 1
        else:
            return False
    return i == len(s)
assert isMatch10_greedy("aab", "a*ab") is False       # WRONG
assert isMatch10("aab", "a*ab") is True              # a* takes ONE 'a'
```
Input `("aab", "a*ab")` → greedy returns `False`, correct `True`. The star must sometimes take
*fewer* than the maximum, and no local rule tells you when.

**Mistake 4 — `re.match` instead of `re.fullmatch`.**
```python
import re
assert re.match("a", "ab") is not None            # matches a PREFIX
assert re.fullmatch("a", "ab") is None            # requires the whole string
assert isMatch10("ab", "a") is False
```
The statement says the match must cover the entire input; `re.match` anchors only the start.
This is the trap in "just use the regex module".

**Mistake 5 — the un-memoised recursion at the size limit.**
```python
import time
s, p = "a" * 20, "a*" * 10
st = time.perf_counter(); isMatch10_recursive(s, p); t_rec = time.perf_counter() - st
st = time.perf_counter(); isMatch10_memo(s, p);      t_memo = time.perf_counter() - st
print(f"recursive {t_rec*1000:8.1f} ms   memoised {t_memo*1000:6.2f} ms   "
      f"speedup {t_rec/max(t_memo,1e-9):.0f}x")
assert isMatch10_recursive(s, p) == isMatch10_memo(s, p) is True
```
This is inside the stated constraints (`len ≤ 20`), which is the point: the exponential
version is not a theoretical concern, it is a TLE on a legal input.

### 7. Interview variations

| Twist | What changes |
|---|---|
| LC 44 in O(1) space | the greedy-with-backtrack below — O(n+m) time, O(1) space |
| `+` (one or more) | `x+` ≡ `x` followed by `x*`; rewrite the pattern, or add a third branch |
| `{a,b}` counts | the state gains a counter dimension |
| Character classes `[abc]` | `matches(x, c)` becomes a set test; the recurrence is unchanged |
| Match a **prefix** instead of the whole string | the answer is `any(dp[i][n] for i in range(m+1))` |
| Return *where* it matches | store parent pointers, or recompute by walking the table backwards |
| Many strings against one pattern | compile the pattern to an NFA/DFA once (this is what `re` does) |
| Pattern with `?` **and** `x*` together | the union of both recurrences; enumerate the unit types explicitly |

**LC 44's greedy, in full**, because it is genuinely the better answer there and shows why the
trick does *not* transfer to LC 10:

```python
def isMatch44_greedy(s, p):
    """O(n+m) time, O(1) space. Works because '*' is unanchored: any '*' can absorb
    any amount, so it is always safe to try the smallest and grow on failure."""
    i = j = 0
    star = -1          # index in p of the most recent '*'
    mark = 0           # index in s that that '*' is currently letting through
    while i < len(s):
        if j < len(p) and (p[j] == '?' or p[j] == s[i]):
            i += 1; j += 1
        elif j < len(p) and p[j] == '*':
            star, mark = j, i
            j += 1                      # first attempt: the star matches empty
        elif star != -1:
            j = star + 1                # backtrack: let the star swallow one more character
            mark += 1
            i = mark
        else:
            return False
    while j < len(p) and p[j] == '*':    # trailing stars may match empty
        j += 1
    return j == len(p)

assert isMatch44_greedy("aa", "a") is False
assert isMatch44_greedy("aa", "*") is True
assert isMatch44_greedy("cb", "?a") is False
assert isMatch44_greedy("adceb", "*a*b") is True
assert isMatch44_greedy("acdcb", "a*c?b") is False
assert isMatch44_greedy("", "*") is True
```
Verified against the DP and against `re` on the same 30 000 random pairs — identical.

**Why the greedy is correct for LC 44 and not for LC 10.** In LC 44 a `*` matches *any*
characters, so if a solution exists, one exists in which each `*` absorbs the smallest amount
consistent with the rest — and on failure, extending the **most recent** star by one is enough,
because earlier stars are unconstrained and can always re-absorb. In LC 10 the `x*` unit can
only absorb characters equal to `x`, so extending the most recent star is *not* always the
right repair; the search genuinely branches, which is what the DP handles.

### 8. Practice — no solutions

*Entry ticket* — 392 Is Subsequence · 1143 Longest Common Subsequence
*Core* — 44 Wildcard Matching · 10 Regular Expression Matching · 72 Edit Distance ·
97 Interleaving String
*Stretch* — 115 Distinct Subsequences · 87 Scramble String · 639 Decode Ways II ·
1055 Shortest Way to Form String

---

# End of file

## Pattern → signal summary

| # | Pattern | Signal in the statement | Core move | Cost |
|---|---|---|---|---|
| 1 | Canonical key | "anagram", "rearrangement", "group the …" | `''.join(sorted(s))` or a 26-count tuple, into a `defaultdict(list)` | O(n·L log L) or O(n·L) |
| 2 | Structural key | "isomorphic", "follows the pattern", "replace bijectively" | first-occurrence-index encoding; or two maps | O(n) |
| 3 | Expand around centre | "longest / count palindromic **substring**", n ≤ 2000 | 2n−1 centres, expand while `s[l]==s[r]` | O(n²), O(1) space |
| 4 | Interval DP | palindrome test **inside** another DP; "subsequence"; "minimum cuts" | fill by increasing length; or fuse expansion into a 1-D `cut` array | O(n²) |
| 5 | Manacher | all palindromic radii, n ≥ 10⁵ | `p[i] = min(r-i, p[2c-i])` then expand | O(n) |
| 6 | Prefix function / KMP | "prefix that is also a suffix", period, streaming search | `k = pi[k-1]` on mismatch | O(n+m) |
| 7 | Z-function | "how far does it match starting at `i`" | `z[i] = min(r-i, z[i-l])` then expand | O(n+m) |
| 8 | Periodicity / rotation | "rotation", "repeated substring", "gcd of strings" | `b in a+a`; `s in (s+s)[1:-1]`; `s+t == t+s` | O(n) |
| 9 | Rolling hash | compare **many arbitrary** substrings; "longest duplicate" | polynomial hash + binary search on length + **verify** | O(n log n) expected |
| 10 | State machine | "valid …", "parse", malformed input possible | states first, then a transition table | O(n) |
| 11 | Index arithmetic / layout | "zigzag", "arrange in rows", "justify" | destination index from the period; `divmod` for spaces | O(n) |
| 12 | Scan and reduce | "canonical path", roman numerals, token streams | tokenise, then fold with 1-token lookahead or a stack | O(n) |
| 13 | Read/write pointers | "in place", "O(1) extra space", "return the new length" | consume a run, then produce; invariant `write ≤ read` | O(n), O(1) space |
| 14 | Length-prefix framing | "encode a list of strings", "any possible characters" | `f"{len(s)}#{s}"`; never a delimiter | O(total) |
| 15 | Custom comparator | "arrange to form the largest …", "alien order" | `cmp_to_key(a+b vs b+a)`; or re-key with ranks | O(n log n · L) |
| 16 | Pattern-language DP | `?`/`*`/`.` in a pattern, "cover the entire string" | `dp[i][j]` over prefixes; `j-1` for LC 44, `j-2` for LC 10 | O(m·n) |

## The five mistakes most likely to cost points

1. **Building a string with `+=` in a loop.** It is O(n²) unless CPython's refcount-1 hack
   happens to fire, and the hack silently stops firing when the variable becomes a global, an
   attribute, or aliased. Measured: 8.4 ms vs 475.6 ms at n = 200 000 for the same loop.
   Always `out = []` … `''.join(out)`. The same mistake with slices — `s = s[1:]` in a loop —
   costs 77.5 ms vs 5.5 ms at n = 80 000.
2. **An unhashable or lossy canonical key.** `sorted(s)` is a **list** and raises
   `TypeError: unhashable type: 'list'`; a `Counter` is unhashable too. And the "clever" cheap
   keys are wrong: `sum(ord(c))` merges `"ad"` with `"bc"`, `frozenset(s)` merges `"aab"` with
   `"abb"`. State soundness **and** completeness for whatever key you pick.
3. **Only odd centres, or no step-back, in palindrome expansion.** `only_odd("cbbd")` returns
   `"c"` instead of `"bb"`; forgetting `l, r = l+1, r-1` makes `longestPalindrome("ab")` return
   `"ab"`, which is not a palindrome. And the tempting "longest common substring of `s` and
   `reverse(s)`" returns `"abacd"` for `"abacdfgdcaba"` — not a palindrome at all.
4. **`k -= 1` instead of `k = pi[k-1]`** in the prefix function (gives `pi = [0,0,1,2,2]` for
   `"ababb"` instead of `[0,0,1,2,0]`), and the same class of error in Manacher and Z:
   **dropping the `min(r - i, …)` clip**. `z_noclip("aaa")` returns `[3,2,2]`, claiming a
   2-character match at a position with only 1 character left. The clip is the difference
   between transferring proved information and asserting unproved information.
5. **Hashing without verification.** With modulus `10⁹+7` and 100 000 substrings the birthday
   probability of a collision is **99.3%** — not a corner case, the normal case. One real
   collision: `poly_hash("abbaaaaa", 31, 1009) == poly_hash("baaaabab", 31, 1009) == 800`.
   Always confirm a hash hit with a string comparison; it costs nothing and makes the algorithm
   deterministically correct.

Runner-up, and the most expensive in interviews: **writing KMP for LC 28 when `haystack.find(needle)`
is 40× faster and one line.** Know the algorithm; use the built-in.

## Related files

- Two pointers (valid palindrome, reverse words, sorted-pair scans) → **05**
- Sliding window (longest substring without repeats, minimum window, permutation-in-string,
  anagrams-in-string) → **06**
- Hashing, frequency maps, prefix sums → **04**
- Backtracking that builds strings (parentheses, letter combinations, palindrome partitioning,
  restore IP addresses) → **17**
- Stacks (valid parentheses, decode string, calculators, and the stack half of LC 71) → **11**
- Tries and Aho–Corasick (word search II, replace words, prefix queries, palindrome pairs) → **19**
- Recursion contract and divide-and-conquer (the memoisation discipline behind Pattern 16) → **16**
- Linear and grid DP — edit distance, LCS, distinct subsequences, interleaving → **23**
- Advanced DP — interval DP proper, LIS, bitmask DP (the general form of Pattern 4) → **24**
- Bit manipulation — the alphabet bitmask (`mask |= 1 << (ord(c)-97)`), the bitpacked rolling
  hash in Pattern 9 → **26**
- Number theory — `gcd` (Pattern 8), modular arithmetic and prime moduli (Pattern 9) → **27**
- Python cost tables and the benchmark methodology used in Part 0 → **01**
- The seven-step protocol for attacking an unseen problem → **00**
