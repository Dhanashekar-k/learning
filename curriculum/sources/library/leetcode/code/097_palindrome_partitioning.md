# Palindrome Partitioning

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/palindrome-partitioning
**Topics:** String, Dynamic Programming, Backtracking
**Main Pattern:** Backtracking over cut positions, with an O(n²) palindrome DP table for O(1) checks
**CSV Position:** 97
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are given a string `s`. We must return **every** way of chopping it into consecutive pieces
such that each piece is a palindrome.

The wording that controls everything:

- **"Partition"** means the pieces are **contiguous**, in order, non-overlapping, and together
  they cover the whole string. `"aab"` may be cut as `["a","a","b"]` or `["aa","b"]`, but never
  as `["ab","a"]` (reordering) or `["a","b"]` (not covering). This is not subsets and not
  subsequences — the only freedom is *where the cuts go*.
- **"Return all"**, not "return one", not "count them", not "return the fewest pieces". The
  deliverable is the full list, which is what makes this problem exponential rather than
  polynomial. The count variant and the minimum-cuts variant (*Palindrome Partitioning II*) are
  both solvable in O(n²) precisely because they never materialise the list.
- **Every piece must be a palindrome**, including single characters — and a single character
  always is. That innocuous fact is load-bearing: it guarantees at least one valid answer always
  exists (cut between every pair of characters), and, as section 6 shows, it is what makes the
  search waste-free.
- Pieces are non-empty. `["", "aab"]` is not a partition.
- Any output order is accepted, and so is any order of partitions in the outer list; the pieces
  *within* a partition must of course stay in their original left-to-right order.
- Constraints: `1 <= len(s) <= 16`, lowercase English letters only.

What makes it interesting: **the output itself can be exponentially large.** For `s = "aaaa…a"`
every substring is a palindrome, so every one of the `2^(n-1)` ways to place cuts is valid — at
`n = 16` that is 32 768 partitions containing 524 288 characters in total. No algorithm can be
polynomial when its output is not, so the usual question ("can I make this faster?") has to be
reframed as **"can I make sure I only pay for answers I actually produce?"** That reframing is
the whole content of the problem.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate with "contiguous" and "all" emphasised, and confirm that single characters count as
   palindromes.
2. Say the size of the answer out loud before proposing anything. `n <= 16` and an
   all-identical string gives `2^15` partitions — so an exponential algorithm is not a failure
   here, it is the *specification*.
3. Give the brute force: enumerate all `2^(n-1)` cut placements, keep the ones where every piece
   is a palindrome.
4. Then name the two things wrong with it, because they lead to two different fixes: it
   re-verifies the same substrings over and over, and it cannot abandon a bad prefix.

Something you could actually say:

> "So I'm cutting the string into consecutive chunks, every chunk has to read the same both
> ways, and I need every possible way of doing it. There are n−1 places a cut could go, so
> 2^(n−1) candidate cut sets, and with n at most 16 that's about 33 000 — small. And I should
> say up front that the answer can genuinely be that big: for a string of all the same letter,
> every cut set works. So there's no polynomial solution, and the real goal is to avoid doing
> work that doesn't turn into output.
> The brute force is to enumerate all the cut sets and filter. Two things bother me about it.
> First, it keeps re-testing the same substrings — 'is s[0..2] a palindrome' gets asked in
> thousands of different cut sets, and there are only 136 distinct substrings for n=16. Second,
> and worse, it commits to a whole cut set before checking anything, so if the first piece is
> already not a palindrome it still enumerates every possible way of cutting the rest before
> throwing all of them away.
> Both fixes are standard. I'll precompute a table of which substrings are palindromes, in
> O(n²), so each check is O(1). And I'll build the answer left to right with backtracking, so a
> bad first piece is rejected once instead of once per completion."

---

# 3. Clarifying Questions

- Is a single character a palindrome? (Yes. Confirm it, because it is what guarantees the answer
  is never empty, and it is what makes the recursion never dead-end.)
- Does the order of the partitions in the returned list matter? (No — LeetCode compares as a
  set of lists. Worth asking, because if it *did* matter you would need to pin down the
  traversal order.)
- Should the whole string count as a partition of size one when it is itself a palindrome?
  (Yes. `"aba"` must yield both `["a","b","a"]` and `["aba"]`.)
- Do you want the list, the count, or the minimum number of pieces? (These are three different
  problems with wildly different complexities, and the answer here is "the list".)
- Can pieces be empty? (No.)
- Is the input guaranteed lowercase ASCII, or should I case-fold? (Lowercase here — no filtering
  or folding, unlike *Valid Palindrome*.)
- Do you want the pieces as strings, or would index pairs do? (Index pairs cut the output memory
  substantially; worth offering.)

**Which constraints actually decide the algorithm.** `n <= 16` is the entire signal, and it says
something unusual: it is *small enough to permit exponential work*, which means exponential work
is expected. A constraint of `n <= 16` or `n <= 20` on a string or array problem almost always
means "enumerate a subset/arrangement space" — `2^16 = 65 536` and `2^20 ≈ 10^6` are both
comfortable, whereas `n <= 10^5` would be telling you the answer must be a single number, not a
list. The lowercase-only alphabet removes every complication from *Valid Palindrome* (problem 95),
leaving the enumeration as the sole content.

---

# 4. What Should I Notice?

### "Return all possible …" — this is enumeration, not optimisation

The moment a problem asks for *every* solution rather than the best one or the number of them,
dynamic programming over a scalar value stops being the answer. You cannot compress a list of
answers into a number and reconstruct it for free. Enumeration means a search tree, and a search
tree over "decisions made left to right" means **backtracking**: pick something, recurse, undo,
pick the next thing. The DP that appears in this problem is a *helper* for the predicate, not the
engine for the answer — and being clear about which role each technique is playing is half of
explaining this solution well.

### "Partition" fixes the shape of the decision

Because pieces are contiguous and cover the string, a partition is completely determined by the
set of cut positions. Equivalently — and this is the more useful framing — it is determined by a
sequence of choices of the form **"where does the next piece end?"** Choose the first piece, and
what remains is *the same problem on a suffix*. That self-similarity is what makes the recursion
natural: `partition(s)` = for each palindromic prefix `p` of `s`, prepend `p` to every partition
of the rest. There is no cleverness in this step; it is just reading the definition carefully.

### The palindrome test is asked about overlapping ranges, over and over

Any enumeration will ask "is `s[i..j]` a palindrome?" many times for the same `(i, j)`. But there
are only `n(n+1)/2` distinct substrings — **136** of them at `n = 16` — while there are 32 768
candidate cut sets. A tiny, fixed set of facts being recomputed an exponential number of times is
the textbook signal to **precompute a table**. And palindromicity has a clean recurrence
(`s[i..j]` is a palindrome iff `s[i] == s[j]` and `s[i+1..j-1]` is), so the table costs Θ(n²)
to fill.

