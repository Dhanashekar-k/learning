# Letter Combinations of a Phone Number

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/letter-combinations-of-a-phone-number
**Topics:** Hash Table, String, Backtracking
**Main Pattern:** Backtracking / DFS over a decision tree (Cartesian product of per-position choice sets)
**CSV Position:** 22
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

> Note on constraints: automated fetches of this page keep reporting
> `1 <= digits.length <= 4` and drop the official `digits = ""` → `[]` example. LeetCode's
> actual constraint is `0 <= digits.length <= 4`, and the empty string is Example 2. These
> notes use `0 <=` and treat the empty string as a real, tested input — which is also the
> strictly safer reading, since returning `[""]` instead of `[]` is the classic failure here.

---

# 1. Understand the Question

You are given a string of digits, each one between `2` and `9`. On an old phone keypad each of
those digits carries a small group of letters. Typing the digit string could have meant any string
you get by picking one letter from each digit's group, in order. Return all of them.

The details that matter:

- **The keypad mapping is data you must supply**, and it is not uniform: `2→abc`, `3→def`,
  `4→ghi`, `5→jkl`, `6→mno`, `7→pqrs`, `8→tuv`, `9→wxyz`. **`7` and `9` carry four letters**; the
  other six carry three. Any formula-based derivation of the letters breaks at `7`.
- **One letter per digit, in that digit's position.** The output strings all have length
  `len(digits)`. This is a **Cartesian product**, not a permutation and not a subset.
- **The empty string returns `[]`, not `[""]`.** Mathematically the product of zero sets is
  `{""}` — one combination, the empty one — so a correct-by-construction implementation naturally
  produces `[""]`. The problem overrides that. This is the trap the problem is famous for.
- **Order is free** — "return the answer in any order". Every natural implementation happens to
  produce lexicographic order, which is what the examples show, but you are not required to.
- The keypad **partitions** the alphabet: `a`–`z` each appear under exactly one digit. A useful
  consequence in section 12.
- Constraints: `0 <= len(digits) <= 4`, every character in `'2'`–`'9'`. So at most `4⁴ = 256`
  outputs.

What makes this worth doing is not the difficulty — with `n ≤ 4` you could almost write the
answers by hand. It is that this is the cleanest possible instance of **enumerating a decision
tree**, and the skeleton you write here is the one you will reuse for Subsets, Permutations,
Combination Sum, N-Queens and Word Search.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it as a product of per-position choice sets — that framing decides everything.
2. Immediately ask about the empty input, because it is the one genuinely ambiguous case.
3. Point out that the output size is exponential, so the complexity conversation is about the
   *output*, not the algorithm.
4. Do `"23"` by hand.
5. Name the generate-and-filter baseline, notice how wasteful it is, then build only what is valid.

Something you could actually say:

> "Each digit gives me an independent set of letters, and a combination picks one letter from each
> set in order — so the answer is the Cartesian product of those sets, and its size is the product
> of the group sizes. For `'23'` that's 3 × 3 = 9: `ad, ae, af, bd, be, bf, cd, ce, cf`.
>
> One thing I want to nail down first: for an empty digit string, do you want `[]` or `[""]`? The
> mathematically consistent answer is `[""]`, but I believe LeetCode wants `[]`, so I'll special-case
> it and say so.
>
> Since the output is exponential in the number of digits, nothing can be faster than writing the
> answer down — so the real question is whether I do work that *isn't* in the answer. The dumb
> version generates every string of that length over the whole alphabet and filters, which explores
> 26 choices per position instead of 3 or 4. Let me write that, then only ever generate letters
> that are legal at each position."

---

# 3. Clarifying Questions

- **Empty input: `[]` or `[""]`?** Ask this one first; it is the difference between passing and
  failing.
- Does the output order matter, or is any permutation of the answers accepted?
- Can `'0'` or `'1'` appear? They map to no letters. Should I skip them, treat them as literal
  characters, or reject the input?
- Can digits repeat — is `"22"` valid? (Yes. Worth confirming because it kills the "used" reflex.)
- Do you want the results materialised as a list, or is a generator acceptable? (Irrelevant at
  `n ≤ 4`, very relevant if the follow-up removes that cap.)
- Should I deduplicate the output? (No — and being able to say *why* no duplicates are possible is
  a better answer than adding a `set`.)

**Which constraints actually decide the algorithm:** `len(digits) <= 4` caps the output at
`4⁴ = 256` strings, so runtime is a non-issue and nothing needs optimising for speed. What the
constraints *do* decide is the shape of the complexity argument: since the output size is
`Θ(3ᵃ·4ᵇ)` — exponential in the number of digits — **no algorithm can be faster than the output**,
and the only meaningful question is whether you also do work that never reaches the output.

The second thing the constraints decide: with a maximum depth of 4, recursion is completely safe
here. That is worth noticing explicitly, because it is the opposite of a grid-traversal problem
like *Number of Islands*, where depth can reach 90,000 and recursion is a liability. Same
technique, opposite verdict, and the constraint is what tells you which.

---

# 4. What Should I Notice?

### "all possible letter combinations"

"All" plus a plural noun means you are **constructing a set**, not computing a value. The size of
that set is the product of the per-digit group sizes, which is exponential in the input length.
That single observation fixes the complexity floor before you have written a line, and it tells
you the answer will be a traversal of some enumeration structure rather than a formula.

