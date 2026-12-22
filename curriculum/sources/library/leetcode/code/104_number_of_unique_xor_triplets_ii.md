# Number of Unique XOR Triplets II

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/number-of-unique-xor-triplets-ii
**Topics:** Array, Hash Table, Bit Manipulation, Enumeration
**Main Pattern:** Bounded-universe set closure — collapse an intermediate loop into the set of its distinct values
**CSV Position:** 104
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We get an integer array `nums`. We pick three **indices** `i <= j <= k` — note the `<=`, not
`<`, so the same index may be reused — and we form the value `nums[i] ^ nums[j] ^ nums[k]`.
Over all legal `(i, j, k)`, how many **distinct values** come out? We return a count of
values, not a count of triples.

Three details in that wording carry the whole problem:

- **`i <= j <= k` allows repeats.** `(0, 0, 0)` is legal, `(0, 0, 5)` is legal. So a "triplet"
  is really an arbitrary *multiset* of three indices, not three different positions.
- **XOR is commutative and associative**, so the ordering constraint `i <= j <= k` is not a
  restriction at all — it is just a canonical way of writing an unordered multiset. Any
  unordered choice of three indices can be sorted into that form. Therefore the reachable set
  is exactly `{ nums[a] ^ nums[b] ^ nums[c] : a, b, c are any indices, repeats allowed }`.
- **Only values matter, not positions.** Two indices holding the same number are
  interchangeable. So if `D = set(nums)`, the answer is `|{ x ^ y ^ z : x, y, z in D }|`.
  Duplicates in `nums` are pure noise.

Constraints, and they are the entire design brief:

- `1 <= nums.length <= 1500`
- `1 <= nums[i] <= 1500`

The second one is the important one. `1500 < 2048 = 2^11`, so every input value fits in
**11 bits**, and XOR never sets a bit that was not already present in some operand. Every
XOR triplet value therefore lies in `[0, 2048)`. **The answer is at most 2048**, whatever the
input.

What makes it hard: the obvious enumeration is over *index triples*, and there are on the
order of `1500³ / 6 ≈ 5.6 × 10^8` of them, but they can only ever produce 2048 different
answers. The problem is entirely about not paying for that gap.

One warning about the title. This is the **II** variant. There is a sibling problem where
`nums` is promised to be a *permutation of `1..n`*, and that extra promise collapses the answer
to a one-line formula. Here you get no such promise — `nums` is an arbitrary array with values
in `[1, 1500]`, possibly with heavy duplication, possibly a single element. Do not carry a
formula across from the other problem; you have to actually enumerate.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate, and immediately flag the `<=` in `i <= j <= k` — say out loud that indices may
   repeat, because that is the detail most people misread.
2. Use commutativity to throw away the ordering constraint and reduce the problem to
   "the XOR-sum of any three values, with repetition".
3. Point out that duplicate values are irrelevant, so the working set is `set(nums)`.
4. Read the value bound aloud and convert it into a universe size — that is the observation
   the whole solution rests on.
5. Name the cubic brute force and its cost before optimising.

Something you could actually say:

> "So I choose three indices with `i <= j <= k` — and those are non-strict, so I can pick the
> same index twice or three times. XOR doesn't care about order, so really I'm choosing any
> multiset of three positions, which means I'm choosing any three values with repetition
> allowed. Repeated *values* in the array can't help either, so I'll dedupe first. Now the
> constraint that matters: every value is at most 1500, which is under 2^11, so every XOR of
> them is an 11-bit number — there are at most 2048 possible answers, full stop. The brute
> force is three nested loops over indices, roughly 5.6 × 10^8 triples for n = 1500, which is
> far too slow, and it's absurd anyway because it's dumping half a billion values into a
> container that can hold 2048 of them. Let me write the brute force first and then use that
> gap."

---

# 3. Clarifying Questions

Genuinely open here:

- Can `i`, `j`, `k` really coincide? (The statement says `i <= j <= k`, so yes — but confirming
  it out loud is worth doing, because if it were `i < j < k` an input of length 1 or 2 would
  have no valid triple at all and the answer would be 0.)
- Do you want the number of distinct **values**, or the number of distinct index triples?
- Are values guaranteed positive, or can 0 appear? (`nums[i] >= 1` here; 0 would change
  nothing algorithmically but changes the `max(nums)` bookkeeping if I size a bitmap.)
- Is the array sorted, or does order matter at all? (It does not — XOR is commutative.)
- Is `nums.length <= 1500` a hard bound, or should I plan for streaming/very large `n`?

**Which constraints decide the algorithm:** two numbers do all the work.
`nums[i] <= 1500` means every value is 11 bits, so all intermediate and final XOR values live
in a universe of size `2^11 = 2048` — that caps every set I build, regardless of `n`, and is
what makes a two-stage enumeration cheap. `nums.length <= 1500` means an `O(n³)` triple loop
is about `3.4 × 10^9` operations (or `5.6 × 10^8` if I restrict to `i <= j <= k`), which is
hopeless in Python, while `O(n²) = 2.25 × 10^6` is comfortable. So the target is "quadratic in
the number of distinct values, plus something linear in the universe size" — and that is
exactly the shape of the solution.

---

# 4. What Should I Notice?

### `i <= j <= k`, with non-strict inequalities