### A single character is always a palindrome

This looks like a triviality and is actually the most important structural fact in the problem.
It means that from **any** position `start < n`, the choice `end = start` is always available.
So a backtracking search from `start` can never reach a state with no legal move — every node in
the recursion tree leads to at least one complete partition. There are **no dead branches**.
That is what converts backtracking from "hopefully prunes a lot" into "provably pays only for
output", and it is the argument that makes section 11 defensible.

### `n <= 16`, and the answer is a list

Two facts that must be read together. Small `n` permits exponential time; a list-shaped answer
*requires* it, because `"a" * 16` has 32 768 partitions. So do not go looking for a polynomial
algorithm — there is a hard information-theoretic reason none exists. What you *can* control is
the constant of proportionality against the output size, and whether inputs with few answers are
cheap.

---

# 5. Brute-Force Approach

## Intuition

A partition is exactly a choice of which of the `n - 1` gaps between adjacent characters become
cuts. So enumerate all subsets of gaps — one per bit pattern of an `(n-1)`-bit integer — build
the resulting pieces, and keep the patterns whose pieces are all palindromes. Generate first,
filter second.

## Algorithm

1. Let `n = len(s)`. Loop `mask` from `0` to `2^(n-1) - 1`.
2. For each `mask`, walk the gaps `0 … n-2`. Whenever bit `gap` is set, close the current piece
   at `s[start .. gap]` and start a new one at `gap + 1`.
3. After the walk, append the final piece `s[start:]`.
4. If every piece equals its own reverse, add the piece list to the results.
5. Return the results.

## Python Code

```python
from typing import List


class Solution:
    def partition(self, s: str) -> List[List[str]]:
        n = len(s)
        results = []

        # There are n-1 gaps between neighbouring characters. Each subset of
        # gaps is one way to cut the string, so enumerate all 2^(n-1) of them.
        for mask in range(1 << (n - 1)):
            pieces = []
            start = 0
            for gap in range(n - 1):
                if mask & (1 << gap):
                    pieces.append(s[start:gap + 1])
                    start = gap + 1
            pieces.append(s[start:])

            if all(piece == piece[::-1] for piece in pieces):
                results.append(pieces)

        return results
```

## Time Complexity

There are `2^(n-1)` masks. For each one:

- the gap loop runs `n - 1` times: **O(n)**;
- building the pieces copies every character of `s` exactly once across all pieces, since the
  pieces are disjoint and cover the string: **O(n)**;
- checking the pieces reverses and compares each one, and again the piece lengths sum to `n`:
  **O(n)**.

So each mask costs Θ(n) and the total is **Θ(n · 2^n)**. At `n = 16` that is about
`16 × 32768 ≈ 5 × 10^5` character operations — fast in absolute terms, which is why this passes.

The number that matters is not the total but its *shape*: this cost is **the same for every input
of length n**. `"aaaaaaaaaaaaaaaa"` and `"abcdefghijklmnop"` cost identically, even though the
first has 32 768 answers and the second has exactly one.

## Space Complexity

**O(n)** auxiliary per mask — `pieces` holds at most `n` strings totalling `n` characters, and it
is discarded between iterations. The output itself is Θ(n · P) where `P` is the number of valid
partitions, but that is the return value, not auxiliary space.

## Why This Approach Is Too Slow / Not Ideal

Two distinct wastes, and they call for two different fixes:

1. **The same substrings are re-verified exponentially often.** Ask how many times the brute
   force checks whether `s[0..1]` is a palindrome. It is a piece in every mask whose bit 1 is set
   and whose bit 0 is not — that is `2^(n-3)` masks, or 8 192 of them at `n = 16`. And there are
   only 136 distinct substrings in the whole problem. We are re-deriving 136 facts tens of
   thousands of times, from scratch, at O(n) each.

2. **A doomed prefix is discovered once per completion, not once.** Take `s = "abcdefghijklmnop"`
   — all distinct, so the only valid partition is the sixteen single characters. Consider the
   masks whose first piece is `"ab"`. That piece is not a palindrome, so all of them fail — but
   the brute force does not know that until it has built the *entire* cut set. There are
   `2^13 = 8192` such masks, and it discovers the same fact, `"ab" is not a palindrome`, in every
   single one of them. Generate-then-filter has no mechanism for abandoning a bad partial answer,
   because it never has a partial answer to abandon.

The second waste is the serious one. It is why the cost is Θ(n · 2^n) *regardless of the input*:
the algorithm cannot be cheap on inputs with few answers, because it visits the whole candidate
space before it looks at any of it.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Two clearly separable kinds, and separating them is what produces a two-part solution rather than
a vague "use backtracking".

**(a) Repeated evaluation of a small, fixed set of predicates.** The question "is `s[i..j]` a
palindrome?" has `n(n+1)/2` distinct instances — 136 at `n = 16`. The brute force asks these
questions `Θ(n · 2^n)` times in total. Worse, each individual answer is recomputed from the
characters every time, at O(j − i) cost, when the answers for shorter ranges were already
available and could have been reused: `s[i..j]` is a palindrome exactly when `s[i] == s[j]` and
`s[i+1..j-1]` is — so even a *single* palindrome check is redoing work that a shorter check
already did.

**(b) Repeated exploration of doomed subtrees.** This is the structural waste. Every mask is an
independent, from-scratch experiment: nothing learned by mask `m` is carried into mask `m + 1`,
even though consecutive masks usually share a long prefix of cut decisions. Concretely, once
`"ab"` has been shown not to be a palindrome, **every** cut set beginning with `"ab"` is dead —
`2^(n-3)` of them — but the brute force has no representation of "cut sets beginning with `ab`",
so it cannot kill them as a group. It only knows about complete candidates.

## What information do I wish I had?

Two wishes, matching the two wastes:

> **Wish 1:** "Given any `i` and `j`, I wish I could ask *is `s[i..j]` a palindrome?* in O(1),
> instead of walking the substring every time."

> **Wish 2:** "I wish I could commit to the pieces one at a time, left to right, so that the
> moment a piece fails I abandon **all** the completions that would have contained it — as a
> single act, not once per completion."

Wish 2 is the one that changes the complexity class of the algorithm's *behaviour*, so it is
worth phrasing precisely: I want to enumerate over **partial** partitions, not complete ones,
because only a partial partition can be rejected early. That is a statement about the shape of
the search, and it points directly at a recursion whose state is "how much of the string have I
already covered?"

## What data structure or technique provides that?

**Wish 1 — an n × n boolean DP table.** Define `is_pal[i][j]` = "`s[i..j]` inclusive is a
palindrome", with the recurrence

> `is_pal[i][j] = (s[i] == s[j]) and (j - i < 2 or is_pal[i+1][j-1])`

The `j - i < 2` clause is the base case, covering both a single character (`j == i`) and an
adjacent pair (`j == i + 1`), where the "interior" is empty and therefore vacuously a palindrome.