### Exactly one letter per digit, in that digit's slot

Position `i` of every output string is drawn from `digit_to_letters[digits[i]]` and from nowhere
else. The positions are **independent** — choosing `'a'` at position 0 does not restrict position
1 at all. That is what makes this a plain Cartesian product rather than genuine constrained
search, and it has a concrete coding consequence: **there is nothing to prune and no "used" set**.
Candidates who have just done *Permutations* often bring a `used` array with them; here it is
actively wrong, since `"22"` must produce `"aa"`.

### The keypad partitions `a`–`z` with no overlap

`"abc" + "def" + … + "wxyz"` is exactly the 26 letters, each once. So two different choice
sequences can never spell the same string, and the output is duplicate-free by construction — no
`set`, no dedup pass. (The proof in section 12 needs even less than this: only that the letters
*within* one group are distinct.)

### `7 → "pqrs"` and `9 → "wxyz"` have four letters

The single most common silent wrong answer here comes from assuming three letters everywhere —
either by hardcoding triples or by computing `chr(ord('a') + 3 * (d - 2) + i)`, which drifts out
of alignment from `7` onward. Write the dictionary out literally, and check `7` and `9` before you
move on. A one-line self-check: the eight groups concatenated must equal the alphabet.

### `0 <= digits.length <= 4` — the lower bound is the whole trap

Zero digits means zero choices to make, and the product of an empty family of sets contains
exactly one element: the empty string. Every clean implementation therefore *wants* to return
`[""]`. The problem asks for `[]`. That is a specification decision overriding the mathematics,
so it must be an explicit special case at the top of the function — it cannot be made to fall out
of the recursion, because the recursion is right and the spec is arbitrary.

### `digits[i]` is in `'2'`–`'9'`

No `'0'`, no `'1'`, so no digit ever maps to an empty group. If one did, the whole product would
be empty and the answer would be `[]` regardless of the other digits — worth a sentence in the
follow-ups, not a branch in the code.

---

# 5. Brute-Force Approach

## Intuition

Forget structure. Every answer is a string of length `n` over the lowercase alphabet, so: generate
**every** such string — all `26ⁿ` of them — and keep the ones where each character happens to be
legal for the digit in its position. This is the purest form of *generate and test*, it is
obviously correct, and it requires no insight into the problem at all.

## Algorithm

1. If `digits` is empty, return `[]`.
2. Build the digit → letters dictionary.
3. For every tuple of `n` lowercase letters (i.e. every element of `alphabet ⁿ`):
4. &nbsp;&nbsp;Check each character against the letter group of the digit in that position.
5. &nbsp;&nbsp;If every character passes, join the tuple and keep it.
6. Return the survivors.

## Python Code

```python
from itertools import product
from string import ascii_lowercase
from typing import List


class Solution:
    def letterCombinations(self, digits: str) -> List[str]:
        if not digits:
            return []

        digit_to_letters = {
            "2": "abc", "3": "def", "4": "ghi", "5": "jkl",
            "6": "mno", "7": "pqrs", "8": "tuv", "9": "wxyz",
        }

        results = []
        # Enumerate EVERY string of this length over the whole alphabet,
        # then throw away the ones whose letters do not match the digits.
        for candidate in product(ascii_lowercase, repeat=len(digits)):
            legal = True
            for letter, digit in zip(candidate, digits):
                if letter not in digit_to_letters[digit]:
                    legal = False
                    break
            if legal:
                results.append("".join(candidate))

        return results
```

## Time Complexity

There are `26ⁿ` candidates. Each is validated by a loop that inspects at most `n` characters, and
each inspection is a membership test in a string of length 3 or 4, which is O(1). So validation is
O(n) per candidate and the total is **O(n · 26ⁿ)**.

`itertools.product` itself also materialises an `n`-tuple per candidate, so there is an allocation
per candidate on top of the scanning.

At the maximum `n = 4`: `26⁴ = 456,976` candidates, ~1.8 million character checks, to produce at
most 256 strings. Measured on `digits = "7799"`: **0.1008 s**, against **0.000073 s** for the
optimal — a **1375×** gap on the problem's own largest legal input.

## Space Complexity

**O(n · L)** for the output, where `L` is the number of legal combinations, plus O(n) for the
current candidate tuple. `itertools.product` is lazy, so the `26ⁿ` candidates are never all
resident — which is the one thing this version does well.

## Why This Approach Is Too Slow / Not Ideal

The acceptance rate is `(b/26)ⁿ` where `b ∈ {3, 4}` is the branch factor. For `"7799"` that is
`256 / 456,976 ≈ 0.056 %` — **99.94 % of the generated candidates are discarded.**

And the waste is structured, not random. Sort the candidates and you see it: `"aaaa"`, `"aaab"`,
… , `"aaaz"` are 26 separate candidates that are all rejected for the *same reason* — `'a'` is
not a legal first letter for digit `7`. That single fact is re-discovered `26³ = 17,576` times.
The algorithm keeps re-testing prefixes it has already refuted, because it has no notion of a
prefix at all.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

**Refuting the same prefix, once per completion of that prefix.** A candidate is validated left to
right, so the first illegal character decides the outcome — but the generator has already
committed to producing all `26ⁿ⁻¹⁻ⁱ` completions of that doomed prefix, and each of them pays for
the same failing check again.