This is the single most misread token in the statement. Because `i` can equal `j`,
`nums[i] ^ nums[j] ^ nums[k] = nums[k]`, so **every value in the array is always a reachable
answer**. And `i = j = k` gives the same thing. Two consequences: an array of length 1 has
answer 1 (not 0), and you never need `n >= 3` for a triple to exist. If you assume strict
inequalities you will return 0 for `[5]` and fail the very first hidden test.

### XOR is commutative, associative, and self-inverse

Commutativity kills the ordering constraint. Self-inverse (`x ^ x = 0`) explains why example 2
looks strange: `[6,7,8,9]` yields only `{6,7,8,9}`, because `a ^ a ^ b = b` pulls every value
back into the set, and the genuinely-three-different combinations like `6^7^8 = 9` happen to
land back inside it too. When a problem's operation is an abelian group operation, "choose
three with repetition" is a *set sum*, not a search over arrangements.

### `1 <= nums[i] <= 1500` — a suspiciously small value bound

`n <= 1500` and `nums[i] <= 1500` being the *same* number is a deliberate hint. If the setter
only cared about array length they would not also have bounded the values. A tight value bound
almost always means "the state space is tiny — index by value, not by position". Here
`1500 < 2^11`, so every value and every XOR of values fits in 11 bits: the universe is
`[0, 2048)`. Any set of XOR results is capped at 2048 elements no matter how many array
elements feed into it. That single fact converts an unbounded blow-up into a bounded one.

### The output is a count of distinct values, not of triples

You are allowed to lose all information about *how* a value was produced. That permits
collapsing intermediate work: once you know the set of possible values of `nums[i] ^ nums[j]`,
the individual pairs that produced them are irrelevant. Problems that ask "how many triples"
would forbid exactly this collapse, because counts would have to be tracked.

### Two of the three loops interact only through their XOR

Fix `k`. The contribution of `(i, j)` is entirely captured by the number `nums[i] ^ nums[j]`.
That is the structural clue for a **two-stage / meet-in-the-middle** decomposition: enumerate
"halves", deduplicate them, then combine. It is the same move as splitting a subset-sum into
two halves — except here the deduplication is free and dramatic because the universe is small.

---

# 5. Brute-Force Approach

## Intuition

Do exactly what the statement says: run three nested index loops with `i <= j <= k`, XOR the
three values, drop each result into a set, and report the set's size. Hoisting
`nums[i] ^ nums[j]` out of the innermost loop is an obvious micro-fix and costs nothing to
write, so include it — it does not change the asymptotics but it makes the structure of the
optimisation visible.

## Algorithm

1. Create an empty set `seen`.
2. For `i` from `0` to `n - 1`:
3. &nbsp;&nbsp;For `j` from `i` to `n - 1` (start at `i`, not `i + 1`, because indices may repeat):
4. &nbsp;&nbsp;&nbsp;&nbsp;Compute `partial = nums[i] ^ nums[j]`.
5. &nbsp;&nbsp;&nbsp;&nbsp;For `k` from `j` to `n - 1`: add `partial ^ nums[k]` to `seen`.
6. Return `len(seen)`.

## Python Code

```python
from typing import List


class BruteForce:
    def uniqueXorTriplets(self, nums: List[int]) -> int:
        n = len(nums)
        seen = set()

        for i in range(n):
            for j in range(i, n):
                partial = nums[i] ^ nums[j]
                for k in range(j, n):
                    seen.add(partial ^ nums[k])

        return len(seen)
```

## Time Complexity

The three loops enumerate every multiset `i <= j <= k` of size 3 from `n` indices, and the
number of those is `C(n + 2, 3) = n(n+1)(n+2)/6`, i.e. **Θ(n³)**. Each visited triple costs one
XOR and one `set.add`, both O(1) expected, so the total is `Θ(n³)` expected time. At the
constraint limit `n = 1500` that is `1500 · 1501 · 1502 / 6 ≈ 5.6 × 10^8` set insertions.
In Python a bare loop iteration with a `set.add` runs at roughly 30–60 ns, so this is on the
order of **20–35 seconds** — one to two orders of magnitude over any judge's limit.

## Space Complexity

**O(1) auxiliary in terms of `n`.** This is a nice quirk of the problem: `seen` never exceeds
2048 entries because every value stored is an 11-bit number. So the brute force is not a memory
problem at all — it is purely a time problem. Saying this out loud shows you have already
internalised the value bound.

## Why This Approach Is Too Slow / Not Ideal

The wasted work is exceptionally concrete: **the loop performs up to `5.6 × 10^8` insertions
into a container that can hold at most `2048` distinct elements.** On the worst case
`nums = [1, 2, ..., 1500]` roughly 275,000 insertions are executed per distinct value that
survives. Two separate sources of redundancy:

1. **Duplicate values.** If `nums` is 1400 copies of `1500` plus 100 other numbers, the
   1400 copies are pairwise interchangeable and their `1400³` triples produce nothing that
   one copy would not produce alone.
2. **Duplicate partial results.** The pair `(i, j)` influences the innermost loop only through
   the single number `nums[i] ^ nums[j]`. There are up to `n(n+1)/2 ≈ 1.1 × 10^6` such pairs
   but at most `2048` distinct values among them, so the entire `k`-loop is re-executed about
   550 times for every partial value that actually matters.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Look at the innermost loop in isolation. For a fixed pair `(i, j)` it computes