The **fill order is a real constraint, not a style choice**. Computing `is_pal[i][j]` reads
`is_pal[i+1][j-1]` — one row *below* and one column *left*. So row `i` depends on row `i + 1`,
which means `i` must run **downwards** from `n - 1` to `0`, with `j` running upwards from `i`.
Get this backwards and the reads return the default `False`, which silently rejects every
palindrome of length 3 or more: `"abba"` would come out as not-a-palindrome and vanish from the
answer. Building the table costs Θ(n²) time and Θ(n²) space, once, and then every query is a
single array lookup.

**Wish 2 — backtracking (DFS) over cut positions.** Carry one integer of state, `start`, meaning
"`s[0 .. start-1]` has already been cut into palindromes, which are sitting in `current`". At
each node, try every possible end for the next piece: `end` from `start` to `n - 1`. If
`is_pal[start][end]`, push `s[start..end]` onto `current`, recurse on `end + 1`, then pop it back
off. When `start` reaches `n`, `current` is a complete valid partition — snapshot it into the
results.

The rejection is now free: if `is_pal[start][end]` is false, we simply do not descend, and every
partition that would have used that piece is eliminated in one test rather than one test per
partition.

And here is where the "a single character is always a palindrome" observation pays off. For any
`start < n`, `is_pal[start][start]` is `True`, so **every node has at least one child that leads
to a complete answer**. The search tree has no dead ends at all: every node lies on a path to at
least one real output. Backtracking usually only *hopes* to prune well; here we can prove there
is nothing to prune away.

## What complexity does that remove?

- **Palindrome checking** collapses from `Θ(n · 2^n)` character comparisons scattered across the
  run to `Θ(n²)` once, plus O(1) per query. At `n = 16`: 256 table cells replace hundreds of
  thousands of comparisons.
- **Doomed exploration disappears entirely.** The brute force's cost is `Θ(n · 2^n)` on every
  input; the optimal's cost is proportional to the number of *partial* partitions, which is
  proportional to the number of answers it actually returns. The algorithm becomes
  **output-sensitive**.
- The concrete difference on an input with one answer, `s = "abcdefghijklmnop"`: the brute force
  does 32 768 masks × Θ(16) ≈ 5 × 10⁵ operations. The optimal fills a 256-cell table and then
  walks a **single** root-to-leaf path of depth 16, each node scanning at most 16 table entries —
  a few hundred operations. Roughly a thousandfold difference, on an input where the two are
  asked for identical output.
- On the worst-case input `s = "a" * 16`, the two costs converge to within a constant factor,
  because there the brute force's `2^(n-1)` candidates are *all* answers. That is not a failure
  of the optimisation — it is the point at which the output size catches up with the search
  space, and no algorithm can do better.

The honest summary: **worst-case time is unchanged asymptotically (both are exponential, and must
be), but the optimal solution's cost is tied to the size of its output rather than to the size of
the search space.** That is the right claim, and it is stronger and more accurate than "backtracking
is faster than brute force".

---

# 7. Optimal Approach

## Core Idea

Two phases.

**Phase 1 — precompute.** Fill an `n × n` boolean table `is_pal` where `is_pal[i][j]` says
whether `s[i..j]` is a palindrome, using the recurrence above with `i` descending.

**Phase 2 — enumerate.** Depth-first search over "where does the next piece end?". Maintain
`current`, the list of pieces committed so far, and a cursor `start` marking how much of `s` they
cover. For each `end` in `start … n-1` with `is_pal[start][end]` true, append `s[start..end]`,
recurse from `end + 1`, then pop. When `start == n`, take a **copy** of `current` and record it.

## Why This Works

Every partition of `s` is uniquely described by the sequence of its piece lengths, and the search
enumerates exactly those sequences: at depth `d` the loop over `end` tries every possible length
for the `d`-th piece, and the `is_pal` guard admits precisely the lengths that make it a
palindrome. Nothing valid is skipped because the loop covers all lengths; nothing invalid is
emitted because the guard is exact; nothing is emitted twice because two different partitions
must differ in some piece's length and therefore diverge at that node into different branches.

## Invariant

**At every call to `backtrack(start)`:**

1. `0 <= start <= n`.
2. `current` holds a list of non-empty strings, each a palindrome, whose concatenation is exactly
   `s[0 .. start-1]`. (When `start == 0`, `current` is empty and the concatenation is the empty
   string.)
3. `results` holds a snapshot of every complete partition already discovered — genuinely
   independent lists, not aliases of `current`.

**Across the loop body**, the *restoration* invariant: after `current.append(piece)`,
`backtrack(end + 1)`, `current.pop()`, the list `current` is bitwise identical to what it was
before the append. This is what lets a single mutable list serve every branch of the tree. The
`append`/`pop` must be an unconditional pair around the recursive call — an early `return` or a
`continue` between them would leave a stale piece behind and corrupt every subsequent branch.

**For the table**, after phase 1: `is_pal[i][j]` is correct for every `0 <= i <= j < n`. Entries
with `i > j` are never read (the loop only produces `end >= start`) and remain `False`.

---

# 8. Step-by-Step Optimal Algorithm

1. Let `n = len(s)`. Allocate `is_pal` as an `n × n` grid of `False`.
2. For `i` from `n - 1` down to `0`:
3. &nbsp;&nbsp;For `j` from `i` up to `n - 1`:
4. &nbsp;&nbsp;&nbsp;&nbsp;Set `is_pal[i][j] = True` if `s[i] == s[j]` **and**
   (`j - i < 2` **or** `is_pal[i+1][j-1]`).
   The `j - i < 2` disjunct handles length 1 and length 2, where the interior is empty.
5. Create an empty list `results` for finished partitions and an empty list `current` for the
   pieces of the partition being built.
6. Define `backtrack(start)`:
7. &nbsp;&nbsp;If `start == n`: append `current[:]` — a **copy** — to `results` and return.
8. &nbsp;&nbsp;For `end` from `start` to `n - 1`:
9. &nbsp;&nbsp;&nbsp;&nbsp;If `is_pal[start][end]` is `False`, skip this `end`.
10. &nbsp;&nbsp;&nbsp;&nbsp;Append `s[start:end+1]` to `current`.
11. &nbsp;&nbsp;&nbsp;&nbsp;Call `backtrack(end + 1)`.
12. &nbsp;&nbsp;&nbsp;&nbsp;Pop the last element off `current`.
13. Call `backtrack(0)` and return `results`.