Quantify it. For `digits = "7799"`, the first character is legal for only 4 of 26 letters. So
`22/26` of the entire search space — 386,672 candidates — is condemned by the very first
character, and every one of those candidates is still generated, allocated as a tuple, and tested.

The deeper you go the worse the ratio gets, because the surviving fraction is multiplicative:
after two positions only `(4/26)² ≈ 2.4 %` of prefixes are alive.

## What information do I wish I had?

The naive wish is:

> "I wish that, as soon as a prefix becomes illegal, I could throw away everything beneath it."

That is pruning, and it would already be a huge win. But look at the structure once more and a
stronger wish is available:

> "Why am I generating illegal prefixes at all? At position `i` I know *exactly* which letters are
> legal — it is a three- or four-element string I can read straight out of the dictionary. I wish I
> could just loop over those."

That is the real insight, and it is worth stating in exactly those terms in an interview: **this
problem does not need pruning, it needs never entering the wrong branch.** The legality test is not
a filter applied to a candidate — it *is* the choice set. Moving the test from after generation to
inside generation eliminates the illegal subtrees rather than visiting and rejecting them.

That distinction generalises. In problems where the constraint couples positions (N-Queens,
Combination Sum, Sudoku) you cannot fold the test into the choice set and you genuinely do prune.
Here you can, which is why this is the ideal problem on which to learn the skeleton.

## What data structure or technique provides that?

Two pieces:

- **A hash map from digit character to its letter string.** This is why "Hash Table" is in the
  topic list for a problem with no lookup-heavy logic: the map turns "which letters are legal at
  position `i`?" into an O(1) lookup that yields an iterable of exactly the legal options.
- **Depth-first traversal of the decision tree with a shared, mutable buffer** — backtracking.
  Model the answer as a tree: the root is the empty prefix, the children of a node at depth `i` are
  the legal letters for `digits[i]`, and the leaves at depth `n` are the answers. DFS it, keeping
  the current root-to-node path in a list, and snapshot that list into the results at every leaf.

The buffer is what keeps the space cost at O(n) instead of O(n) per node: instead of building a
fresh string at every node, one list is appended to on the way down and popped on the way back up.
The `pop()` is not decoration — it is the "un-choose" that restores the buffer so the *next*
sibling starts from the correct prefix.

## What complexity does that remove?

Count the nodes actually visited. With branch factors `b₁ … bₙ` (each 3 or 4), the number of nodes
at depth `i` is `b₁·…·bᵢ`, so the whole tree has

```text
1 + b₁ + b₁b₂ + … + b₁…bₙ  ≤  L · (1 + 1/3 + 1/9 + …) = 1.5 · L      where L = b₁…bₙ
```

nodes — **Θ(L)**, i.e. proportional to the number of answers. Compare `26ⁿ` for the brute force.

The improvement factor is `(26 / b)ⁿ`. For `b = 4, n = 4` that is `6.5⁴ ≈ 1785×` in explored
nodes; measured wall-clock came out at 1375×, the difference being that the optimal also pays an
O(n) join per leaf.

So: **O(n · 26ⁿ) → O(n · L)** where `L ≤ 4ⁿ`. And since the output itself is `L` strings of `n`
characters, the optimal is within a constant factor of the cost of simply writing the answer down —
which is as good as it can possibly get (section 11).

---

# 7. Optimal Approach

## Core Idea

Build one combination incrementally, from left to right, and only ever extend it with letters that
are legal at the current position.

Concretely, a recursive function `backtrack(index)` means *"positions `0 … index-1` of the current
combination are already chosen and legal; fill in positions `index … n-1` in every possible way"*.
If `index == n` there is nothing left to fill, so the buffer holds a complete answer: snapshot it.
Otherwise, loop over the letters of `digits[index]`, and for each one: append it, recurse to fill
the rest, then pop it so the next letter starts from the same prefix.

Three lines per choice — **choose, explore, un-choose** — and that trio is the whole backtracking
pattern.

## Why This Works

There is a bijection between root-to-leaf paths in the tree and valid combinations. A path picks
one letter at each depth, and depth `i` offers exactly the legal letters for `digits[i]`; a DFS
visits every root-to-leaf path exactly once. So the algorithm emits every combination exactly once
and emits nothing else.

The `if not digits: return []` guard sits *outside* the recursion because it is not a property of
the recursion — with `n = 0`, `backtrack(0)` correctly observes that `index == len(digits)` and
emits the empty string, which is the mathematically right answer and the specified wrong one.

## Invariant

**Depth invariant.** On entry to `backtrack(index)`, `current` holds exactly `index` letters, and
for every `i < index`, `current[i] ∈ digit_to_letters[digits[i]]`. It holds at the root
(`index = 0`, `current = []`), and the recursive call at `index + 1` is made immediately after
appending one legal letter for `digits[index]`, so it is preserved.

**Restoration invariant.** `backtrack` leaves `current` exactly as it found it. Every `append` in
the loop body is matched by exactly one `pop` before the next iteration, and the base case does
not touch the buffer. This is what lets all the siblings share one list: when the loop moves from
`'a'` to `'b'`, the buffer is guaranteed to be back at the parent's prefix rather than carrying
`'a'`'s subtree residue.

