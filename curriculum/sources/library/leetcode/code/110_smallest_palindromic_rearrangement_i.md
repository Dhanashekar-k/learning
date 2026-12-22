# Smallest Palindromic Rearrangement I

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/smallest-palindromic-rearrangement-i
**Topics:** String, Hash Table, Counting, Greedy, Sorting
**Main Pattern:** Counting sort + greedy construction from a forced multiset
**CSV Position:** 110
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are handed a string `s` that is **already a palindrome**. We must return the
**lexicographically smallest** string that is simultaneously:

1. a **rearrangement** of `s` — exactly the same letters with exactly the same multiplicities,
   just reordered, and
2. **a palindrome** itself.

Details that actually change the code:

- "Rearrangement" means the **multiset of characters is frozen**. We cannot add, drop or
  substitute a letter. Only the ordering is ours to choose.
- The output must *still* be a palindrome. That is the constraint that makes this more than
  `"".join(sorted(s))` — sorting `"daccad"` gives `"aaccdd"`, which is not a palindrome.
- The input being a palindrome is a **guarantee, not a question**. We never have to detect
  impossibility, and — more usefully — it tells us for free that **at most one letter has an
  odd count**, because a palindrome pairs position `i` with position `n-1-i`.
- Lexicographic comparison here is between strings of **equal length** (they are all
  rearrangements of `s`), so it reduces to "compare character by character; the first
  difference decides".
- Constraints: `1 <= len(s) <= 10^5`, lowercase English letters only, `s` is a palindrome.

What actually makes it hard is a trap rather than an algorithm. The obvious greedy —
"the answer starts with the smallest characters, so put the `n // 2` smallest characters
first" — is **wrong**, and it is wrong on inputs you will not think of unless you look for
them. For `s = "bbabb"` the `n // 2 = 2` smallest characters are `a` and `b`, giving a half of
`"ab"`; but then the mirror needs another `a`, and there is only one `a` in the whole string.
The real insight is that the first half's *contents* are not a choice at all.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate: same letters, still a palindrome, smallest by dictionary order.
2. Say out loud what the "input is a palindrome" guarantee buys you — at most one odd letter
   count, and the answer definitely exists.
3. Work one example by hand where sorting alone fails, so you have already ruled out the
   naive answer before the interviewer has to ask.
4. Name the exponential baseline (try every permutation) and its cost, then attack it.

Something you could actually say:

> "So I get a palindrome, and I have to shuffle its letters into the smallest palindrome I
> can. Same letter counts throughout — I can't introduce a letter. Let me try `daccad`:
> that's two `a`, two `c`, two `d`. If I just sort it I get `aaccdd`, which isn't a palindrome,
> so sorting alone is out. But a palindrome is determined by its first half, so really I'm
> choosing the smallest first half — and I think the *contents* of that half are actually
> forced, since each pair contributes one letter to each side. If that's true, then one `a`,
> one `c`, one `d` must go in the half, and the only freedom is their order, so `acd`, giving
> `acddca`. Let me sanity-check that against brute force before I commit."

---

# 3. Clarifying Questions

- Is `s` guaranteed to be a palindrome on **every** test, or is that only true of the
  examples? (Statement guarantees it; if it were not guaranteed I would have to decide what
  to return for an unrearrangeable string.)
- Lowercase English only, or could there be uppercase, digits or Unicode? (Affects whether a
  26-slot counting array is legal.)
- Should I return a new string, or is in-place mutation expected? (Python strings are
  immutable, so this only matters if the interviewer is thinking in C++.)
- If `s` is already the smallest palindromic rearrangement, do I just return it unchanged?
  (Yes — `"abcba"` maps to itself.)
- Is "lexicographically smallest" plain byte/ASCII order? (Yes for lowercase-only input.)

Do **not** ask "does the output have to be a palindrome" — the title answers that.

**Which constraints decide the algorithm:** `n` up to `10^5` rules out anything factorial or
quadratic outright, and makes even an `O(n log n)` sort of the full string more work than
necessary. The alphabet being **26 lowercase letters** is the decisive one: it lets us count
into a fixed-size array and emit letters in alphabet order, which is a counting sort in
disguise and runs in `O(n + 26)`. If the alphabet were unbounded we would fall back to
`sorted(s)` at `O(n log n)`.

---

# 4. What Should I Notice?

### "Palindrome" means position `i` and position `n-1-i` hold the same character

This is the structural fact everything else hangs off. It says the string is not `n`
independent choices — it is `⌊n/2⌋` *pairs* plus, when `n` is odd, one lone middle character.
So the object we are really choosing is a string of length `⌊n/2⌋`, and the rest is a mirror.
Whenever a problem says "palindrome" and "rearrange" in the same sentence, immediately stop
thinking about `n` positions and start thinking about `n/2` pairs.

### "Rearrangement" means the letter counts are an input, not a variable