Three places where an off-by-one will silently change the answer: step 4's `j - i < 2` (writing
`j - i < 1` loses every even-length palindrome), step 10's `s[start:end+1]` (Python slices are
half-open, so the `+1` is what makes `end` inclusive), and step 11's `end + 1` (passing `end`
re-processes the last character forever and blows the recursion stack).

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def partition(self, s: str) -> List[List[str]]:
        n = len(s)

        # is_pal[i][j] is True exactly when s[i..j] (inclusive) is a palindrome.
        # Filling i downwards guarantees row i+1 is already complete.
        is_pal = [[False] * n for _ in range(n)]
        for i in range(n - 1, -1, -1):
            for j in range(i, n):
                if s[i] == s[j] and (j - i < 2 or is_pal[i + 1][j - 1]):
                    is_pal[i][j] = True

        results: List[List[str]] = []
        current: List[str] = []

        def backtrack(start: int) -> None:
            if start == n:
                results.append(current[:])  # snapshot: current keeps mutating
                return

            for end in range(start, n):
                if is_pal[start][end]:
                    current.append(s[start:end + 1])
                    backtrack(end + 1)
                    current.pop()

        backtrack(0)
        return results
```

---

# 10. Optimal Complexity

Let `P` be the number of palindromic partitions of `s` — the size of the answer — and `N` the
number of nodes in the recursion tree.

## Time Complexity

**Phase 1, the table: Θ(n²).** The double loop runs `n(n+1)/2` times and each body is O(1): one
character comparison, one subtraction, one array read, one array write. No amortisation, no
hidden cost.

**Phase 2, the enumeration.** Account per node:

- Each node runs a loop of at most `n - start <= n` iterations, each a single table lookup:
  **O(n)** per node.
- For each accepted `end`, it slices `s[start:end+1]`, costing O(piece length). The piece lengths
  along any root-to-leaf path sum to exactly `n`, so charging each slice to the child it creates,
  the slicing across a full path is O(n) — and across the tree it is O(n) per node in the worst
  case.
- Each leaf copies `current[:]`, which is O(n) since a partition has at most `n` pieces.

So phase 2 is **O(n · N)**.

**Bounding `N`.** This is where the "no dead ends" property does its work. Every node has at least
one child (choosing `end = start` is always legal, since a single character is always a
palindrome), so every node lies on a path to at least one leaf. Each leaf has at most `n + 1`
ancestors, so `N <= (n + 1) · P`. In the worst case this bound is very loose: for `s = "a" * n`
the nodes correspond one-to-one with the compositions of `0, 1, …, n`, giving exactly
`1 + (1 + 2 + 4 + … + 2^{n-1}) = 2^n` nodes against `P = 2^{n-1}` leaves — i.e. `N = 2P` exactly.

Putting it together: **O(n² + n · N)**, which is at worst **O(n² + n² · P)** and, on the
maximal input `s = "a" * n`, exactly **Θ(n · 2^n)**. At `n = 16` that is roughly
`16 × 65536 ≈ 10^6` operations — a fraction of a second.

The point to stress is the *form* of the bound, not the number: the brute force's `Θ(n · 2^n)`
holds for every input, while this one is proportional to `P`. On `s = "abcdefghijklmnop"`
(`P = 1`) it is `Θ(n²)` — the table dominates, and the enumeration is a single path.

## Space Complexity

**Θ(n²) auxiliary**, dominated entirely by the `is_pal` table's `n²` booleans (256 at the
maximum constraint). On top of that:

- `current` holds at most `n` pieces: O(n).
- Recursion depth is at most `n`, because `start` strictly increases by at least 1 per level:
  O(n) stack frames. At `n = 16` this is nowhere near Python's default limit.

**The returned list is Θ(n · P)** — up to `16 × 32768 = 524 288` characters at the maximum
constraint — but that is output, not auxiliary. It is worth stating separately, because it is
the term that actually dominates memory in practice and it is not something any algorithm can
reduce while still returning strings.

---

# 11. Why Is This Optimal?

**No polynomial-time algorithm can exist, and this is provable rather than a guess.** For
`s = "a" * n`, every substring is a palindrome, so every one of the `2^(n-1)` placements of cuts
yields a valid partition. The correct output therefore contains `2^(n-1)` lists totalling
`n · 2^(n-1)` characters. Any algorithm that returns them must write them, so its running time is
**Ω(n · 2^n)** on that input. There is no polynomial bound to aim for, and a candidate who
promises one has misread the problem.

So the only meaningful standard is **output sensitivity**: does the algorithm's cost scale with
the size of the answer rather than the size of the search space? This one does, for a reason we
can state exactly:

1. Every node of the recursion tree has at least one child, because `is_pal[start][start]` is
   always `True`. Hence no node is a dead end and every node lies on a path to real output.
2. Each node costs O(n).
3. Therefore the total enumeration cost is O(n · N) with `N` bounded by the number of partial
   partitions, which is between `P` and `(n + 1) · P`.

On the maximal input the algorithm does `Θ(n · 2^n)` work to produce `Θ(n · 2^n)` characters of
output — **within a constant factor of the lower bound.** That is as strong a claim as this
problem admits.

**Where it is *not* optimal**, and worth saying:

- **The Θ(n²) table is unconditional.** On inputs with a tiny answer it is the dominant cost:
  `"abcdefghijklmnop"` spends 256 cell-fills to produce a 16-character answer. A memoised
  `is_palindrome(i, j)` computes only the entries actually queried, which is strictly fewer.
  At `n = 16` this is irrelevant; at `n = 5000` in the counting variant it matters, and Manacher's
  algorithm answers the same queries in O(1) after Θ(n) preprocessing, reducing the space term
  from Θ(n²) to Θ(n).
- **The pieces are materialised as new strings.** Returning `(start, end)` index pairs would cut
  the output memory by a large constant without changing the asymptotics — a fair follow-up
  offer.
- **Shared suffixes are re-explored.** The partitions of `s[k:]` are recomputed once for every
  distinct way of covering `s[:k]`. Caching them (section 21) removes that recomputation but does
  **not** improve the asymptotics, because assembling the cached results still costs Θ(output) —
  and it makes the memory much worse. This is a case where the obvious "add memoisation" reflex
  is genuinely not an improvement, and being able to say why is worth more than the optimisation
  would have been.

---

# 12. Correctness Reasoning

### The table is correct

By induction on the range length `L = j - i + 1`, for all `0 <= i <= j < n`.

*Base, L = 1.* `j == i`, so `s[i] == s[j]` holds and `j - i = 0 < 2`, giving `True` — and a
single character is a palindrome.

*Base, L = 2.* `j = i + 1`, and `j - i = 1 < 2`, so the entry is `True` exactly when
`s[i] == s[j]` — which is exactly when a two-character string is a palindrome.

*Step, L >= 3.* `s[i..j]` is a palindrome iff its first and last characters match **and** the
interior `s[i+1..j-1]` is a palindrome — that is the definition applied to the outermost pair.
The interior has length `L - 2 >= 1`, so by the induction hypothesis `is_pal[i+1][j-1]` is
correct. The formula reads exactly this conjunction, so the entry is correct.

*The fill order supplies the hypothesis when it is needed.* Computing `is_pal[i][j]` reads
`is_pal[i+1][j-1]`, which lives in row `i + 1`. The outer loop runs `i` from `n - 1` downwards,
so row `i + 1` is entirely complete before row `i` begins. (The inner `j` direction is
immaterial for this dependency, since the read is from a different row — but ascending `j` is
the conventional and readable choice.) Reversing the outer loop is not a stylistic variation: it
makes every read return the initial `False`, so `"abba"` is judged not a palindrome and
disappears from the output.

### The enumeration is sound — everything it emits is a valid partition

By invariant (2) of section 7, maintained inductively: `backtrack(0)` is called with `current`
empty, covering `s[0..-1]` — the empty prefix. If a call at `start` satisfies the invariant and
appends `s[start..end]` with `is_pal[start][end]` true, then the appended piece is a non-empty
palindrome and the concatenation now covers `s[0..end]`, so the recursive call at `end + 1`
satisfies the invariant. Consequently, whenever `start == n`, `current` is a list of palindromes
concatenating to all of `s` — a valid partition. Nothing else is ever recorded.

### The enumeration is complete — every valid partition is emitted

Let `[p₁, p₂, …, p_m]` be any valid partition, with `p₁ = s[0 .. e₁]`. The top-level loop runs
`end` over all of `0 … n-1`, so it reaches `end = e₁`; since `p₁` is a palindrome,
`is_pal[0][e₁]` is `True` and the search descends with `current = [p₁]`. The remaining pieces
`[p₂, …, p_m]` form a valid partition of `s[e₁+1 ..]`, so by induction on the number of remaining
pieces the same argument applies at each subsequent level. After `m` levels `start == n` and the
partition is recorded.

### Nothing is emitted twice

A partition is uniquely determined by its sequence of piece end-positions. Two distinct partitions
have sequences that first differ at some index `d`; the two searches agree for the first `d`
pieces (so they are at the same tree node) and then take different values of `end` in that node's
loop. Distinct `end` values are distinct loop iterations, so the two partitions are produced on
different branches. And a single branch records exactly one result, at its leaf. Hence a bijection
between valid partitions and recorded results.

### The snapshot is not optional

`results.append(current[:])` copies. Writing `results.append(current)` stores a *reference* to the
one list that every branch shares. Since backtracking pops everything back off, by the time
`backtrack(0)` returns that shared list is empty — so `partition("aab")` would return
`[[], []]`: the right *number* of answers, all of them empty. This is a favourite interview bug
precisely because the count comes out right and only the contents are wrong.

### Termination

`backtrack(end + 1)` is always called with `end >= start`, so the argument is at least
`start + 1`: the cursor strictly increases at every level. Since it starts at 0 and the base case
fires at `n`, the recursion depth is at most `n`, and each node's loop is a bounded `for`. No
infinite descent is possible.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Minimum input, `n = 1` | `"a"` → `[["a"]]` | An empty table loop, or a base case that never fires, returning `[]` | `is_pal[0][0]` is `True` by the `j - i < 2` clause; `backtrack(1)` hits `start == n` and records `["a"]` |
| No multi-character palindrome anywhere | `"abc"` → `[["a","b","c"]]` | Returning `[]` because no "interesting" piece exists | Single characters are always palindromic, so exactly one partition is produced — and this is the input that proves the answer is never empty |
| Even-length palindromic piece | `"abba"` → 3 partitions incl. `["a","bb","a"]` and `["abba"]` | Writing the base case as `j - i < 1`, which rejects `"bb"` and then also `"abba"` | `j - i < 2` covers both length 1 and length 2 |
| Table filled in the wrong direction | `"abba"`, `"aabaa"` | `for i in range(n)` ascending reads `is_pal[i+1][j-1]` before it is written, so it is `False` and every length-≥3 palindrome is lost | The outer loop runs `i` from `n-1` down to `0`, so row `i+1` is always complete first |
| The whole string is itself a palindrome | `"aba"` → must include `["aba"]` | `for end in range(start, n - 1)` — an exclusive upper bound that never offers the final character | `range(start, n)` lets `end` reach `n - 1`, producing the one-piece partition |
| Shared mutable accumulator | any input with ≥ 1 answer | `results.append(current)` stores aliases; all results end up `[]` after backtracking unwinds | `current[:]` takes an independent snapshot at the leaf |
| Missing or misplaced `pop` | `"aab"` | Pieces from an abandoned branch leak into the next one, producing partitions that do not reassemble into `s` | `append` / recurse / `pop` is an unconditional triple, so `current` is restored on every path |
| Maximum blow-up | `"a" * 16` → 32 768 partitions | Assuming the output is small; forgetting that no polynomial bound exists | Every node leads to real output, so the run is Θ(output); ~10⁶ operations, well within limits |

---

# 14. Dry Run the Optimal Solution

`s = "aab"`, `n = 3`.

**Phase 1 — the table.** Filling `i` from 2 down to 0:

| i | j | `s[i]` vs `s[j]` | `j - i < 2`? | reads `is_pal[i+1][j-1]` | result |
| - | - | ---------------- | ------------ | ------------------------ | ------ |
| 2 | 2 | `b` = `b` ✔ | yes | — | `is_pal[2][2] = True` |
| 1 | 1 | `a` = `a` ✔ | yes | — | `is_pal[1][1] = True` |
| 1 | 2 | `a` ≠ `b` ✘ | — | — | `is_pal[1][2] = False` |
| 0 | 0 | `a` = `a` ✔ | yes | — | `is_pal[0][0] = True` |
| 0 | 1 | `a` = `a` ✔ | yes | — | `is_pal[0][1] = True` (`"aa"`) |
| 0 | 2 | `a` ≠ `b` ✘ | — | — | `is_pal[0][2] = False` |

**Phase 2 — the search.**

| step | call | `current` on entry | `end` | `is_pal[start][end]` | action |
| ---- | ---- | ------------------ | ----: | -------------------- | ------ |
| 1 | `backtrack(0)` | `[]` | 0 | `True` (`"a"`) | push `"a"`, descend |
| 2 | `backtrack(1)` | `["a"]` | 1 | `True` (`"a"`) | push `"a"`, descend |
| 3 | `backtrack(2)` | `["a","a"]` | 2 | `True` (`"b"`) | push `"b"`, descend |
| 4 | `backtrack(3)` | `["a","a","b"]` | — | — | `start == n` → **record `["a","a","b"]`** |
| 5 | back in step 3 | `["a","a","b"]` | — | — | pop `"b"`; loop exhausted; return |
| 6 | back in step 2 | `["a","a"]` | 2 | `False` (`"ab"`) | skip — one test kills this whole branch |
| 7 | back in step 2 | `["a","a"]` | — | — | pop `"a"`; loop exhausted; return |
| 8 | back in step 1 | `["a"]` | 1 | `True` (`"aa"`) | pop `"a"` first, then push `"aa"`, descend |
| 9 | `backtrack(2)` | `["aa"]` | 2 | `True` (`"b"`) | push `"b"`, descend |
| 10 | `backtrack(3)` | `["aa","b"]` | — | — | `start == n` → **record `["aa","b"]`** |
| 11 | unwind | `["aa"]` → `[]` | 2 | `False` (`"aab"`) | pop back to empty; top-level `end = 2` rejected |
| 12 | — | `[]` | — | — | return `[["a","a","b"], ["aa","b"]]` |

Matching the expected output, in that exact order. Two things worth noticing: step 6 is the
pruning in action — a single `False` lookup eliminates a subtree that the brute force would have
enumerated and rejected element by element; and step 4 records a snapshot, which is why step 5's
`pop` does not damage the result already stored.

---

# 15. How I Would Explain This While Coding

> "The answer here is a list of every valid cutting, and I want to flag straight away that this
> list can be exponentially long — for a string of sixteen identical letters, every one of the
> 2^15 cut sets works. So there's no polynomial algorithm; the goal is to not waste work on
> anything that doesn't become output.
> The brute force is: enumerate all 2^(n−1) subsets of gap positions, build the pieces, keep the
> ones where every piece is a palindrome. It's Θ(n · 2^n), and crucially that's the cost on
> *every* input, even one with a single answer, because it commits to a whole cut set before
> checking anything.
> Two fixes. First, precompute palindromicity. There are only n(n+1)/2 distinct substrings —
> 136 at n=16 — and the brute force keeps re-deriving them. `s[i..j]` is a palindrome when the
> ends match and the interior is a palindrome, so I'll fill an n × n table. The fill order
> matters: computing row i reads row i+1, so I loop i downwards. If I loop upwards I read
> uninitialised False entries and quietly lose every palindrome of length three or more.
> Second, build the answer left to right instead of all at once. I carry a cursor for how much of
> the string is covered, and at each step I try every possible end for the next piece. If the
> table says that piece isn't a palindrome, I don't descend — and that one test kills every
> completion that would have used it, instead of rediscovering the same failure thousands of
> times.
> And here's the reason this is genuinely output-sensitive rather than just 'hopefully faster':
> a single character is always a palindrome, so from any position there's always at least one
> legal move. The search tree has no dead ends — every node leads to a real answer — so all the
> work turns into output.
> When the cursor reaches the end I record a *copy* of the current piece list. That copy is not
> optional: it's one shared mutable list, and if I append the list itself, backtracking empties
> it and I get the right number of answers, all of them empty.
> Cost: Θ(n²) for the table, then O(n) per node with the node count proportional to the number of
> partitions. At worst that's Θ(n · 2^n), which matches the size of the output, so it's within a
> constant factor of the best possible."

---

# 16. How I Should Code It in an Interview

1. **Build the table first, as its own block**, and say what `is_pal[i][j]` means before you
   write the loops. Getting the predicate solid makes the search almost transcription.
2. **State the fill direction out loud as you type it**: "`i` goes downwards because the
   recurrence reads row `i + 1`." This is the line an interviewer will check, and narrating it is
   cheaper than debugging it.
3. **Write the base case of `backtrack` before the loop.** `if start == n: record; return` at the
   top means the loop below never has to worry about running off the end.
4. **Name the loop variable `end`, not `i` or `j`.** You already have `i`/`j` in the table above,
   and the single most common source of confusion in this problem is mixing table coordinates
   with search coordinates.
5. **Write `append` / recurse / `pop` as three consecutive lines** with nothing between them —
   no `continue`, no early `return`, no conditional. Type all three before you type anything
   else, so the pair can never be separated.
6. Call `backtrack(0)` and return `results`.

Order-of-operations traps that actually bite here:

> **Snapshot, do not alias.** `results.append(current[:])` — with the slice. Appending `current`
> itself gives you the right number of results, every one of them empty by the time the function
> returns, because they are all the same list. `list(current)` and `current.copy()` are equally
> fine; `current` alone is not.

> **Pop after the recursive call, unconditionally.** The `pop` undoes the `append` for *this*
> branch. If a `continue` or an early `return` slips between them, the leftover piece pollutes
> every sibling branch, and the symptom — partitions that do not reassemble into `s` — appears
> far from the cause.

> **Fill the table before you use it, and fill it downwards.** Filling `i` ascending reads
> `is_pal[i+1][j-1]` while it is still the initial `False`, so `"abba"` is rejected and the
> answer silently loses partitions. `"abba"` is the two-line test that catches it.

> **`j - i < 2`, not `j - i < 1`.** The base case must cover both a single character *and* an
> adjacent equal pair, since a length-2 palindrome's interior is empty. With `< 1`, `"bb"` is
> rejected, and then so is everything containing it.

> **Inclusive ends: `s[start:end+1]` and `backtrack(end + 1)`.** The `end` in the loop is the
> index of the piece's last character, so both expressions need the `+1`. Passing `end` to the
> recursion re-processes that character forever and hits the recursion limit; slicing
> `s[start:end]` drops the last character of every piece and produces partitions that do not
> cover `s`.

> **`range(start, n)`, not `range(start, n - 1)`.** The last character must be allowed to end a
> piece, otherwise the one-piece partition of a palindromic string never appears.

If you are short on time, a memoised `is_palindrome(i, j)` helper (`@lru_cache`, two pointers
inside) is a perfectly acceptable substitute for the table and is faster to write correctly under
pressure. Say that you are trading the table's guaranteed Θ(n²) for lazy computation of only the
entries you touch, and that the asymptotics do not change.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
s = "aab"
Expected: [["a","a","b"], ["aa","b"]]
The official example. Catches an inclusive/exclusive slice error (which would yield pieces that
do not reassemble into s) and a missing base case.
```