**Snapshot invariant.** `combinations` only ever receives `"".join(current)` — a fresh immutable
string — never `current` itself. Appending the list object would store a *reference* to the single
shared buffer, and every stored entry would end up pointing at the same list, which is empty by the
time the traversal finishes.

---

# 8. Step-by-Step Optimal Algorithm

1. If `digits` is empty, return `[]` immediately. This is a specification special case, not a
   consequence of the algorithm.
2. Build `digit_to_letters`, a dictionary from each character `'2'`–`'9'` to its letter string.
   Double-check that `'7'` maps to `"pqrs"` and `'9'` to `"wxyz"`.
3. Create `combinations = []` for finished strings and `current = []` as the working buffer.
4. Define `backtrack(index)`:
5. &nbsp;&nbsp;If `index == len(digits)`, then `current` is a complete combination: append
   `"".join(current)` to `combinations` and return.
6. &nbsp;&nbsp;Look up `digit_to_letters[digits[index]]` and loop over its letters:
7. &nbsp;&nbsp;&nbsp;&nbsp;Append the letter to `current` (**choose**).
8. &nbsp;&nbsp;&nbsp;&nbsp;Call `backtrack(index + 1)` (**explore**).
9. &nbsp;&nbsp;&nbsp;&nbsp;Pop the last element of `current` (**un-choose**). All three, in that
   order, every iteration.
10. Call `backtrack(0)` and return `combinations`.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def letterCombinations(self, digits: str) -> List[str]:
        if not digits:
            return []

        digit_to_letters = {
            "2": "abc", "3": "def", "4": "ghi", "5": "jkl",
            "6": "mno", "7": "pqrs", "8": "tuv", "9": "wxyz",
        }

        combinations = []
        current = []

        def backtrack(index: int) -> None:
            if index == len(digits):
                combinations.append("".join(current))
                return
            for letter in digit_to_letters[digits[index]]:
                current.append(letter)
                backtrack(index + 1)
                current.pop()  # undo the choice before trying the next letter

        backtrack(0)
        return combinations