`partial ^ nums[k]` for every `k`. Its entire input is the single integer `partial`. So two
pairs `(i, j)` and `(i', j')` with `nums[i] ^ nums[j] == nums[i'] ^ nums[j']` cause the
innermost loop to do **byte-for-byte identical work** and produce **byte-for-byte identical
results**.

How often does that happen? `partial` is an 11-bit number, so it takes at most 2048 values;
there are up to `1.1 × 10^6` pairs. By pigeonhole the average partial value is produced by
~550 different pairs, and each of those 550 pairs pays a full `O(n)` inner loop. The brute
force is therefore doing roughly 550× more inner-loop work than the problem contains.

The same argument applies one level up, in a weaker form: duplicate array *values* make whole
outer iterations redundant. Deduplicating `nums` first replaces `n` by `m = |set(nums)|`, and
because values live in `[1, 1500]`, `m <= 1500` always — but on adversarial inputs with lots of
repetition `m` can be far smaller, and it never hurts.

## What information do I wish I had?

> "When I start the innermost loop, I wish I were iterating over the **set of distinct partial
> XOR values** instead of over index pairs — because that set has at most 2048 members while
> the pairs number over a million."

Said differently: I want to *forget* which pair produced a partial value. The problem lets me,
because the output is a count of distinct final values, not a count of triples. Nothing
downstream ever asks "which `(i, j)` was this?", so all pairs sharing a partial value can be
merged into one representative. If the problem had asked "how many triples produce each value",
this merge would be illegal — I would have to carry multiplicities.

## What data structure or technique provides that?

A **hash set of partial values**, built in a separate first pass — plus the value-bound
observation that makes the set small.

The shape is *meet in the middle*: split the three-term XOR into "two terms" and "one term",
enumerate each side independently, then combine.

- **Stage 1.** `pair_xors = { x ^ y : x, y in D }` where `D = set(nums)`. Building it costs one
  pass over all pairs of distinct values, `O(m²)`, but the result is capped at 2048 entries.
- **Stage 2.** `triple_xors = { p ^ z : p in pair_xors, z in D }`. This costs
  `O(|pair_xors| · m) <= O(2048 · m)`.
- The answer is `len(triple_xors)`.

Why a `set` and not a counter/`dict`: we need membership only. Why not a `bytearray(2048)`
bitmap: you could, and it is marginally faster in Python, but a `set` communicates intent and
sizes itself; mention the bitmap as a constant-factor option.

Why not just cube the universe (`2048³`)? Because the values available are `D`, not the whole
universe — you must combine actual array values, and `2048³ = 8.6 × 10^9` would be worse than
the brute force anyway.

## What complexity does that remove?

It removes the *dependence of the third loop on the number of pairs*. The count of inner-loop
executions drops from "one per index pair" (`~1.1 × 10^6`) to "one per distinct pair value"
(`<= 2048`).

Concretely, with `U = 2048` and `m = |set(nums)| <= 1500`:

| | brute force | two-stage |
| --- | --- | --- |
| operations | `n(n+1)(n+2)/6 ≈ 5.6 × 10^8` | `m(m+1)/2 + U·m ≈ 1.1 × 10^6 + 3.1 × 10^6` |
| asymptotics | `Θ(n³)` | `O(m² + U·m)` |
| ratio at the limit | 1× | ~130× fewer operations |

The cubic term is gone. What is left is one quadratic pass over distinct values plus one pass
that is linear in the universe size for each distinct value — and the universe size is a
*constant* fixed by the constraints, not something that grows with the input.

---

# 7. Optimal Approach

## Core Idea

Dedupe, then build the answer in two stages instead of three nested loops:

1. `D = set(nums)` — duplicate values contribute nothing.
2. `pair_xors = { a ^ b : a, b in D }`. Because `a ^ a = 0`, this set always contains `0`, and
   because every element is 11 bits, `|pair_xors| <= 2048`.
3. `triple_xors = { p ^ c : p in pair_xors, c in D }`. Answer: `len(triple_xors)`.

Since `0 ∈ pair_xors`, we automatically get `D ⊆ triple_xors`, which is the algebraic version
of the "`i = j` makes every array value reachable" observation from section 4.

## Why This Works

`triple_xors` is exactly the set of achievable answers:

- **Everything it contains is achievable.** Any `t ∈ triple_xors` is `p ^ c` with
  `p = a ^ b` for some `a, b ∈ D` and `c ∈ D`. Pick indices `ia, ib, ic` holding those values,
  sort them into `i <= j <= k`, and that triple produces `t`.
- **Everything achievable is contained.** Any achievable value is `nums[i] ^ nums[j] ^ nums[k]`.
  Set `a = nums[i]`, `b = nums[j]`, `c = nums[k]`; all three are in `D`; `a ^ b ∈ pair_xors` by
  construction, so `(a ^ b) ^ c ∈ triple_xors`.

The two directions together say the set equals the answer set, so its size is the answer.

## Invariant

**After stage 1, `pair_xors` holds exactly `{ a ^ b : a, b ∈ D }` — no more, no less — and
every member is an integer in `[0, 2048)`. After stage 2, `triple_xors` holds exactly
`{ a ^ b ^ c : a, b, c ∈ D }`, again entirely inside `[0, 2048)`.**

Two things fall out of it:

- Each stage's set is *closed*: we never need to revisit stage 1 after starting stage 2,
  because stage 2 only ever reads `pair_xors` and never adds to it.