Combine this with the pairing fact and something strong falls out. Each pair consumes **two
copies of the same letter**. So for every letter `c`, `count(c)` copies must be split as
`2 · (copies in the half) + (1 if c is the middle character else 0)`. Rearranged:
the half must contain exactly `count(c) // 2` copies of `c`. **There is no freedom in *what*
goes in the half — only in what order it goes.** That single deduction converts a search
problem into a construction problem.

### The input is guaranteed to be a palindrome

Which means at most one letter has an odd count (the middle one, when `n` is odd). We do not
have to handle "two letters both have odd counts" — an input like `"aabb"` cannot occur. That
guarantee is what lets the code write `middle = letter` with a plain assignment instead of
accumulating a list and then rejecting.

### "Lexicographically smallest" over a *fixed* multiset

Once the multiset of the half is pinned down, "smallest arrangement of a fixed multiset" has
a one-line answer: sort it ascending. There is nothing to search. This is the moment the
problem stops being a search and becomes an emit-in-order loop.

### `1 <= len(s) <= 10^5` and lowercase letters only

Linear time is expected and easily reachable; the bounded alphabet says to count into an
array of 26 rather than sort `n` characters.

---

# 5. Brute-Force Approach

## Intuition

We want the minimum over a set. So enumerate the set. Generate every distinct ordering of the
characters of `s`, throw away the ones that are not palindromes, and keep the smallest
survivor. This needs no insight at all, which is exactly what makes it the right thing to
write first — it is an oracle we can differential-test the clever version against.

## Algorithm

1. Enumerate every permutation of the characters of `s`. Deduplicate them, because `s` has
   repeated letters and `itertools.permutations` treats equal characters at different indices
   as distinct.
2. Join each permutation back into a string.
3. Keep it only if it equals its own reverse.
4. Track the smallest such string seen, comparing with plain `<`.
5. Return that minimum.

## Python Code

```python
from itertools import permutations


class SolutionBruteForce:
    def smallestPalindrome(self, s: str) -> str:
        best = None

        for arrangement in set(permutations(s)):
            candidate = "".join(arrangement)
            if candidate == candidate[::-1]:
                if best is None or candidate < best:
                    best = candidate

        return best
```

## Time Complexity

`itertools.permutations` on a string of length `n` yields exactly `n!` tuples regardless of
repeats. Building the set costs one hash of an `n`-length tuple per item, so `O(n! · n)` just
to enumerate. For each of the (at most `n!`) distinct survivors we do a join, a reverse and a
comparison, each `O(n)`. Total: **`O(n! · n)`**.

Concretely: `n = 10` is 3.6 million tuples (already a second or two); `n = 13` is 6.2 billion;
`n = 10^5` is not a number that fits in this universe.

## Space Complexity

**`O(n! · n)`** — the `set(permutations(s))` materialises every distinct ordering before the
loop starts. Even for `n = 12` that is hundreds of megabytes. A streaming version that keeps a
running minimum without the `set` would drop this to `O(n)`, but it would also revisit
identical arrangements over and over, so the time stays factorial either way.

## Why This Approach Is Too Slow / Not Ideal

The concrete waste is easy to name and it has two layers.

**Layer one: almost everything generated is immediately discarded.** For `"daccad"` there are
`720` permutations but only `90` distinct ones, and of those only `6` are palindromes. We pay
to build and hash every ordering of the *whole* string, then reject roughly all of them at the
palindrome test.

**Layer two: even among the survivors, the second half carries no information.** Every
palindrome we generate is `half + middle + reverse(half)`. The back half is a deterministic
function of the front half, so half of every string we build, hash, join and compare is
redundant. We are searching a space of size `n!` to pick from a set of candidates that is
really parameterised by just the `⌊n/2⌋`-character half — and, as section 6 shows, even that
half's *contents* are already decided.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Three distinct kinds of redundancy, and it pays to separate them because each one is removed
by a different observation.

1. **Re-deriving the mirror.** Every candidate string is built by laying down `n` characters,
   but the last `⌊n/2⌋` of them are forced by the first `⌊n/2⌋`. Half of all the work in
   generating, joining and comparing is spent re-deriving something we already knew.
2. **Testing arrangements that cannot possibly be palindromes.** The palindrome check happens
   *after* generation. Out of `n!` orderings, only a vanishing fraction survive. We are using
   generate-and-test where the constraint could have been baked into the generator.
3. **Comparing candidates whose relative order is already determined.** Suppose two surviving
   palindromes have halves `"acd"` and `"adc"`. We build both full six-character strings and
   compare all six characters, when the answer was settled at index 1.

## What information do I wish I had?

> "I wish I could write down the answer's characters one position at a time, from the front,
> and always know which character has to go there — without ever comparing two whole
> candidates."

That wish forces two sub-questions:

**(a) Which characters am I even allowed to put in the first half?** This is the question that
cracks the problem. Take any palindromic rearrangement `t` of `s`. Pair up its positions:
`(0, n-1), (1, n-2), …`. Each pair holds two copies of one letter. If `n` is odd, one lone
character sits in the middle. So for every letter `c`:

```
count_s(c)  =  2 * (copies of c in the first half)  +  (1 if c is the middle character else 0)
```

Because `s` is a palindrome, **at most one letter has an odd count**, and that letter must be
the middle one (if `n` is odd there is exactly one such letter; if `n` is even there is none).
Solving the equation:

```
copies of c in the first half  =  count_s(c) // 2      (for every letter c)
middle character               =  the unique odd-count letter, or nothing
```

The half's multiset is **completely forced**. It is not a choice. This is why the seductive
greedy "take the `n // 2` smallest characters" is wrong: it lets an odd-count letter into the
half, and then there is no partner left to mirror it with. Test it on `"bbabb"` — it proposes
the half `"ab"`, which would need two `a`s.

**(b) Given a fixed multiset, what is its smallest arrangement?** Sorted ascending. If any
arrangement has a larger character before a smaller one, swapping those two positions
produces a strictly smaller string, so no unsorted arrangement can be minimal.

Put (a) and (b) together and there is nothing left to search. The answer is
`sorted(half) + middle + reverse(sorted(half))`, computed directly.

## What data structure or technique provides that?

A **26-slot counting array** — a counting sort with the alphabet as the buckets.

- One pass over `s` fills `counts[0..25]`.
- Walking `counts` from index 0 to 25 visits letters in ascending alphabetical order, which
  *is* the sort. We never call a comparison sort at all.
- Emitting `counts[i] // 2` copies of letter `i` at each step builds the sorted half in one
  sweep.
- Noting the single index where `counts[i]` is odd gives the middle character.

The alphabet bound is what makes this legal. With 26 letters the "sort" is a 26-iteration
loop; a general comparison sort of `n` characters would cost `O(n log n)` (that variant is
section 21, and it is what you would fall back to for an arbitrary alphabet).

Use a list of string pieces plus one `"".join`, not repeated `+=` on a string. Appending to an
immutable string in a loop can degrade to quadratic copying; `join` allocates once.

## What complexity does that remove?

It removes the entire search. Instead of enumerating `n!` candidates and comparing them, we
compute the unique optimum:

- **Time: `O(n! · n)` → `O(n + 26)` = `O(n)`.** One counting pass over `s`, a 26-step emit
  loop, one join, one reverse.
- **Space: `O(n! · n)` → `O(n)`,** and the `O(n)` is the output string itself plus the
  half we build to make it; the genuinely auxiliary state is the 26 counters, i.e. `O(1)`.

The conceptual move worth naming out loud is the one that generalises: **when a constraint
forces most of the structure, stop searching the output space and start solving for it.**
Here the palindrome constraint plus the fixed multiset pinned down *everything except an
ordering*, and orderings of a fixed multiset have a closed-form minimum.

---

# 7. Optimal Approach

## Core Idea

Count the letters. For each letter in alphabetical order, put `count // 2` copies of it into
the first half — that quantity is forced, and visiting letters in alphabetical order makes the
half sorted, hence minimal. Remember the one letter (if any) with an odd count; it is the
middle character. Emit `half + middle + reverse(half)`.

## Why This Works

Three facts chain together:

1. **Every palindromic rearrangement has the same first-half multiset,** namely `count(c) // 2`
   copies of each letter `c`, and the same middle character. So all candidates differ *only*
   in the order of the half.
2. **A palindrome is fully determined by its first half plus its middle character.** So
   choosing the half chooses the whole string.
3. **Two candidates compare exactly as their halves compare.** They have equal length and
   agree on nothing beyond the half unless the halves are identical, in which case the whole
   strings are identical. So minimising the half minimises the answer, and the minimum
   arrangement of a fixed multiset is the sorted one.

## Invariant

**After processing letters `a` through the letter at index `k`, `first_half` holds exactly
`counts[i] // 2` copies of every letter `i <= k`, laid down in non-decreasing alphabetical
order, and `middle` holds the odd-count letter among `a..k` if one has been seen.**

Two consequences fall directly out of it:

- When the loop ends at `k = 25`, `first_half` is the sorted arrangement of the forced
  multiset — sorted because we appended in alphabet order and never inserted backwards.
- `middle` is assigned at most once over the whole loop, because `s` is a palindrome and
  therefore has at most one odd letter count. If `n` is even it is never assigned and stays
  `""`, which concatenates harmlessly.

---

# 8. Step-by-Step Optimal Algorithm

1. Create `counts`, a list of 26 zeros indexed by `ord(letter) - ord('a')`.
2. Walk `s` once, incrementing `counts[ord(character) - ord('a')]` for each character.
3. Create an empty list `half_pieces` (string fragments, joined at the end) and set
   `middle = ""`.
4. For `index` from `0` to `25`:
   1. Let `letter = chr(ord('a') + index)`.
   2. Append `letter * (counts[index] // 2)` to `half_pieces`. When the count is `0` or `1`
      this appends the empty string, which is fine and keeps the loop branch-free.
   3. If `counts[index]` is odd, set `middle = letter`. Because `s` is a palindrome this
      fires at most once across the whole loop.