```text
s = "a"
Expected: [["a"]]
Minimum input. Catches a table loop that does not run for n = 1, and a base case that fires on
start > n instead of start == n.
```

```text
s = "abc"
Expected: [["a","b","c"]]
No multi-character palindrome exists. Catches a solution that returns [] when nothing
"interesting" is found, and confirms single characters are treated as palindromes - which is what
guarantees the answer is never empty.
```

```text
s = "abba"
Expected: [["a","b","b","a"], ["a","bb","a"], ["abba"]]
The DP test. `j - i < 1` instead of `j - i < 2` loses "bb" and then "abba"; filling the table
with i ascending loses "abba" as well. Both bugs show up here and nowhere in "aab".
```

```text
s = "aaa"
Expected: [["a","a","a"], ["a","aa"], ["aa","a"], ["aaa"]]
Exactly 2^(n-1) = 4 partitions. Catches the aliasing bug directly: appending `current` instead of
`current[:]` returns four lists, all of them empty. Count right, contents wrong.
```

```text
s = "aaaaaaaaaaaaaaaa"   (16 characters)
Expected: 32768 partitions, each reassembling to s
Maximum-constraint blow-up. Confirms nothing quadratic-per-partition creeps in, and that the
recursion depth (16) is fine. Assert the count and the reassembly, not the literal list.
```