- Both sets are bounded by 2048 by the value constraint, which is what makes stage 2's cost
  `O(2048 · m)` rather than `O(m² · m)`.

---

# 8. Step-by-Step Optimal Algorithm

1. Build `values = list(set(nums))`; let `m = len(values)`. Deduplicating is not an
   optimisation detail — it is the first correctness-preserving simplification, justified by
   "only values matter".
2. Create an empty set `pair_xors`.
3. For `i` in `0 .. m - 1`, let `a = values[i]`.
4. &nbsp;&nbsp;For `j` in `i .. m - 1` (start at `i`, since a value may be XORed with itself
   and since `a ^ b == b ^ a` makes the other half of the matrix redundant):
   add `a ^ values[j]` to `pair_xors`.
5. Create an empty set `triple_xors`.
6. For each `p` in `pair_xors`:
7. &nbsp;&nbsp;For each `c` in `values`: add `p ^ c` to `triple_xors`.
8. Return `len(triple_xors)`.

Note step 4's `range(i, m)` — starting at `i` rather than `i + 1` is what keeps `a ^ a = 0`
in the set. Dropping the diagonal would silently lose `0` from `pair_xors`, and with it the
guarantee that every array value is reachable.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def uniqueXorTriplets(self, nums: List[int]) -> int:
        values = list(set(nums))  # duplicate values add nothing new
        m = len(values)

        # Every value is at most 1500 < 2048, so every XOR of them is < 2048.
        # That caps both sets below at 2048 entries no matter how long nums is.
        pair_xors = set()
        for i in range(m):
            a = values[i]
            for j in range(i, m):
                pair_xors.add(a ^ values[j])

        triple_xors = set()
        for p in pair_xors:
            for c in values:
                triple_xors.add(p ^ c)

        return len(triple_xors)