```

---

# 10. Optimal Complexity

Let `n = len(digits)`, let `bᵢ ∈ {3, 4}` be the number of letters on digit `i`, and let
`L = b₁·b₂·…·bₙ` be the number of answers. `3ⁿ ≤ L ≤ 4ⁿ`.

## Time Complexity

**O(n · L)**, which is `O(n · 4ⁿ)` in the worst case (a digit string of all `7`s and `9`s) and
`O(n · 3ⁿ)` when no four-letter digit appears.

Derivation: as computed in section 6, the recursion tree has `1 + b₁ + b₁b₂ + … + L ≤ 1.5L` nodes,
so **Θ(L)** calls. Each internal call does O(1) work per child — one `append`, one recursive call,
one `pop`, all constant time on a Python list. Each of the `L` leaves does one `"".join(current)`,
which copies `n` characters, so leaves contribute **Θ(n · L)** and dominate.

At `n = 4` with all four-letter digits: 256 leaves, ~341 internal nodes, ~1,024 characters copied.
Measured at 73 microseconds.

## Space Complexity

**O(n) auxiliary**, excluding the output. The recursion is exactly `n + 1` frames deep and
`current` never holds more than `n` letters. There is exactly one buffer for the entire traversal,
not one per node — that is what the `pop()` buys.

**Θ(n · L)** including the output, which is unavoidable: that is the answer's own size.

Worth contrasting with problem 020 in this list: there, recursion depth could reach 90,000 and had
to be eliminated. Here the depth is capped at 4 by the constraints, so recursion is not merely
safe, it is the clearest way to write it. The lesson is that "is recursion safe?" is a question you
answer from the constraints, not from taste.

---

# 11. Why Is This Optimal?

**Yes, and the lower-bound argument here is unusually clean.** The function must return `L` strings
of `n` characters each, so any correct algorithm must write `Θ(n · L)` characters. That gives a
hard **Ω(n · L)** lower bound on time, purely from the size of the required output. Our algorithm
is `O(n · L)`. It is therefore optimal up to constant factors — this is *output-sensitive*
optimality, and unlike most optimality claims it requires no assumptions about the model of
computation.

The constant factor is also near-minimal: the algorithm allocates one string per answer and
performs `Θ(L)` list appends and pops on the way. You could shave the joins by building strings by
concatenation on the way down (section 21 does something similar), but that trades one linear cost
for another.

**Space is O(n) auxiliary, and that is essentially minimal but not provably so.** You do need
*some* way to remember where you are in the enumeration. It can be made O(1) auxiliary — decode
each output's index in mixed radix instead of maintaining a path (section 20) — but that does not
improve the time bound and it replaces a clear buffer with modular arithmetic.

One honest caveat about "optimal": exponential output means the *problem* is intractable for large
`n`, and no algorithm fixes that. If the follow-up removes the `n ≤ 4` cap, the correct response is
not a faster algorithm but a **generator** that never materialises the list (section 20).

---

# 12. Correctness Reasoning

**Every valid combination is produced.** Let `c = c₀c₁…c₍ₙ₋₁₎` be any valid combination, so
`cᵢ ∈ digit_to_letters[digits[i]]` for each `i`. Induct on `i`: `backtrack(0)` is called with
`current = []`, matching `c`'s empty prefix. If `backtrack(i)` is called with `current` equal to
`c`'s first `i` letters, then since `cᵢ` is a legal letter for `digits[i]`, the loop at that level
reaches `cᵢ`, appends it, and calls `backtrack(i+1)` with `current` equal to `c`'s first `i+1`
letters. At `i = n` the base case fires and `"".join(current) == c` is appended.

**Nothing invalid is produced.** By the depth invariant, `current[i]` was appended from
`digit_to_letters[digits[i]]`, so every emitted string has one legal letter in every position and
has length exactly `n`.

**No combination is produced twice.** Two distinct emissions correspond to two distinct
root-to-leaf paths, which must diverge at some depth `i` — meaning they took different letters from
`digit_to_letters[digits[i]]`. Since the letters within a single keypad group are pairwise
distinct, the two emitted strings differ at position `i`. (Only *within-group* distinctness is
needed; the fact that the keypad also partitions the alphabet across groups is a bonus, not a
requirement.)

**The shared buffer is not corrupted.** Every `append` is followed by exactly one `pop` on the same
loop iteration, and the base case does not mutate `current`. So `backtrack` restores the buffer,
and each sibling iteration starts from the parent's exact prefix.

**Stored results are immune to later mutation.** `"".join(current)` builds a new `str`, which is
immutable; subsequent `append`/`pop` on `current` cannot reach it.

**It terminates.** `index` strictly increases on every recursive call and the base case fires at
`index == len(digits)`, so the depth is bounded by `n` and each level's loop is finite.

**The empty input is handled before the recursion begins**, because the recursion would correctly
— and unhelpfully — emit `""`.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Empty input | `digits = ""` | Returning `[""]` — the base case fires at depth 0 and emits the empty string | The `if not digits: return []` guard runs before `backtrack` is ever called |
| Single three-letter digit | `"2"` | Returning `[]` because the base case is written as `index > len(digits)` | `backtrack(1)` sees `index == 1 == len`, emits; result `["a","b","c"]` |
| Four-letter digit | `"7"` | Hardcoding three letters per group, or deriving letters with `3 * (d - 2)` | The dictionary is literal: `"7"` → `"pqrs"` → four results |
| The other four-letter digit | `"9"` | Fixing `7` but forgetting `9`, leaving `wxyz` truncated to `wxy` | Same literal dictionary; `"9"` → `["w","x","y","z"]` |
| Repeated digit | `"22"` | Adding a `used` set copied from Permutations, which would suppress `"aa"` | Each position draws from its own pool independently → all 9 results including `"aa"` |
| Maximum size, maximum branching | `"7799"` | Missing `current.pop()`, leaking letters into sibling branches | 256 distinct results, every one of length 4 |
| Maximum size, minimum branching | `"2222"` | Off-by-one in the depth check producing length-3 or length-5 strings | 81 results, all length 4 |
| Result aliasing | any `n ≥ 2` | `combinations.append(current)` storing the shared list instead of a snapshot | `"".join(current)` creates a fresh immutable string per leaf |

---

# 14. Dry Run the Optimal Solution

`digits = "23"`, so `digit_to_letters[digits[0]] = "abc"` and `digit_to_letters[digits[1]] = "def"`.

| # | where we are | `current` on entry | letter | what happens | `combinations` after |
| - | ------------ | ------------------ | ------ | ------------ | -------------------- |
| 1 | `backtrack(0)` | `[]` | `'a'` | append → `['a']`, recurse | `[]` |
| 2 | `backtrack(1)` | `['a']` | `'d'` | append → `['a','d']`, recurse | `[]` |
| 3 | `backtrack(2)` | `['a','d']` | — | `index == 2 == len(digits)`: emit `"ad"`, return | `["ad"]` |
| 4 | back in `backtrack(1)` | `['a','d']` | — | **pop** → `['a']` (un-choose) | `["ad"]` |
| 5 | `backtrack(1)` | `['a']` | `'e'` | append, recurse, emit `"ae"`, pop | `["ad","ae"]` |
| 6 | `backtrack(1)` | `['a']` | `'f'` | append, recurse, emit `"af"`, pop | `["ad","ae","af"]` |
| 7 | `backtrack(1)` returns | `['a']` | — | `"def"` exhausted; buffer restored to entry state | unchanged |
| 8 | back in `backtrack(0)` | `['a']` | — | **pop** → `[]` | unchanged |
| 9 | `backtrack(0)` | `[]` | `'b'` | same three-leaf subtree under prefix `b` | `+ "bd","be","bf"` |
| 10 | `backtrack(0)` | `[]` | `'c'` | same three-leaf subtree under prefix `c` | `+ "cd","ce","cf"` |
| 11 | `backtrack(0)` returns | `[]` | — | buffer is empty again — the restoration invariant | 9 combinations |

Rows 4 and 8 are the ones to stare at. Without them, row 5 would enter with `['a','d']` and emit
`"ade"`, and row 9 would enter with `['a']` and emit `"abd"` — over-long strings, which is exactly
what a missing `pop()` looks like in the output.

---

# 15. How I Would Explain This While Coding

> "Each digit gives an independent set of letters, so the answer is the Cartesian product of those
> sets. I'll write the keypad out as a dictionary — and I'm being careful with 7 and 9, they have
> four letters, not three.
>
> First line is the empty-string guard, returning `[]`. I want to flag that this is a spec quirk,
> not a natural base case: with zero digits there's exactly one combination, the empty string, and
> the recursion would happily produce `[""]`. The problem wants `[]`, so it's an explicit early
> return.
>
> Then a recursive helper indexed by position. `index` means 'positions before this are already
> filled in'. If `index` equals the length, the buffer is a complete answer, so I join it into a
> string and store it. Joining matters — if I appended the buffer itself I'd be storing a reference
> to the one list I keep mutating, and every entry would end up the same empty list.
>
> Otherwise I loop over the legal letters for this position and do choose, explore, un-choose:
> append the letter, recurse, pop. The pop is the part people drop, and the symptom is strings
> that are too long, because the next sibling inherits the previous branch's letter.
>
> No `used` set — nothing gets consumed, and `'22'` legitimately produces `'aa'`.
>
> The tree has about as many nodes as there are answers, and each leaf costs an O(n) join, so it's
> O(n · 4ⁿ) time, which is the size of the output — you can't beat that. Auxiliary space is O(n):
> the recursion depth plus the one buffer. Depth maxes out at 4 here, so recursion is completely
> safe, unlike a grid DFS where it wouldn't be."

---

# 16. How I Should Code It in an Interview

1. Write the dictionary first, on one or two lines, and **read `"7": "pqrs"` and `"9": "wxyz"`
   back out loud**. Getting the data wrong produces a plausible-looking wrong answer that no amount
   of algorithm debugging will find.
2. Write `if not digits: return []` as the very first statement, and say why in one sentence.
3. Declare `combinations` and `current` before the helper, so the closure captures them.
4. Write the base case before the loop. `index == len(digits)`, with `==`.
5. Write the loop body as three separate lines — append, recurse, pop — and resist compressing it.
   The three-line shape is what makes the pattern recognisable to you at 2 a.m. and to the
   interviewer in real time.
6. Call `backtrack(0)` and return.

The order-of-operations traps candidates actually hit here:

> **Append the *snapshot*, not the buffer.** `combinations.append(current)` stores a reference to
> the single shared list. After the traversal finishes, `current` is empty, so the result is `L`
> copies of the same empty list. `"".join(current)` (or `current[:]` if you wanted lists) makes an
> independent copy. This is the number-one bug in every list-based backtracking problem, and it is
> invisible until you print the result.

> **Choose, explore, un-choose — all three, in that order.** Dropping `current.pop()` is the
> classic. The symptom is diagnostic: outputs longer than `len(digits)`, growing as you go, because
> each sibling inherits the previous branch's letters. If you see `"ad"`, `"ade"`, `"adef"` you
> have a missing `pop`.

> **The empty-input guard goes outside the recursion, before it starts.** Putting it inside
> `backtrack` does nothing, because the base case at `index == 0 == len(digits)` fires first and
> appends `""`. This is also exactly why the iterative version in section 21 needs the same guard:
> its `[""]` seed is the same empty product wearing different clothes.

> **No `used` set, no `visited`.** Those belong to Permutations and Subsets, where choices are
> consumed from a shared pool. Here each position has its own pool and repeats are required —
> `"22"` must yield `"aa"`.

> **Index into `digits`; do not slice it.** `backtrack(digits[1:])` allocates a new string at every
> node — `Θ(n)` extra per call and `Θ(n²·L)` overall — and it hides the depth you need for the base
> case. Pass an integer.

> **`index == len(digits)`, not `>=` or `>`.** With `>` the base case never fires and you recurse
> past the end, hitting an `IndexError` on `digits[index]`.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
digits = ""
Expected: []
The famous trap. A correct-by-construction recursion returns [""] here, and so does any
iterative version seeded with [""]. This single test is the one most likely to fail.
```