5. Let `first_half = "".join(half_pieces)`.
6. Return `first_half + middle + first_half[::-1]`.

The two details that matter: **`counts[index] // 2`, not "the `n // 2` smallest characters"**,
and **walking indices `0 … 25` in ascending order**, which is what makes the half sorted
without ever calling `sort`.

---

# 9. Optimal Python Solution

```python
class Solution:
    def smallestPalindrome(self, s: str) -> str:
        counts = [0] * 26
        for character in s:
            counts[ord(character) - ord("a")] += 1

        half_pieces = []
        middle = ""
        for index in range(26):
            letter = chr(ord("a") + index)
            half_pieces.append(letter * (counts[index] // 2))
            if counts[index] % 2 == 1:
                middle = letter          # s is a palindrome, so this fires at most once

        first_half = "".join(half_pieces)
        return first_half + middle + first_half[::-1]
```

---

# 10. Optimal Complexity

## Time Complexity

**`O(n)`**, where `n = len(s)`. Derived piece by piece:

- The counting pass touches each of the `n` characters exactly once and does one `ord`, one
  subtraction and one increment per character: `Θ(n)`.
- The emit loop runs exactly `26` times regardless of `n`. Each iteration builds a string of
  `counts[index] // 2` characters, and those lengths sum to `⌊n/2⌋` across the whole loop, so
  the total character-writing work here is `Θ(n)` — not `Θ(26 · n)`.
- `"".join` concatenates fragments totalling `⌊n/2⌋` characters: `Θ(n)`.
- `first_half[::-1]` copies `⌊n/2⌋` characters: `Θ(n)`.
- The final `+` concatenation writes `n` characters: `Θ(n)`.

Sum: `Θ(n) + Θ(26) = O(n)`. Note there is **no sort** — the alphabet loop replaces it. The
`O(n log n)` alternative in section 21 sorts all `n` characters and is measurably slower at
`n = 10^5`, though both are fast enough to pass.

## Space Complexity

**`O(n)` total, `O(1)` auxiliary beyond the output.** The `counts` array is 26 integers,
independent of `n`. The `half_pieces` list holds at most 26 fragments totalling `⌊n/2⌋`
characters, and `first_half` is another `⌊n/2⌋`; both are scaffolding for the `n`-character
answer we are required to return, so counting them as `O(n)` is honest, but nothing here
scales worse than the mandatory output.

---

# 11. Why Is This Optimal?

Yes, up to constant factors, and the lower bound is defensible in two independent ways.

**Reading:** an algorithm that never looks at position `k` of `s` cannot know `counts` exactly.
An adversary could change `s[k]` (and its mirror `s[n-1-k]`) from `'b'` to `'c'`, keeping the
input a palindrome, and the correct answer would change — but the algorithm's output would
not. So every character must be read: **`Ω(n)`**.

**Writing:** the required output has length `n`, so `Ω(n)` characters must be emitted no
matter how clever the method.

Our algorithm is `O(n)`, so it is optimal in time. Space is also optimal in the sense that the
`n`-character output is mandatory and the extra state is a fixed 26 counters.

The only genuinely different tradeoff available is the comparison-sort version (section 21):
same answer, `O(n log n)` time, no dependence on the alphabet being 26 letters. That is the
price you pay for generality, not a better bound.

---

# 12. Correctness Reasoning

Let `n = len(s)`, let `count(c)` be the number of occurrences of letter `c` in `s`, and let
`P` be the set of all palindromic rearrangements of `s`. `P` is non-empty because `s` itself
is a palindrome and a rearrangement of itself.

**Lemma 1 (a palindrome is its half plus its middle).**
A string `t` of length `n` is a palindrome exactly when `t[i] == t[n-1-i]` for all `i`. So `t`
is determined by `t[0 .. ⌊n/2⌋ - 1]` together with `t[n//2]` when `n` is odd: the remaining
positions are copies. Write `half(t) = t[0 .. ⌊n/2⌋ - 1]` and `mid(t) = t[n//2]` (or the empty
string when `n` is even).