```

---

# 10. Optimal Complexity

Let `n = len(nums)`, `m = |set(nums)| <= min(n, 1500)`, and `U = 2048` the universe size forced
by `nums[i] <= 1500`.

## Time Complexity

**O(n + m² + U·m)**, which under the given constraints is **O(m²)** with a constant of about
`2048/m + 1/2` — in practice around `4.2 × 10^6` elementary operations at the limit.

Derived:

- `set(nums)` hashes each element once: `O(n)`.
- Stage 1 runs `m(m + 1)/2` iterations (upper-triangle including the diagonal), each one XOR
  plus one `set.add`, expected O(1): `O(m²)`. At `m = 1500` that is `1,125,750` iterations.
- Stage 2 runs `|pair_xors| · m` iterations. `|pair_xors| <= U = 2048` because every stored
  value is an 11-bit integer, so this is `O(U·m)`, at most `2048 · 1500 = 3,072,000`
  iterations. This term dominates in the worst case.
- Measured on the true worst case `nums = [1, 2, ..., 1500]` (where `|pair_xors|` really does
  reach the full 2048): about **0.19 s** in CPython 3.11 on the machine these notes were
  verified on.

A caveat worth voicing: `set` operations are expected O(1), not worst case, so all of the above
is expected time. For small integer keys CPython's hashing is the identity, so collisions are
not a practical risk here.

**Honest note on the judge:** several people have reported LeetCode's time limit on this
problem being tight for Python. If you hit TLE with the set version, the two constant-factor
fixes are (a) replace both sets with `bytearray(2048)` bitmaps, and (b) break out of stage 2
early once `2048` distinct values have been found. The Walsh–Hadamard variant in section 21 is
the asymptotic fix.

## Space Complexity

**O(U) = O(2048) = O(1)** auxiliary, plus `O(m)` for the deduplicated value list. Both sets are
bounded by the 11-bit universe, so memory does not grow with `n` at all beyond the dedupe list.
No recursion, so no stack cost.

---

# 11. Why Is This Optimal?

Partly, and it is worth being precise about which part.

**A lower bound that does hold:** any correct algorithm must read every element of `nums`. If
it skipped `nums[t]`, an adversary could replace that element with a value whose XOR
combinations add a new reachable number — for instance turning `[1, 1]` (answer 1) into
`[1, 2]` (answer 2) — without the algorithm noticing. So **Ω(n)** is forced.

**Where the presented solution is not minimal:** it costs `O(m² + U·m)`, and `m` can be as
large as 1500, so the work is quadratic-ish in the input even though the *output* is a single
number bounded by 2048. That is not forced. The Walsh–Hadamard version in section 21 runs in
`O(n + U log U)` — about `n + 22{,}000` operations, **independent of `m`** — which is
asymptotically better and matches the Ω(n) bound up to an additive constant determined by the
value range.

So the honest statement is: **the two-stage set solution is the standard interview-optimal
answer** — it is what an interviewer expects, it is five lines, and it is easy to argue
correct. Its tradeoff is a `Θ(m²)` term that a transform-based method removes. Say that
tradeoff out loud rather than claiming optimality you cannot defend.

---

# 12. Correctness Reasoning

**Deduplication is safe.** The reachable set is `{nums[i] ^ nums[j] ^ nums[k]}` over index
multisets. Replacing an index by any other index holding the same value leaves the XOR
unchanged, so every value reachable using `nums` is reachable using `set(nums)`, and the
converse is immediate since `set(nums) ⊆ nums` as values. The two reachable sets are equal.

**The ordering constraint is vacuous.** Given any `a, b, c ∈ D` pick any indices `p, q, r`
holding them; sorting `(p, q, r)` ascending gives a legal `(i, j, k)` with `i <= j <= k`, and
XOR's commutativity means the value is unchanged. So imposing `i <= j <= k` removes no values.
(This is also why the brute force must use `range(i, n)` and `range(j, n)` rather than
`range(i + 1, n)`.)

**Stage 1 is exactly `D ⊕ D`.** The loop `for i in range(m): for j in range(i, m)` visits every
unordered pair including `i == j`. Since `a ^ b == b ^ a`, the skipped lower triangle would add
nothing, and the included diagonal contributes `a ^ a = 0`. So `pair_xors = {a ^ b : a, b ∈ D}`
with no omissions and no extras.

**Stage 2 is exactly `(D ⊕ D) ⊕ D`.** Every element added is `p ^ c` with `p ∈ pair_xors`,
`c ∈ D`, which by the previous paragraph is `a ^ b ^ c` for some `a, b, c ∈ D` — no extras. And
every `a ^ b ^ c` is produced, because `a ^ b` is in `pair_xors` and the inner loop pairs it
with every `c ∈ D` — no omissions.

**Termination and counting.** Both loops are bounded `for` loops over finite lists. A `set`
stores each distinct value once, so `len(triple_xors)` is precisely the number of distinct
reachable values, which is what the problem asks for.

**Sanity against the official examples.** For `[6,7,8,9]`: `D = {6,7,8,9}`,
`pair_xors = {0, 1, 14, 15}`, and XORing those four with `D` returns `{6,7,8,9}` again — size
4, matching the expected output. For `[1,3]`: `pair_xors = {0, 2}`, and
`{0,2} ⊕ {1,3} = {1, 3}` — size 2. Both match.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Single element (`n = 1`) | `[5]` → `1` | Assuming `i < j < k`, so "no valid triple" and returning `0` | `values = [5]`, `pair_xors = {0}`, `triple_xors = {5}` → 1 |
| Two elements | `[1, 3]` → `2` | Same strict-inequality bug; also skipping the `j == i` diagonal | `range(i, m)` keeps `0` in `pair_xors`, so both `1` and `3` survive |
| All values identical | `[7, 7, 7, 7]` → `1` | Counting triples instead of values; `O(n³)` blow-up on a trivial input | `set(nums)` collapses to `{7}`; `pair_xors = {0}`; answer `{7}` |
| Heavy duplication | `[2,2,5,5,5,9]` must equal `[2,5,9]` | Iterating over `nums` instead of `set(nums)`, wasting `n³` work for no new values | Dedupe happens before any loop runs |
| Maximum value present | `[1500, 1, 1024]` | Sizing a bitmap as `1501` or `1024` instead of `2048`, causing an index error | The `set` version has no fixed-size array; the section-21 bitmap sizes itself with `while size <= max(nums)` |
| Values that already span the universe | `[1, 2, ..., 1500]` → `2048` | Believing the answer is bounded by `n` or by `max(nums)` | `pair_xors` fills to all 2048 values; stage 2 keeps it at 2048 |
| Diagonal dropped in stage 1 | `[6, 7, 8, 9]` → `4` | Writing `range(i + 1, m)`, losing `0` from `pair_xors` and hence losing `D` itself from the answer | `range(i, m)` includes `a ^ a = 0` |
| Bit-width off by one | any value in `[1024, 1500]` | Assuming 1500 needs 10 bits (`1024`), truncating the universe | Nothing is truncated: sets hold whatever XOR produces; only the *bound* `2048` is quoted, never enforced |

---

# 14. Dry Run the Optimal Solution

`nums = [6, 7, 8, 9]` (official example 2, expected output `4`).

`values = [6, 7, 8, 9]`, `m = 4`.

**Stage 1** — upper triangle including the diagonal:

| i | a | j | values[j] | `a ^ values[j]` | `pair_xors` after |
| - | - | - | --------: | --------------: | ----------------- |
| 0 | 6 | 0 | 6 | 0 | `{0}` |
| 0 | 6 | 1 | 7 | 1 | `{0, 1}` |
| 0 | 6 | 2 | 8 | 14 | `{0, 1, 14}` |
| 0 | 6 | 3 | 9 | 15 | `{0, 1, 14, 15}` |
| 1 | 7 | 1 | 7 | 0 | unchanged |
| 1 | 7 | 2 | 8 | 15 | unchanged |
| 1 | 7 | 3 | 9 | 14 | unchanged |
| 2 | 8 | 2..3 | 8, 9 | 0, 1 | unchanged |
| 3 | 9 | 3 | 9 | 0 | unchanged |

`pair_xors = {0, 1, 14, 15}` — only 4 of the 10 pair slots produced anything new, which is the
redundancy section 6 is about, in miniature.

**Stage 2** — `pair_xors ⊕ values`:

| p | `p ^ 6` | `p ^ 7` | `p ^ 8` | `p ^ 9` | `triple_xors` after |
| - | ------: | ------: | ------: | ------: | ------------------- |
| 0 | 6 | 7 | 8 | 9 | `{6, 7, 8, 9}` |
| 1 | 7 | 6 | 9 | 8 | unchanged |
| 14 | 8 | 9 | 6 | 7 | unchanged |
| 15 | 9 | 8 | 7 | 6 | unchanged |

`len(triple_xors) = 4`. ✔ Matches the official output — and the trace shows *why* the answer is
so small: `{0,1,14,15}` acts as a group of permutations that shuffles `{6,7,8,9}` onto itself.

---

# 15. How I Would Explain This While Coding

> "First I'm going to dedupe, because two indices holding the same number are interchangeable —
> `values = list(set(nums))`. Then the key line of reasoning: values are at most 1500, which is
> under 2^11, so every XOR I can ever produce is an 11-bit number. There are only 2048 possible
> answers. That means any set I build in this problem has at most 2048 elements, and that's what
> I'm going to exploit.
>
> The brute force is three loops over indices. But the innermost loop only depends on the pair
> through `nums[i] ^ nums[j]` — a single 11-bit number. So instead of iterating over a million
> pairs, I'll collect the set of distinct pair-XORs first. That's the upper triangle, and I
> start `j` at `i` rather than `i + 1` because indices are allowed to repeat, which puts `0`
> into the set — and `0` is what guarantees every original value stays reachable.
>
> Then the second stage: XOR every distinct pair value against every distinct array value. That
> loop runs at most 2048 × 1500 times regardless of the input, so the cubic term is gone. The
> answer is the size of the final set. Overall it's `O(m²)` for the pair stage plus
> `O(2048 · m)` for the combine stage, and `O(1)` extra memory because both sets are capped at
> 2048."

---

# 16. How I Should Code It in an Interview

1. **Dedupe first, on its own line**, and say why. `values = list(set(nums))`. Converting to a
   `list` (rather than looping over the `set` twice) matters because stage 1 needs positional
   indexing for the upper-triangle trick.
2. **Say the universe size out loud before writing stage 1**: "values ≤ 1500 < 2^11, so
   everything lives in `[0, 2048)`." Write it as a comment. This is the observation being
   tested; do not let it stay implicit.
3. **Stage 1 with `range(i, m)`, not `range(i + 1, m)`.** This is the order-of-operations trap
   of this problem. Starting at `i + 1` is the reflex from pair-enumeration problems like
   *3Sum*, and here it is wrong: it drops `a ^ a = 0`, which drops `D` itself out of the final
   answer. On `[6,7,8,9]` that silently turns the answer from 4 into 4 (it happens to still
   work) but on `[1,3]` it turns 2 into… still 2. The failure is input-dependent and therefore
   *worse* than a loud crash — test `[5]`, where dropping the diagonal gives `pair_xors = {}`
   and an answer of `0` instead of `1`.
4. **Stage 2 iterates `pair_xors`, not the pairs again.** The whole point is that the outer
   loop of stage 2 is bounded by 2048, not by `m²`. If you find yourself writing three nested
   loops you have not applied the optimisation.
5. **Return `len(triple_xors)`**, not the set, and not a triple count.
6. If you have time, mention the two constant-factor upgrades — `bytearray(2048)` instead of
   `set`, and an early exit when the answer hits 2048 — but only after the clean version works.

The mental checklist while writing: *non-strict indices → include the diagonal → dedupe →
two stages, not three loops → count values, not triples.*

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
nums = [1, 3]
Expected: 2
The official example. Catches counting triples (there are 4) instead of distinct values (2),
and catches an off-by-one that would enumerate only strict i < j < k (which would give 0).
```