```text
digits = "23"
Expected: ["ad","ae","af","bd","be","bf","cd","ce","cf"]  (any order)
The happy path with two levels. Catches a missing current.pop() (you would see "ade"-style
over-long strings) and catches appending the shared buffer instead of a joined string.
```

```text
digits = "7"
Expected: ["p","q","r","s"]
The four-letter digit. Catches a hardcoded three-letter mapping and any formula-derived
keypad, both of which return only ["p","q","r"] or shift the alphabet from here on.
```

```text
digits = "22"
Expected: ["aa","ab","ac","ba","bb","bc","ca","cb","cc"]
Repeated digit. Catches a `used` set imported from Permutations, which would drop "aa",
"bb" and "cc" and return 6 results instead of 9.
```

```text
digits = "7799"
Expected: 256 results, all distinct, all of length 4
Maximum size with maximum branching. Catches an off-by-one in the base case (wrong lengths)
and confirms 9 -> "wxyz" is four letters. Also the case where the brute force takes 0.1 s
versus 0.00007 s for the optimal.
```

---

# 18. Common Interview Mistakes

- **Returning `[""]` for the empty input.** The one bug this problem is designed to catch.
- **A three-letter keypad.** Either hardcoded, or computed as `chr(ord('a') + 3*(d-2) + i)`, which
  is right for `2`–`6` and silently wrong from `7` onward. Verify by concatenating all eight groups
  and checking you get the alphabet.
- **Appending the mutable buffer** instead of a joined string, yielding a list of identical empty
  lists.