---

# 18. Common Interview Mistakes

- **`results.append(current)` instead of `results.append(current[:])`.** The single most common
  bug in every backtracking problem, and especially deceptive here because the number of results
  is correct and only their contents are wrong.
- **Forgetting the `pop`, or letting a `continue` separate it from the `append`.** The
  accumulator then carries stale pieces into sibling branches, producing partitions that do not
  concatenate back to `s`.
- **Filling the DP table with `i` ascending.** Reads uninitialised entries, so every palindrome of
  length ≥ 3 is judged false and vanishes. `"abba"` catches it instantly; `"aab"` does not.
- **Writing the base case as `j - i < 1`**, which rejects two-character palindromes and cascades
  into rejecting anything that contains one.
- **Slicing `s[start:end]` instead of `s[start:end+1]`**, or recursing on `end` instead of
  `end + 1`. The first loses a character per piece; the second recurses forever.
- **`for end in range(start, n - 1)`**, which never lets a piece end at the last character, so a
  palindromic whole string never appears as a one-piece answer.
- **Re-checking palindromicity inside the recursion with a fresh O(n) scan** and then claiming the
  table was an optimisation. If the check is still O(n) per node, the table bought nothing —
  either use it or drop it, but do not describe an algorithm you did not write.
- **Trying to make it polynomial.** The output can be Θ(n · 2^n) characters; there is nothing to
  find. Candidates who spend the interview hunting for a polynomial DP have misidentified the
  problem — that DP exists, but it answers the *count* or the *minimum cuts*, not this question.