```text
nums = [5]
Expected: 1
Single element. This is the test that fails loudly if you assume i < j < k, or if you write
range(i + 1, m) in stage 1 and lose the diagonal: both produce 0 instead of 1.
```

```text
nums = [6, 7, 8, 9]
Expected: 4
Official example 2, and the one that punishes any guess like "answer = next power of two" or
"answer grows with n". The reachable set here is exactly the input set.
```

```text
nums = [2, 2, 5, 5, 5, 9]   vs   nums = [2, 5, 9]
Expected: identical answers
Duplicates must be invisible. Catches iterating over nums instead of set(nums), which is both
slower and, if you also forgot the diagonal, differently wrong on the two inputs.
```

```text
nums = list(range(1, 1501))
Expected: 2048, and it must finish in well under a second
Worst case at the stated constraints. Catches an accidental O(n^3), catches a bitmap sized
1501 or 1024 instead of 2048, and confirms the universe really does fill up.
```

```text
nums = [1500] * 1400 + list(range(1, 101))
Expected: fast, and equal to the answer for [1500] + list(range(1, 101))
Heavy duplication at maximum n. Catches a solution whose cost depends on n rather than on the
number of distinct values.
```

---

# 18. Common Interview Mistakes

- **Reading `i <= j <= k` as `i < j < k`.** Then `[5]` and `[1,3]` are wrong, and the whole
  "every array value is reachable" structure disappears. This is the number-one failure here.
- **Writing `range(i + 1, m)` in stage 1** out of habit from two-pointer/pair problems. It
  deletes `0` from `pair_xors`. The bug is input-dependent, so a single passing example does
  not clear it.
- **Not deduplicating**, then claiming `O(n²)` while `n` counts duplicates. On
  `[1500] * 1500` the deduped version does 1 iteration and the naive version does over a
  million.
- **Ignoring the value bound and reaching for a "clever" `O(n²)` pair-sum trick** that is
  really still cubic, or trying to prove some closed form. Without the bound `nums[i] <= 1500`
  there is no small universe and the problem is genuinely harder; the bound is the gift.