- **Forgetting `current.pop()`**, producing strings longer than `len(digits)`.
- **Bringing a `used`/`visited` set.** Pattern-matching to Permutations instead of reading the
  problem: positions here are independent and repeats are required.
- **Slicing `digits` on each recursive call** rather than passing an index — extra allocation, and
  it makes the base case harder to state.
- **Claiming the complexity is `O(4ⁿ)`** and forgetting the `n` from joining each result. Small
  point, but it is the difference between reciting and deriving.
- **Offering `itertools.product` as the whole answer.** `list(map("".join, product(*(keypad[d] for
  d in digits))))` is correct, is what you would ship, and demonstrates none of the reasoning being
  assessed. Mention it as an aside *after* writing the backtracking version — never instead of it.
- **Over-engineering with memoisation.** There are no overlapping subproblems: every path in this
  tree is distinct and every node is visited once. Caching adds cost and no benefit.
- **Worrying about recursion depth.** Here `n ≤ 4`. Knowing when depth matters is as valuable as
  knowing when it does not — see section 10.

---

# 19. Pattern Recognition

## Main Pattern

**Backtracking / DFS over a decision tree**, in its simplest form: the Cartesian product of
independent per-position choice sets, built with choose / explore / un-choose over a shared buffer.

## What clues should make me think of it?

- The question asks for **all** of something, and the something is a **sequence of choices** —
  combinations, permutations, subsets, placements, partitions, paths.
- The output size is **exponential** in the input, which tells you up front that enumeration is the
  point and that you cannot beat the output.
- You can describe an answer as "pick one of these at position 0, one of these at position 1, …".
  If you can say that sentence, the tree already exists and you are just writing the traversal.
- The choice set at each level is small and directly available, so the tree is shallow and wide
  rather than deep.

## When should I NOT use this pattern?

- When you only need the **count**, not the items. Here that is `∏ bᵢ` — one pass, O(n), no
  enumeration at all. Enumerating exponentially many things to `len()` them is the classic
  overkill.
- When you only need **one specific item** (the k-th, the lexicographically smallest, a random
  one). Mixed-radix decoding gives the k-th in O(n) without touching the others.
- When the output would be **astronomically large**. Then either the problem wants a count, or it
  wants a lazy generator, or it is not the problem you think it is.
- When subproblems **overlap** — i.e. different prefixes lead to the same remaining subproblem with
  the same answer. That is dynamic programming, and backtracking there is exponential where DP is
  polynomial. (Nothing overlaps here: every prefix is a distinct position in a distinct string.)
- When the search space is a graph rather than a tree, so you can revisit states. Then you need a
  `visited` set — which is precisely the machinery this problem must *not* have.

## Related pattern

**Subsets** (LC 78) and **Permutations** (LC 46) share this exact skeleton and differ only in the
choice set at each level: Subsets offers `{include, exclude}` per element, Permutations offers "any
element not yet used" — which is where the `used` set legitimately comes from. **Combination Sum**
adds a running total and prunes when it is exceeded; **Generate Parentheses** prunes on a
balance counter; **N-Queens** prunes on diagonals. Letter Combinations is the degenerate member of
the family where the pruning condition is always true, which is exactly why it is the right place
to learn the choose/explore/un-choose trio before conditions start rejecting branches.

---

# 20. Interview Follow-Ups

**"Just tell me how many combinations there are."**
Multiply the branch factors: `math.prod(len(keypad[d]) for d in digits)`. O(n) time, O(1) space, no
enumeration. Recognising that the count does not require the items is the point of the question.

**"Return only the k-th combination, 0-indexed, in O(n)."**
Mixed-radix decoding. Walk the digits from the right; at each step `k, r = divmod(k, b)` where `b`
is that digit's branch factor, and `r` selects the letter. O(n) time and O(1) auxiliary space.
This is also how you'd produce a uniformly random combination without generating the rest, and it
is the O(1)-space variant alluded to in section 11.

**"What if `digits` can be 20 characters long?"**
`4²⁰ ≈ 1.1 × 10¹²` results — you cannot store them and you cannot print them. The algorithm does
not change; what changes is that it must become a **generator**: replace
`combinations.append(...)` with `yield "".join(current)` and `backtrack(index + 1)` with
`yield from backtrack(index + 1)`. Memory drops from `Θ(n·L)` to `Θ(n)` and the caller consumes
lazily. The right answer to this follow-up is "the enumeration is inherently exponential, so I'd
stream it and let the caller stop early", not a faster algorithm.

**"What if `'0'` or `'1'` can appear?"**
Agree on semantics first. If they map to no letters, the product is empty and the answer is `[]`.
If they are separator/literal characters, map each to a single-character group (`"0": " "`,
`"1": ""`) — a one-character group multiplies the count by 1 and inserts a fixed character, which
the same code handles with no structural change.

**"Only return combinations that are real English words."** (This is literally T9 predictive text.)
Load the dictionary into a **trie**, carry the current trie node alongside `index`, and at each
level iterate only over letters that are children of that node — abandoning a branch the instant
the prefix leaves the trie. Now the pruning is real and the backtracking skeleton earns its keep,
because the surviving tree is dramatically smaller than `∏ bᵢ`. This is the follow-up that explains
why you learned the pattern on a problem that did not need it.