- **Confusing this with *Palindrome Partitioning II*.** That one asks for the minimum number of
  cuts and is a clean O(n²) DP with no enumeration at all. Knowing both, and knowing which
  question the constraint size is telling you is being asked, is the real skill.
- **Deduplicating the output.** Not needed — distinct branches produce distinct partitions by
  construction. Adding a `set` of tuples wastes time and signals you have not thought about why
  duplicates cannot arise.

---

# 19. Pattern Recognition

## Main Pattern

**Backtracking over split points (enumerate all decompositions), accelerated by a precomputed
interval-DP predicate table.** Two techniques doing two different jobs: the DFS produces the
answers, the table makes each decision O(1).

## What clues should make me think of it?

- **"Return all …"** rather than "count" or "find the minimum". Enumeration means a search tree,
  and a search tree over sequential choices means backtracking.
- **The structure being built is a sequence of contiguous pieces** — a partition, a segmentation,
  a decoding. Then the natural state is a single cursor ("how much have I covered?") and the
  natural choice is "how long is the next piece?". Compare *Word Break II* and *Restore IP
  Addresses*, which are the same shape with a different piece-validity predicate.
- **A tiny `n`** — 16, 20, maybe 25. That is a licence for exponential work and usually a
  requirement for it.
- **A predicate over ranges that gets asked repeatedly for overlapping ranges.** `n(n+1)/2`
  possible questions and exponentially many askings is the signal to precompute. If the predicate
  has a recurrence in terms of shorter ranges — as palindromicity does — the precomputation is an
  interval DP.
- **A guarantee that the smallest piece is always valid** (here, one character). That tells you
  the search never dead-ends, which is what lets you claim output sensitivity rather than just
  hoping the pruning helps.

## When should I NOT use this pattern?

- **When you only need the count.** Then a one-dimensional DP over suffixes —
  `ways[i] = Σ ways[j+1]` over palindromic `s[i..j]` — is O(n²) time and O(n) space, and it works
  for `n` in the thousands. Enumerating and counting would be exponentially worse for the same
  answer.
- **When you only need the optimum.** *Palindrome Partitioning II* (minimum cuts) is
  `cuts[i] = min(1 + cuts[j+1])` over palindromic `s[i..j]`, again O(n²). Enumerating every
  partition to take a minimum is the classic beginner error.
- **When `n` is large.** At `n = 30` the output alone is over half a billion partitions. If the
  constraints allow that, the question being asked is not this one.
- **When the pieces may be reordered or may overlap.** Then it is not a partition and the cursor
  state does not capture the problem — you are in subset/permutation territory, and the state
  needs a visited mask.

## Related pattern

**Subsets** (problem 30) and **Permutations** (problem 49) are the same append / recurse / pop
skeleton with different choice sets, and **Letter Combinations of a Phone Number** (problem 22) is
the same skeleton with a fixed depth. Worth writing all four once so the shape is automatic. The
DP half is shared with **Longest Palindromic Substring** (problem 28), which needs the same
"is `s[i..j]` a palindrome" information and typically gets it by expanding around each of the
`2n-1` centres — an equally good Θ(n²) way to fill this table, and the one to use if you cannot
remember the recurrence's direction. The closest cousin is **Word Break II**, which is literally
this problem with "is a palindrome" replaced by "is in the dictionary" — and there the search
*does* dead-end, which is exactly why it needs memoisation and this one does not.

---

# 20. Interview Follow-Ups

**"Just count the partitions — don't list them."**
Now it is polynomial. Let `ways[i]` be the number of palindromic partitions of `s[i:]`, with
`ways[n] = 1`. Then `ways[i] = Σ ways[j+1]` over all `j >= i` with `s[i..j]` palindromic. Fill `i`
downwards; the answer is `ways[0]`. **O(n²)** time and O(n) space on top of the table, so `n` in
the thousands is fine. The counts can be astronomically large, but Python's arbitrary-precision
integers handle that for free — worth saying, because in C++ you would need modular arithmetic or
big integers.

**"Find the minimum number of cuts."**
*Palindrome Partitioning II*: `cuts[i] = 0` if `s[i..n-1]` is a palindrome, else
`1 + min(cuts[j+1])` over palindromic `s[i..j]`. O(n²) time, O(n) space plus the table. The same
palindrome table serves all three variants — build it once, reuse it — which is a nice thing to
point out.

**"Return the partitions lazily instead of building the whole list."**
Turn `backtrack` into a generator: `yield list(current)` at the base case and
`yield from backtrack(end + 1)` in the loop. Auxiliary memory drops from Θ(n · P) to Θ(n² + n),
and a caller who only wants the first few partitions pays only for those. This is the right answer
whenever the output might be huge and the consumer is streaming.

**"Cut the memory of the output."**
Return `(start, end)` index pairs instead of substrings. Same number of partitions, but each piece
becomes two small integers rather than a fresh string object — a large constant-factor win at
`n = 16` and a much bigger one at scale. The caller can slice on demand.

**"Can you build the palindrome table faster than Θ(n²)?"**
For the *table* itself, no — it has `n²` entries. But you do not need a table to answer the
queries: **Manacher's algorithm** computes the palindromic radius at every centre in Θ(n) time and
Θ(n) space, and `s[i..j]` is a palindrome exactly when the radius at centre `(i+j)/2` reaches out
to `i` and `j`. That gives O(1) queries after Θ(n) preprocessing, reducing the space term from
Θ(n²) to Θ(n). Irrelevant at `n = 16`; the right answer for the counting variant at `n = 10^5`.