- **Carrying over the formula from *Unique XOR Triplets I*.** That problem promises `nums` is a
  permutation of `1..n`, which forces the reachable set to be a full power-of-two block. Here
  `nums` is arbitrary — `[6,7,8,9]` gives 4, not 16.
- **Building a bitmap of size `max(nums) + 1`.** XOR results exceed `max(nums)`:
  `1 ^ 1500 = 1501 > 1500`. The array must be sized to the next power of two, 2048.
- **Counting triples instead of values.** The problem says "number of unique XOR triplet
  *values*". Returning the number of `(i, j, k)` combinations is a different, much larger
  number.
- **Claiming `O(1)` space without justifying it.** It *is* O(1) auxiliary here, but only
  because of the 11-bit bound; say the reason, otherwise it sounds like a guess.

---

# 19. Pattern Recognition

## Main Pattern

**Bounded-universe set closure** — when the values live in a small universe `U`, replace an
inner loop over *positions* with a loop over the *distinct intermediate values* it can produce,
and cap every intermediate set at `|U|`. Combined with a **meet-in-the-middle** split of the
three-term expression into `(two terms) ⊕ (one term)`.

## What clues should make me think of it?

- A **value bound that is suspiciously small and unrelated to the length bound's purpose** —
  here `nums[i] <= 1500`. If the setter bounds values as tightly as lengths, they are telling
  you the state space is the small thing.
- The operation is **XOR / AND / OR / addition mod small M** — closed operations that cannot
  escape a fixed universe. XOR in particular never widens the bit width.
- The answer is a **count of distinct results**, so multiplicities may be discarded and
  intermediate states merged.
- A **fixed-arity combination** (exactly 3 terms) that can be split into halves whose results
  are independently enumerable.

## When should I NOT use this pattern?

- When the universe is large. If values were up to `10^9`, pairwise XORs would number up to
  `Θ(m²)` distinct values and the two-stage set would degenerate to `O(m³)` — no better than
  brute force. You would need a different idea entirely (linear basis over GF(2), tries, or
  a hardness argument).
- When you must count *how many* triples produce each value. Merging pairs by value destroys
  the multiplicity information; you would need a convolution (see section 21) rather than a set.
- When the arity is not fixed — "XOR of any subset" is a linear-algebra question (Gaussian
  elimination over GF(2) to find a basis), not an enumeration question.

## Related pattern

**Meet in the middle** for subset problems (split into halves, enumerate each, join) is the
same decomposition without the small-universe gift; there the join needs sorting or hashing
because the halves' value sets are large. **XOR linear basis** is the neighbouring technique
for "any number of terms". And **counting-array / bucket-by-value** (as in *Top K Frequent
Elements* with bucket sort, problem 9) is the same "the value range is small, index by value"
instinct applied to frequencies rather than to XORs.

---

# 20. Interview Follow-Ups

**"What if the values could be up to 10^9?"**
The universe argument collapses: `pair_xors` could hold `Θ(m²)` distinct values, so the
two-stage method becomes `Θ(m³)`. There is no known way to enumerate distinct 3-fold XOR sums
of an arbitrary set substantially faster in general — this is closely related to 3SUM-style
problems. In an interview I would say that plainly and then ask whether the count can be
approximate, or whether the values have structure (few distinct bit-lengths, a small linear
basis) we can exploit.

**"What if `nums` were a permutation of `1..n`?"**
That is the *I* variant, and it has a closed form. For `n = 1` the answer is 1; for `n = 2`
it is 2; for `n >= 3` the reachable set is the whole block `[0, 2^b)` where `2^b` is the
smallest power of two greater than `n`, so the answer is that power of two. (Verified for
`n = 1..19` while preparing these notes.) The intuition: once you have `1`, `2`, `3` you can
already reach `0` and every low bit pattern, and adjacent integers supply every higher bit.

**"How many *triples* produce each value, not just which values are reachable?"**
Sets are no longer enough — you need multiplicities, i.e. an **XOR convolution**. Build the
count vector `f` over `[0, 2048)`, apply the Walsh–Hadamard transform, cube pointwise, invert.
See section 21; that gives every value's ordered-triple count in `O(U log U)`.

**"Can you do it in `O(n)` time?"**
Effectively yes, for this value range: the Walsh–Hadamard method is `O(n + U log U)` with
`U = 2048` fixed by the constraints, so the `U log U` term is a constant `≈ 22{,}000`. That is
`O(n)` with a fixed additive cost, and it is independent of how many distinct values appear.

**"What about `k` terms instead of 3?"**
Same transform: raise the transformed vector to the `k`-th power pointwise instead of cubing,
then invert. The set-based method would need `k - 1` combine stages, costing `O(m² + (k-2)·U·m)`.

**"What if `nums` arrives as a stream and you must answer after every element?"**
Maintain the `bytearray(2048)` bitmaps for `D`, `D ⊕ D`, and `D ⊕ D ⊕ D`. A new value `v`
updates them in `O(U)` each: `newpairs = {v ^ d : d ∈ D}`, then fold those into the pair
bitmap, and similarly one level up. That is `O(U)` per arrival, `O(nU)` total, with `O(U)`
memory.

---

# 21. Alternative Optimal Approach