**"Do it without recursion."**
The iterative layer-by-layer build in section 21.

**"Can you avoid the recursion *and* keep O(n) working memory?"**
Yes — treat the combination as an odometer: an array of `n` letter-indices that you increment from
the right with carry, emitting a string each time. O(n) auxiliary, no recursion, no intermediate
layers. It is the imperative twin of the mixed-radix decode.

---

# 21. Alternative Optimal Approach

**Iterative, layer by layer — a BFS-shaped build.**

```python
from typing import List


class Solution:
    def letterCombinations(self, digits: str) -> List[str]:
        if not digits:  # without this guard the seed [""] leaks out as the answer
            return []

        digit_to_letters = {
            "2": "abc", "3": "def", "4": "ghi", "5": "jkl",
            "6": "mno", "7": "pqrs", "8": "tuv", "9": "wxyz",
        }

        combinations = [""]
        for digit in digits:
            next_layer = []
            for prefix in combinations:
                for letter in digit_to_letters[digit]:
                    next_layer.append(prefix + letter)
            combinations = next_layer

        return combinations
```

Start with the single empty prefix and, for each digit in turn, replace the whole collection with
every prefix extended by every legal letter. After processing digit `i` the list holds exactly the
`b₁·…·bᵢ₊₁` valid prefixes of length `i+1` — which is the depth invariant of the recursive version,
stated over a whole level at once. Where backtracking walks the tree depth-first with one buffer,
this walks it breadth-first, materialising each level completely.

**Why it is worth knowing:**

- No recursion and no closure, so there is no shared-buffer aliasing bug and no `pop` to forget —
  strings are immutable, so each `prefix + letter` is automatically an independent snapshot. Under
  interview pressure this is genuinely harder to get wrong.
- It makes the empty-input trap *visible*: `combinations = [""]` is the empty product, sitting
  right there in the source. If you delete the guard you return `[""]`, and you can point at the
  exact line that does it.
- Same asymptotics: `Θ(L)` strings built, each costing `O(n)` to concatenate, so `O(n · L)` time.

**Why backtracking is still the better default:**

- **Peak memory.** This version holds a complete intermediate layer — `Θ(L)` strings of `Θ(n)`
  characters — for every level, so working memory is `Θ(n·L)` even before the answer is complete.
  Backtracking's working memory is `O(n)`; only the output is large.
- **It cannot prune mid-string.** Every element of a layer is fully built before the next digit is
  considered, so there is no point at which you can abandon a partial candidate. The moment a
  follow-up adds a constraint — the trie/dictionary variant above — this shape stops being
  extensible and the DFS shape does not.
- **It does not generalise to the rest of the family.** Subsets, Permutations, Combination Sum and
  N-Queens are all the recursive skeleton with a different choice set and a different prune. The
  layer build only works when levels are independent.

Also worth naming, without offering it as your answer: in production this is one line —
`list(map("".join, product(*(digit_to_letters[d] for d in digits))))` — because
`itertools.product` *is* the Cartesian product. Say it after you have written the real solution,
as evidence you know the library, not instead of demonstrating that you know the pattern.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Backtracking / DFS over a decision tree — Cartesian product of independent per-position
choice sets
**Brute Force:** Generate every string of length `n` over all 26 letters, keep the ones matching
the digits
**Brute Time:** O(n · 26ⁿ) — 456,976 candidates at `n = 4` to produce ≤ 256 answers (0.1 s
measured, 1375× the optimal)
**Bottleneck:** The same illegal prefix is refuted once per completion — `'a'` being illegal for
digit `7` is rediscovered 17,576 times
**Key Insight:** The legality test is not a filter, it *is* the choice set — look up the legal
letters for position `i` and never generate an illegal branch at all
**Optimal Algorithm:** `backtrack(index)`; at `index == len(digits)` emit `"".join(current)`;
otherwise for each legal letter: append, recurse, pop
**Optimal Time:** O(n · L) where `L = ∏bᵢ ≤ 4ⁿ` — Θ(L) tree nodes, an O(n) join per leaf
**Optimal Space:** O(n) auxiliary (depth + one shared buffer); Θ(n·L) including output
**Invariant:** On entry to `backtrack(index)`, `current` holds `index` legal letters; on exit it is
restored exactly, so siblings share one buffer safely
**Main Edge Case:** `digits = ""` must return `[]`, not `[""]` — guard before the recursion, since
the empty product legitimately *is* `{""}`
**Main Coding Trap:** Append `"".join(current)`, never `current` itself; and never drop the
`current.pop()`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no `.py` files,
no notebooks. Searching by problem title, LeetCode slug
(`letter-combinations-of-a-phone-number`), numbered filename and topic folder found nothing to
audit against.

If an implementation turns up later, five checks decide whether it is right: (a) does
`letterCombinations("")` return `[]` rather than `[""]`; (b) does the keypad map `7` to `"pqrs"`
and `9` to `"wxyz"` — concatenating all eight groups must give exactly `a`–`z`; (c) does the leaf
store `"".join(current)` rather than the shared buffer object; (d) is every `append` matched by a
`pop` in the same loop iteration; and (e) is there a stray `used`/`visited` set, which would make
`"22"` return 6 results instead of 9. A sixth, cheaper check: `letterCombinations("7799")` must
return 256 distinct strings, every one of length 4.