**Lemma 2 (the half's multiset is forced).**
Take any `t` in `P`. Counting occurrences of a letter `c` in `t` by pairing `i` with `n-1-i`:

```
count(c) = 2 * (occurrences of c in half(t)) + (1 if mid(t) == c else 0)
```

Because `s` is a palindrome, the same identity applied to `s` shows at most one letter has an
odd `count`: exactly one when `n` is odd, none when `n` is even. Call that letter `m` when it
exists.

- If `n` is even, `mid(t)` is empty, so `count(c) = 2 · occ(c)` for every `c`, giving
  `occ(c) = count(c) / 2 = count(c) // 2`.
- If `n` is odd, `mid(t)` must be a letter whose count is odd — otherwise the parity of the
  equation fails — so `mid(t) = m`. Then `occ(m) = (count(m) - 1) / 2 = count(m) // 2`, and
  for every other letter `occ(c) = count(c) / 2 = count(c) // 2`.

Either way: **every `t` in `P` has exactly `count(c) // 2` copies of each letter `c` in its
half, and `mid(t)` is `m` (or empty).** The half's multiset and the middle character are the
same for all members of `P`.

**Lemma 3 (ordering the whole string reduces to ordering the half).**
Let `t, u` be in `P` with `half(t) != half(u)`. By Lemma 2 they have the same length and the
same middle character, so the first index where `t` and `u` differ lies inside
`[0, ⌊n/2⌋ - 1]` — precisely the first index where `half(t)` and `half(u)` differ. Therefore
`t < u` if and only if `half(t) < half(u)`. And if `half(t) == half(u)` then by Lemma 1
`t == u`. So minimising over `P` is exactly minimising `half` over the (fixed) multiset.

**Lemma 4 (sorted is the unique minimum arrangement of a fixed multiset).**
Let `h` be any arrangement of the forced multiset that is not sorted ascending. Then there is
an index `i` with `h[i] > h[i+1]`. Swapping those two characters yields `h'` with the same
multiset, identical to `h` on `[0, i-1]`, and `h'[i] = h[i+1] < h[i]`, so `h' < h`. Hence `h`
is not minimal. The sorted arrangement admits no such swap, and any two sorted arrangements of
the same multiset are equal, so it is the unique minimum.

**The algorithm produces exactly that string.**
The counting pass computes `count(c)` correctly for every letter (each character contributes
one increment to its own bucket). The emit loop visits indices `0 … 25`, i.e. letters in
strictly ascending order, appending `count // 2` copies of each — so `first_half` contains
exactly the multiset of Lemma 2, in non-decreasing order, which by Lemma 4 is the minimum.
`middle` is set on the unique odd-count index, matching `m` from Lemma 2 (and stays `""` when
`n` is even, since no count is odd). The returned string is
`first_half + middle + first_half[::-1]`, which is a palindrome by construction (position `i`
and position `n-1-i` are the same character for every `i`) and uses exactly
`2 · (count(c) // 2) + [c == m]` copies of each letter `c`, which equals `count(c)`. So the
output is in `P`, and by Lemmas 3 and 4 it is the minimum of `P`.

**Termination.** Both loops are bounded `for` loops (`n` iterations and `26` iterations) with
no back-jumps.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Minimum input, `n = 1` | `s = "z"` → `"z"` | Indexing `s[n//2]` on an empty half, or slicing off the end | `first_half` is `""`, `middle = "z"`, `""[::-1]` is `""`, so the result is `"z"` |
| Odd-count letter is the **smallest** letter present | `s = "bbabb"` → `"bbabb"` | Taking the `n // 2` smallest characters as the half proposes `"ab"`, needing a second `a` that does not exist | The half is built from `counts[c] // 2`, so `a` contributes `1 // 2 = 0` copies and only `b` enters the half |
| Odd-count letter is the **largest** letter present | `s = "aazaa"` → `"aazaa"` | Assuming the middle character is whatever is left over after filling the half greedily | `middle` is set from the parity test, independent of where the letter sits in the alphabet |
| Even length, no middle at all | `s = "daccad"` → `"acddca"` | Emitting a stray middle character and returning a string of length `n + 1` | No count is odd, so `middle` stays `""` and concatenating it is a no-op |
| Every character identical | `s = "aaaa"` / `"bbbbb"` | Off-by-one in `count // 2` producing `"aaa"` or `"aaaaa"` | `4 // 2 = 2` gives `"aa" + "" + "aa"`; `5 // 2 = 2` gives `"bb" + "b" + "bb"` |
| Input is already the answer | `s = "abcba"` → `"abcba"` | Code that assumes it must change something, or compares against `s` and returns early incorrectly | The construction is unconditional; it just rebuilds the same string |
| Input is the *largest* palindromic rearrangement | `s = "bacab"` → `"abcba"` | Emitting the alphabet loop in descending order, or reversing the wrong half | The loop runs `0 … 25` ascending and the mirror is `first_half[::-1]` |
| Maximum size | `n = 10^5`, all 26 letters | `result += letter` inside a loop copying the whole string each time (quadratic) | Fragments are collected in a list and joined once; the counting loop is `O(n)`, the emit loop is 26 iterations |

---

# 14. Dry Run the Optimal Solution

### Official example: `s = "babab"`

Counting pass gives `counts['a'] = 2`, `counts['b'] = 3`, everything else `0`. `n = 5`, so the
half has length `2` and there is one middle character.

| index | letter | counts | `// 2` | appended | odd? | `first_half` so far | `middle` |
| ----: | ------ | -----: | -----: | -------- | ---- | ------------------- | -------- |
| 0 | a | 2 | 1 | `"a"` | no | `"a"` | `""` |
| 1 | b | 3 | 1 | `"b"` | **yes** | `"ab"` | `"b"` |
| 2 | c | 0 | 0 | `""` | no | `"ab"` | `"b"` |
| … | … | 0 | 0 | `""` | no | `"ab"` | `"b"` |
| 25 | z | 0 | 0 | `""` | no | `"ab"` | `"b"` |

Result: `"ab" + "b" + "ba"` = **`"abbba"`** ✓ (matches the official output).

Note that `b` contributed to *both* the half and the middle — `3 // 2 = 1` copy in the half
and the leftover single copy in the centre. That is the case people get wrong.

### The trap case: `s = "bbabb"`

`counts['a'] = 1`, `counts['b'] = 4`.

| index | letter | counts | `// 2` | appended | odd? | `first_half` so far | `middle` |
| ----: | ------ | -----: | -----: | -------- | ---- | ------------------- | -------- |
| 0 | a | 1 | **0** | `""` | **yes** | `""` | `"a"` |
| 1 | b | 4 | 2 | `"bb"` | no | `"bb"` | `"a"` |
| 2–25 | c…z | 0 | 0 | `""` | no | `"bb"` | `"a"` |

Result: `"bb" + "a" + "bb"` = **`"bbabb"`** — the input unchanged.

The naive "take the two smallest characters" rule would have produced the half `"ab"` and then
had no second `a` to mirror. Index 0 is where the two approaches diverge: `1 // 2 = 0`.

---

# 15. How I Would Explain This While Coding

> "The brute force is every permutation filtered down to the palindromes, which is factorial,
> so that's only a correctness oracle. To beat it I want to stop searching and just build the
> answer. A palindrome pairs position `i` with position `n-1-i`, so it's really a half plus
> maybe a middle character. And here's the key bit: because I have to reuse exactly the letters
> of `s`, each pair eats two copies of the same letter, so the half must contain exactly
> `count(c) // 2` copies of every letter `c`. That's forced — I don't get to choose *which*
> letters go in the half, only what order they go in. The leftover odd letter, and there's at
> most one because the input is a palindrome, is the middle character.
>
> So the whole problem is: given a fixed multiset, what's its smallest arrangement? Sorted
> ascending. And since the alphabet is 26 letters I don't even need a sort — I count into an
> array of 26 and then walk indices 0 to 25, which visits the letters in order. That gives me
> the sorted half in one sweep. Then I return half plus middle plus the reversed half. One
> pass to count, 26 iterations to emit, so linear time and constant extra space beyond the
> output."

---

# 16. How I Should Code It in an Interview

1. Allocate `counts = [0] * 26` and say out loud that the fixed alphabet is what buys you the
   linear time.
2. Count with one `for character in s` loop. Do not call `Counter` and then also `sorted` —
   you would be paying twice for the same ordering.
3. Build the half into a **list of fragments**, then `"".join` once at the end.
4. Loop `for index in range(26)` — ascending, deliberately, because that ascending order *is*
   the sort.
5. Append `letter * (counts[index] // 2)`. Say "integer division" out loud; it is the whole
   trick.
6. Set `middle = letter` when `counts[index] % 2 == 1`, and mention that the palindrome
   guarantee means this fires at most once.
7. Return `first_half + middle + first_half[::-1]`.

Order-of-operations and reasoning traps to state explicitly:

> **Take `counts[c] // 2` of every letter — not the `n // 2` smallest characters.** These
> differ exactly when the odd-count letter is not the alphabetically largest one present. On
> `"bbabb"` the second rule proposes the half `"ab"` and then has no partner for the `a`.
> This is the single most likely wrong answer in this problem.

> **Divide before you sort, not after.** Some candidates build `sorted(s)`, slice off the
> first `n // 2` characters, and mirror. That is the same bug wearing different clothes.

> **The middle is a single character or the empty string, never a list.** The palindrome
> guarantee caps odd counts at one. If the interviewer removes that guarantee (see section 20),
> you must then *check* that at most one count is odd and return `""` otherwise — not silently
> keep the last odd letter you saw, which is what this code would do.

> **Do not build the result with `+=` in a loop.** Strings are immutable; repeated
> concatenation can copy the accumulated prefix every iteration and turn a linear algorithm
> quadratic. Collect fragments, join once.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
s = "daccad"
Expected: "acddca"
The even-length happy path. Catches emitting a spurious middle character (which would
return a 7-character string) and catches reversing the wrong piece.
```

```text
s = "babab"
Expected: "abbba"
Odd length where the middle letter ALSO contributes to the half (b has count 3: one copy
in the half, one in the middle). Catches code that excludes the odd letter from the half
entirely, which would return "aabaa" — wrong multiset.
```

```text
s = "bbabb"
Expected: "bbabb"
The trap case. If you build the half from the n // 2 smallest characters you get "ab" and
produce "ababa", which is not a rearrangement of the input at all.
```

```text
s = "z"
Expected: "z"
Minimum input. Catches slicing or indexing that assumes a non-empty half, and catches a
loop that never assigns the middle character.
```

```text
s = "aaaa"
Expected: "aaaa"
All characters identical, even length. Catches an off-by-one in count // 2 that emits
three or five a's, and confirms the empty middle concatenates cleanly.
```

```text
s = "zyxwvutsrqponmlkjihgfedcba" + "abcdefghijklmnopqrstuvwxyz"
Expected: "abcdefghijklmnopqrstuvwxyz" + "zyxwvutsrqponmlkjihgfedcba"
All 26 letters, twice each, handed over in the worst possible order. Catches iterating
the alphabet descending and catches any dependence on the input's own ordering.
```

---

# 18. Common Interview Mistakes

- **Building the half from the `n // 2` smallest characters** (`sorted(s)[:n//2]`) instead of
  `count(c) // 2` copies of each letter. Produces a string that is not a rearrangement of the
  input whenever the odd-count letter is not the largest letter present. This is the mistake
  the problem is designed to catch.
- **Just returning `"".join(sorted(s))`.** Smallest, yes; palindrome, almost never.
- **Excluding the odd-count letter from the half altogether.** For `"babab"` (`b` count 3) that
  gives the half `"a"` and the answer `"abbba"`… only if you *also* dump the two leftover `b`s
  somewhere. Candidates who take this route usually end up with `"aabaa"`, which silently
  changes the letter counts.
- **Assuming the middle character is whatever is left over at the end**, rather than reading it
  off the parity of the counts. It works by accident on `"babab"` and fails on `"aazaa"`.
- **Reversing the half twice, or reversing the whole result.** `first_half + middle +
  first_half[::-1]` — reverse the half, not the concatenation.
- **Iterating `counts` in descending order** because "smallest" got mentally attached to the
  largest bucket. This returns the *largest* palindromic rearrangement.
- **Concatenating with `+=` in the emit loop** and then claiming `O(n)`. If you claim linear
  time, every operation in the loop has to be linear-in-what-it-writes.
- **Adding a palindrome check on the input.** The statement guarantees it; spending code on
  the guarantee signals you did not read the constraints. Mentioning that the guarantee is
  what caps odd counts at one, on the other hand, signals that you did.

---

# 19. Pattern Recognition

## Main Pattern

**Counting sort over a bounded alphabet, plus greedy construction from a multiset the
constraints have already forced.**

## What clues should make me think of it?

- The output is required to have a **structural symmetry** (palindrome, mirrored, balanced)
  that ties positions together in pairs. That instantly halves the number of free choices and
  usually forces the multiset of each half.
- The words **"rearrangement" / "permutation" / "reorder"** — the multiset is an invariant, so
  anything you derive from the counts is true of *every* candidate, not just yours.
- **"Lexicographically smallest"** over a *fixed* collection of items. That is never a search:
  it is "sort ascending", possibly with a structural constraint on which items may go where.
- A **small fixed alphabet** (26 letters, 10 digits, 128 ASCII). Counting into an array and
  walking it in order replaces a comparison sort and drops `O(n log n)` to `O(n + Σ)`.

## When should I NOT use this pattern?

- When the alphabet is **large or unbounded** (arbitrary Unicode, 64-bit integers). The
  counting array becomes impractical; fall back to `sorted` at `O(n log n)`, which is section 21.
- When you need the **`k`-th smallest** rather than the smallest. Then the answer is not a
  single greedy construction — you have to count how many completions each prefix admits,
  using multinomial coefficients, and descend. That is precisely the sequel,
  *Smallest Palindromic Rearrangement II*.
- When characters may **not** be freely permuted (fixed positions, adjacency rules,
  "at most `k` swaps"). Then the multiset is no longer the only thing that matters and this
  reduces to a genuine optimisation problem — usually greedy-with-a-BIT or DP.

## Related pattern

**Greedy construction of a lexicographically smallest string under a constraint** is the
family: *Reorganize String* (problem 41 in this list) has the same "count letters, then emit
in a forced pattern" shape, but its constraint is "no two adjacent equal" instead of
"palindromic", which turns the emit step into a max-heap instead of an alphabet sweep. The
common skeleton is: count → prove what the counts force → emit greedily in the order the
objective demands.

---

# 20. Interview Follow-Ups

**"What if `s` is not guaranteed to be a palindrome?"**
Then a palindromic rearrangement exists if and only if **at most one letter has an odd count**
(one pair per two copies, at most one leftover for the centre). Add that check after counting —
count how many buckets are odd, and return `""` (or whatever sentinel is agreed) when it
exceeds one. Everything downstream is unchanged. This is the LeetCode problem
*Palindrome Permutation*, folded in as a guard.

**"Return the lexicographically largest instead."**
Walk the alphabet indices `25 … 0` instead of `0 … 25`. The multiset of the half is still
forced by Lemma 2 — only the ordering objective flips — so the sorted-descending half is the
maximum by the same exchange argument.

**"Return the `k`-th smallest palindromic rearrangement."**
This is *Smallest Palindromic Rearrangement II* and it is genuinely harder. Build the half
position by position: at each position try letters in ascending order, and for each candidate
compute how many distinct arrangements of the *remaining* half-multiset exist — the multinomial
`(remaining)! / ∏ (count_c)!`. If that count is `< k`, subtract it and move to the next letter;
otherwise fix this letter and recurse. The counts overflow fast, so cap them at `k` while
multiplying. Complexity is `O(len(half) · 26 · 26)`-ish with big-integer care.

**"What if the alphabet were arbitrary Unicode?"**
Use a `Counter` and `sorted(counts)` over the distinct characters present: `O(n + d log d)`
where `d` is the number of distinct characters. Or just sort the whole string — section 21.

**"Can you do it without extra space, mutating a character array in place?"**
In a language with mutable strings: counting-sort the array in place to get all characters in
ascending order, then rotate the odd-count character to the centre and mirror the second half.
The counting array is 26 slots, so it is `O(1)` auxiliary. In Python, strings are immutable, so
the returned string is unavoidable.

**"How would you test this without a reference implementation?"**
Property tests: the answer must be a palindrome, must be a permutation of `s` (compare
`Counter`s), and must be `<=` `s` itself — because `s` is already a valid palindromic
rearrangement, so the true minimum can never exceed it. Those three properties together are
strong enough to catch every bug listed in section 18.

---

# 21. Alternative Optimal Approach

**Sort the whole string, then peel run lengths.**

Instead of counting into 26 buckets, call `sorted(s)`, which groups equal characters into
contiguous runs in ascending order. Walk the runs: each run of length `L` for character `c`
contributes `L // 2` copies to the half and, if `L` is odd, becomes the middle character.

```python
class SolutionSortAll:
    def smallestPalindrome(self, s: str) -> str:
        letters = sorted(s)
        n = len(letters)

        first_half = []
        middle = ""
        index = 0
        while index < n:
            run_end = index
            while run_end < n and letters[run_end] == letters[index]:
                run_end += 1
            run_length = run_end - index
            first_half.append(letters[index] * (run_length // 2))
            if run_length % 2 == 1:
                middle = letters[index]
            index = run_end

        half = "".join(first_half)
        return half + middle + half[::-1]
```

- Time: **`O(n log n)`**, dominated by the sort; the run-scan itself is a single `O(n)` pass
  because `index` only ever advances to `run_end`.
- Space: **`O(n)`** for the sorted copy.

Why the counting version is the better primary answer: it is strictly faster
(`O(n)` vs `O(n log n)`), it needs `O(1)` auxiliary state instead of an `n`-character copy, and
it is no harder to write. Why this one is worth knowing anyway: it makes **no assumption about
the alphabet**. If the interviewer says "now it is arbitrary Unicode code points, or arbitrary
comparable tokens", this version needs zero changes while the 26-slot array has to become a
dictionary plus a sort of its keys.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Counting sort over 26 letters + greedy emit of a forced multiset
**Brute Force:** Enumerate every distinct permutation, keep the palindromes, take the minimum
**Brute Time:** `O(n! · n)` — `n!` orderings, `O(n)` to build and test each
**Bottleneck:** Searching `n!` candidates when the palindrome constraint already fixes almost
everything, and re-deriving the mirrored half of every candidate
**Key Insight:** In any palindromic rearrangement the first half must contain exactly
`count(c) // 2` copies of every letter `c` — the contents are forced, only the *order* is free,
and the smallest order is sorted ascending
**Optimal Algorithm:** Count into 26 buckets; walk indices `0 … 25` appending
`letter * (count // 2)`; record the single odd-count letter as the middle; return
`half + middle + half[::-1]`
**Optimal Time:** `O(n)` — one counting pass plus a 26-step emit loop
**Optimal Space:** `O(n)` for the output, `O(1)` auxiliary (26 counters)
**Invariant:** After processing letters `a..k`, the half holds exactly `count(c) // 2` copies
of each `c <= k` in non-decreasing order, and `middle` is the odd-count letter seen so far
**Main Edge Case:** `"bbabb"` — the odd-count letter is the *smallest* letter present
**Main Coding Trap:** Use `count(c) // 2` per letter, **not** the `n // 2` smallest characters

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.py`, no
notebooks. Searching by problem title, by the LeetCode slug
(`smallest-palindromic-rearrangement-i`), by problem number (`3517`) and by normalised
filename turned up nothing to compare against.

If an implementation shows up later, three things decide whether it is right: (a) does it build
the half from `count(c) // 2` per letter rather than from the `n // 2` smallest characters —
run it on `"bbabb"` and check the output is still a rearrangement of the input; (b) does it
emit letters in ascending alphabet order, checked on `"bacab"` which must return `"abcba"`; and
(c) does it handle odd length by taking the middle character from the parity of the counts
rather than from whatever is left over, checked on `"aazaa"`.