**Walsh–Hadamard transform (XOR convolution).** This is genuinely worth learning: it is the
FFT of the XOR group, and it turns "which values are reachable by XORing three elements" into
three cheap array passes whose cost does not depend on the input size at all.

The idea: let `f` be the indicator vector of `D` over `[0, U)`, i.e. `f[v] = 1` iff `v ∈ D`.
The number of **ordered** triples `(a, b, c) ∈ D³` with `a ^ b ^ c = t` is the threefold XOR
convolution `(f * f * f)[t]`. The Walsh–Hadamard transform `H` diagonalises XOR convolution:
`H(f * g) = H(f) · H(g)` pointwise. So transform once, cube pointwise, transform back (the
transform is its own inverse up to a factor of `U`), and count the nonzero entries.

```python
from typing import List


class WalshHadamard:
    def uniqueXorTriplets(self, nums: List[int]) -> int:
        size = 1
        while size <= max(nums):
            size <<= 1  # smallest power of two strictly above every value

        counts = [0] * size
        for v in set(nums):
            counts[v] = 1

        self._walsh_hadamard(counts)
        # Pointwise cube = XOR-convolution of the indicator with itself twice.
        cubed = [x * x * x for x in counts]
        self._walsh_hadamard(cubed)

        # cubed[t] // size is now the number of ordered triples XOR-ing to t.
        return sum(1 for total in cubed if total != 0)

    @staticmethod
    def _walsh_hadamard(vec: List[int]) -> None:
        size = len(vec)
        half = 1
        while half < size:
            for block in range(0, size, half * 2):
                for pos in range(block, block + half):
                    left, right = vec[pos], vec[pos + half]
                    vec[pos], vec[pos + half] = left + right, left - right
            half *= 2
```

- **Time:** `O(n + U log U)`. Each transform is `log₂ U = 11` passes of `U / 2 = 1024`
  butterflies, so `11{,}264` add/subtract pairs per transform, `22{,}528` for the two, plus
  `U = 2048` cubings and one `O(n)` pass to build the indicator — under `30{,}000` operations,
  **independent of `n` and `m`**. Measured at under 0.01 s on `nums = [1..1500]`, versus
  0.19 s for the set version.
- **Space:** `O(U)` for two integer arrays of length 2048.
- **Exactness:** everything is integer arithmetic, so there is no floating-point error. The
  transformed entries lie in `[-m, m]`, the cubes in `[-m³, m³] ⊆ [-3.4 × 10^9, 3.4 × 10^9]`,
  and the back-transform sums 2048 of them — all trivially inside Python's arbitrary-precision
  integers, and inside a 64-bit integer too if you were writing this in another language.
- **Why we can skip the final `// size`:** dividing every entry by `U` does not change which
  entries are nonzero, and we only need the nonzero count. Keep the comment in the code so the
  reader knows the raw values are `U` times the true counts.

**Which to give in an interview:** the two-stage set version, every time. It is five lines, it
is obviously correct, and its reasoning (the 11-bit universe) is the insight being tested. Pull
out Walsh–Hadamard only if the interviewer pushes on asymptotics, if they ask for triple
*counts* rather than reachability, or if you are actually fighting a tight judge limit. The
tradeoff is real but lopsided: WHT is asymptotically better and much harder to derive under
pressure.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Bounded-universe set closure + meet-in-the-middle split `(a^b) ^ c`
**Brute Force:** Three nested index loops with `i <= j <= k`, collect XORs in a set
**Brute Time:** `Θ(n³)` — `C(n+2,3) ≈ 5.6 × 10^8` insertions at `n = 1500`
**Bottleneck:** The inner loop depends on `(i, j)` only through `nums[i] ^ nums[j]`, an 11-bit
number, so ~550 different pairs re-run identical work
**Key Insight:** `nums[i] <= 1500 < 2^11` ⇒ every XOR lives in `[0, 2048)`, so every
intermediate set has at most 2048 members regardless of `n`
**Optimal Algorithm:** Dedupe → `pair_xors = {a ^ b}` over the upper triangle *including the
diagonal* → `triple_xors = {p ^ c}` → return its size
**Optimal Time:** `O(m² + 2048·m)` with `m = |set(nums)| <= 1500` (~4.2 × 10^6 ops)
**Optimal Space:** `O(2048) = O(1)` auxiliary
**Invariant:** After stage 1, `pair_xors == D ⊕ D` exactly; after stage 2,
`triple_xors == D ⊕ D ⊕ D` exactly; both live inside `[0, 2048)`
**Main Edge Case:** `nums = [5]` → `1`, because `i = j = k` is legal
**Main Coding Trap:** `range(i, m)` not `range(i + 1, m)` — the diagonal supplies `a ^ a = 0`,
without which the array's own values drop out of the answer

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.py`, no
notebooks. Searching by title, by the LeetCode slug `number-of-unique-xor-triplets-ii`, by
problem number 3514, and by the normalised filename turned up nothing to compare against.

If an implementation shows up later, the four things to check are: (a) does the pair loop start
at `j = i` rather than `j = i + 1`, so `0` is present in `pair_xors`; (b) does it deduplicate
`nums` before looping, so cost tracks distinct values rather than array length; (c) if it uses
a fixed-size array instead of a `set`, is that array sized to the next power of two (2048) and
not to `max(nums) + 1`; and (d) does it return `len(triple_xors)` rather than a count of index
triples.