**"What if the recursion depth were a problem?"**
It is not here — depth is at most `n = 16` — but the iterative form keeps an explicit stack of
`(start, next_end_to_try)` frames and pushes/pops `current` alongside it. Worth being able to
describe if the interviewer pushes on very large `n`, though at very large `n` the output size
would be the binding constraint long before the stack.

**"What if pieces had to have length at least 2?"**
Then the "single character is always valid" guarantee disappears — and with it the no-dead-ends
property. The search could now reach a state with no legal move, so it would waste work on
branches that produce nothing, and memoising "does a valid partition of `s[i:]` exist?" would
become worthwhile. A good question to be asked, because it isolates exactly which property was
carrying the argument.

---

# 21. Alternative Optimal Approach

**Memoised recursion over suffixes: cache all partitions of `s[i:]`.**

Instead of a single mutable accumulator, have `partitions_from(i)` *return* the complete set of
partitions of `s[i:]`, and cache it. Then `partitions_from(i)` is computed once per `i` rather
than once per way of covering the prefix before it.

```python
from functools import lru_cache
from typing import List, Tuple


class Solution:
    def partition(self, s: str) -> List[List[str]]:
        n = len(s)

        @lru_cache(maxsize=None)
        def is_pal(i: int, j: int) -> bool:
            while i < j:
                if s[i] != s[j]:
                    return False
                i += 1
                j -= 1
            return True

        @lru_cache(maxsize=None)
        def partitions_from(start: int) -> Tuple[Tuple[str, ...], ...]:
            if start == n:
                return ((),)

            out = []
            for end in range(start, n):
                if is_pal(start, end):
                    head = s[start:end + 1]
                    for tail in partitions_from(end + 1):
                        out.append((head,) + tail)
            return tuple(out)

        return [list(pieces) for pieces in partitions_from(0)]
```

Tuples rather than lists are used because `lru_cache` values must not be mutated by the caller —
returning shared lists would let one caller's edit corrupt another's cached result. That is the
same aliasing hazard as the snapshot in the main solution, wearing a different hat.

- Time: **O(n · 2^n)** worst case — no better. Each cached result is built by prefixing a head
  onto every partition of a suffix, and each such prefix operation copies a tuple of length up to
  `n`. Summed over the ~`2^n` tuples produced, that is the same Θ(n · 2^n).
- Space: **worse — Θ(n · 2^n) auxiliary**, because every `partitions_from(i)` result stays in the
  cache simultaneously, whereas the backtracking version holds only the current path plus the
  output.

**So memoisation does not help here, and knowing why is the point.** The usual reason caching
wins is that a subproblem's *answer* is small and reusable — one number, one boolean. Here the
answer is a list whose size is the thing we are trying to bound, and you cannot share a list
between two different prefixes without copying it, because each copy must be prefixed with a
different head. The sharing is destroyed at the moment of use. This is the standard trap of
"enumerate all solutions" problems: memoisation helps the *decision* and *counting* versions
enormously and the *enumeration* version not at all.

It is still worth knowing, for two reasons. It expresses the recurrence explicitly, which makes
the counting and minimum-cuts follow-ups a one-line edit (`return sum(...)` /
`return 1 + min(...)`, both genuinely O(n²) once the list is gone). And the `lru_cache`-based
`is_pal` is a legitimate, faster-to-write replacement for the explicit table in the main solution,
computing only the entries actually queried instead of all `n²`.

**Which to present:** the backtracking version. It is smaller, uses Θ(n²) auxiliary space instead
of Θ(n · 2^n), and its cost is transparently tied to the output. Bring this one up as the answer
to "would memoisation help?" — and answer honestly that it would not.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Backtracking over cut positions + an O(n²) palindrome DP table for O(1) checks
**Brute Force:** Enumerate all `2^(n-1)` subsets of gap positions, build the pieces, keep the ones
where every piece is a palindrome
**Brute Time:** Θ(n · 2^n) — and it is that cost on *every* input, even one with a single answer
**Bottleneck:** Only `n(n+1)/2` distinct substrings, re-tested exponentially often; and a doomed
prefix like `"ab"` is rediscovered once per completion (`2^(n-3)` times) because generate-then-filter
never holds a partial answer it could abandon
**Key Insight:** Build the partition left to right so a bad piece is rejected once; and note that a
single character is always a palindrome, so **no branch ever dead-ends** — every node leads to real
output, which is what makes the cost proportional to the answer size
**Optimal Algorithm:** Fill `is_pal[i][j] = s[i]==s[j] and (j-i<2 or is_pal[i+1][j-1])` with `i`
**descending**; then DFS on `start`, trying every `end >= start` with `is_pal[start][end]`, pushing
`s[start:end+1]`, recursing on `end+1`, popping; record `current[:]` when `start == n`
**Optimal Time:** O(n² + n·N) where `N` = recursion nodes ≤ (n+1)·P; worst case Θ(n · 2^n) on
`"a"*n`, matching the output size
**Optimal Space:** Θ(n²) for the table + O(n) recursion depth; the returned list is Θ(n · P), up to
524 288 characters at n = 16
**Invariant:** At `backtrack(start)`, `current` is a list of palindromes concatenating to exactly
`s[0..start-1]`; `append`/recurse/`pop` restores it on every path
**Main Edge Case:** `"abba"` — `j - i < 2` (not `< 1`) and `i` descending, or every length-≥3
palindrome silently disappears
**Main Coding Trap:** `results.append(current[:])`, never `current` — aliasing gives the right
*number* of answers, all of them empty

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.py` files, no
notebooks. Searching by title, by the LeetCode slug (`palindrome-partitioning`), by the normalised
filename (`097_palindrome_partitioning`) and by the method name `partition` found nothing to
compare against.

If an implementation appears here later, five checks separate a correct solution from a
plausible-looking one: (a) does the base case append `current[:]` or `current` — run `"aaa"` and
confirm you get four *non-empty* lists, not four empty ones; (b) is the palindrome table filled
with `i` descending, and is the base case `j - i < 2` — `"abba"` must yield three partitions,
including `["a","bb","a"]` and `["abba"]`; (c) are the piece slice and the recursive call both
inclusive-adjusted (`s[start:end+1]`, `backtrack(end+1)`), which a reassembly check
(`"".join(pieces) == s`) will confirm for every returned partition; (d) does the loop bound let
`end` reach `n-1`, so `"aba"` produces `["aba"]`; and (e) does the recursion actually consult the
table rather than re-scanning each candidate substring, since an O(n) check per node quietly
undoes the precomputation. Running it against a `2^(n-1)`-mask brute force on a few hundred random
strings of length ≤ 10 over the alphabet `{a, b}`, comparing the two outputs as order-insensitive
multisets, exercises all five within seconds.
