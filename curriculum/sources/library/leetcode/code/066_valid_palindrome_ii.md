# Valid Palindrome II

**Difficulty:** EASY
**LeetCode Link:** https://leetcode.com/problems/valid-palindrome-ii
**Topics:** Two Pointers, String, Greedy
**Main Pattern:** Two pointers with a single allowed exception (greedy branch at the first mismatch)
**CSV Position:** 66
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are given a string `s` of lowercase letters. We must return `True` if we can turn `s` into a
palindrome by **deleting at most one character**, and `False` otherwise.

The wording that controls the algorithm:

- **"at most one"** includes **zero**. A string that is already a palindrome is an immediate
  `True`; we are not obliged to spend the deletion. (Curiously, insisting on *exactly* one
  would give the same answers for every non-empty string — see section 20 — but do not rely on
  that in an interview; read the problem as written.)
- **Deletion, not replacement and not swapping.** Removing index `p` closes the gap: the
  characters keep their relative order and the string gets one shorter. So the surviving
  characters form a *subsequence* of `s`, not a rearrangement.
- We return a **boolean**. We never have to produce the resulting string or say which index we
  deleted, which means we never need to build a new string at all.
- Only lowercase English letters — no case folding and no "skip the punctuation" rule. That is
  *Valid Palindrome I*; this problem is deliberately stripped of that noise so the deletion is
  the only thing to think about.

Constraints: `1 <= len(s) <= 10^5`.

What makes it more than a warm-up: the naive reading is "try deleting each of the `n`
characters", which is quadratic and dies at `n = 10^5`. The real content of the problem is
proving that there are only **two** deletions worth trying in the entire string, and that you
can find both of them in one linear sweep. The proof is short but it is the whole exercise —
an interviewer asking this Easy problem is testing whether you can *justify* the greedy, not
whether you can type two pointers.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate, and pin down "at most one" versus "exactly one" immediately.
2. Confirm what "delete" means — remove the character, close the gap, order preserved.
3. Trace one tiny example where the deletion is needed on the *left* and one where it is
   needed on the *right*, so it is clear you are not going to write a one-sided greedy.
4. Name the O(n²) baseline, then say the sentence that actually matters: "most of those `n`
   deletion candidates are obviously useless, and I think I can prove only two can ever help."

Something you could actually say:

> "So I check whether `s` is a palindrome, but I get one free deletion — and 'at most one'
> means an already-palindromic string is still `True`. Deleting means dropping a character and
> closing the gap, so what's left is a subsequence.
> The brute force is: try deleting each of the `n` positions and test each result — O(n²),
> which is 10¹⁰ operations at the maximum size, so it's only a starting point.
> The thing I want to exploit is that a palindrome check from both ends matches pairs one at a
> time, and everything it matches before the first disagreement is forced — those pairs are
> fine no matter what I do later. So the interesting moment is the *first* mismatch, and my
> claim is that if a single deletion can rescue the string, it has to be one of those two
> mismatched characters. Let me check both branches and I think that's linear."

---

# 3. Clarifying Questions

- Does "at most one" include deleting nothing — i.e. is an already-valid palindrome `True`?
- Is the alphabet really just lowercase letters, or do I need the *Valid Palindrome I*
  treatment: case folding and skipping non-alphanumerics?
- Should I return just a boolean, or also which index I deleted? (Reporting the index is a
  common follow-up and it changes nothing structurally.)
- Is the empty string possible? (Constraints say no; it would be `True` anyway.)
- Would you ever generalise this to *k* deletions? (Worth asking because the answer changes the
  algorithm family completely — see section 19.)

Do **not** ask whether the string is a palindrome already, or whether deleting a character
shifts the rest — those are the problem, not ambiguities in it.

**Which constraints decide the algorithm.** `n` up to `10^5` is the whole story. Trying every
deletion is `n` palindrome checks at O(n) each — about `10^{10}` character comparisons, which
is hopeless. It also rules out the general dynamic-programming answer (longest palindromic
subsequence is O(n²) time and O(n²) or O(n) space) even though that DP *would* solve this
problem correctly — `n - LPS(s) <= 1`. So we need something linear, and the only structural
gift available is that the deletion budget is **exactly 1**: a budget that small means at most
one decision point in the whole scan, which is what makes O(n) reachable.

---

# 4. What Should I Notice?

### "Palindrome" is a statement about *pairs*, so start from the two ends

`t` is a palindrome iff `t[i] == t[len(t)-1-i]` for every `i`. That is a set of independent
pairwise constraints, and the natural way to check them is two pointers walking inward. This
matters more than it looks: it means a palindrome check has a well-defined **first point of
failure**, and everything before that point is confirmed-good. Any algorithm that starts from
the middle, or that scans left to right only, throws that structure away.

### A budget of exactly one deletion means at most one branch point

If the scan matches pairs happily until index pair `(l, r)` and then disagrees, we must spend
the deletion *now* — there is no way to keep the budget for later, because the disagreement at
`(l, r)` will not fix itself. So the algorithm has a single decision, taken at a single known
place, with only two options. That is why this is linear and why the general "delete at most k"
version is not.

### The already-matched outer region cannot be where the deletion belongs

This is the observation to state out loud, because it is the one that needs a proof (section
12). Intuitively: those outer pairs already agree, and deleting one member of an agreeing pair
just breaks it and shifts everything — you would have to pay for the damage with a second
deletion you do not have. The formal version is the peeling lemma in section 12.

### "Return true/false", not "return the string"

We never construct anything. Combined with the two-pointer structure, this points at an
index-based helper (`is_palindrome(left, right)`) rather than slicing — which is what keeps the
space at O(1) instead of O(n).

### `n` up to 10^5, and the answer depends on every character

There is no way to decide without reading essentially the whole string (an unread character
could break any pairing), so the target is a small constant number of linear passes. Two
pointers give you exactly that.

---

# 5. Brute-Force Approach

## Intuition

Take "delete at most one character" literally. First check whether `s` is already a palindrome
(the zero-deletion case). If not, generate all `n` strings obtained by deleting one character
and test each of them.

## Algorithm

1. If `s` equals its reverse, return `True` (zero deletions).
2. For `i` from `0` to `n - 1`:
3. &nbsp;&nbsp;Build `candidate = s[:i] + s[i+1:]`.
4. &nbsp;&nbsp;If `candidate` equals its reverse, return `True`.
5. Return `False`.

## Python Code

```python
class Solution:
    def validPalindrome(self, s: str) -> bool:
        if s == s[::-1]:
            return True

        for i in range(len(s)):
            candidate = s[:i] + s[i + 1:]
            if candidate == candidate[::-1]:
                return True

        return False
```

## Time Complexity

Step 1 is one reversal and one comparison, both O(n). The loop runs `n` times; each iteration
does two slices (O(n) total to copy), one reversal (O(n)) and one comparison (O(n)). So each
iteration is Θ(n) and the loop is Θ(n²) — **O(n²)**. The constant is not small either: four
linear traversals per candidate. At `n = 10^5` that is on the order of `4 × 10^{10}` character
operations. Even with the reversal and comparison running in C inside CPython, this is
minutes-to-hours, not seconds.

## Space Complexity

**O(n)**. Each iteration allocates a fresh `candidate` string of length `n - 1` plus its
reversal. They are garbage-collected between iterations, so the *peak* is O(n) rather than
O(n²), but it is still linear extra memory where the optimal needs none.

## Why This Approach Is Too Slow / Not Ideal

Two distinct wastes, and naming both is what leads to the optimal solution:

1. **We try `n` deletion positions when at most two can possibly matter.** For
   `s = "aaaaabaaaaa" + "c"`, deleting index 0, or index 1, or index 2 … almost all of those
   candidates fail for the same reason, and we discover the reason from scratch every time.

2. **Every candidate check re-verifies the same confirmed-good outer region.** All `n`
   candidates agree with `s` on the untouched parts, so every check re-walks the pairs
   `(0, n-1), (1, n-2), …` that the very first check already matched. If the first mismatch is
   deep inside the string — say at depth 40 000 — then all `n` candidate checks re-confirm
   those same 40 000 pairs, for `n × 40000` comparisons that establish nothing new.

The second waste tells us to *find the mismatch once*; the first tells us to *only branch
there*.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Run the palindrome check on `s` itself and note where it first fails: pointers `l` and `r` with
`s[l] != s[r]` and every pair outside `(l, r)` already matched. Now look at what the brute
force does afterwards. For **every** candidate deletion at a position `p`, the resulting string
is still identical to `s` outside position `p`, so the palindrome test on that candidate begins
by re-checking the same outer pairs. That prefix of work — `l` pair comparisons — is repeated
`n` times and always produces the same verdict.

On top of that, the brute force explores `n` deletion positions. The overwhelming majority are
not merely wasteful, they are *provably* incapable of helping: deleting a character strictly
inside `(l, r)` leaves `s[l]` as the first character and `s[r]` as the last character of the
region that must become palindromic, and those two still disagree.

## What information do I wish I had?

> "I wish I could find the single place where the string stops being palindromic, and then know
> that only the two characters at that place are worth deleting — so I can test two candidates
> instead of `n`, and test each one without re-walking the part I already verified."

Notice the wish has two halves, and both are needed. Finding the mismatch quickly is easy —
that is just the two-pointer walk. The hard half is the *licence to ignore every other deletion
position*. That licence is a theorem, not a data structure, which is unusual and is exactly why
this problem is worth the time: the "optimisation" here is a proof, not a hash map.

## What data structure or technique provides that?

**Two pointers plus a proof.**

- Two pointers `left = 0`, `right = n - 1` moving inward locate the first mismatch in at most
  `n/2` steps, and they leave behind exactly the guarantee we want: everything outside
  `(left, right)` is a matched mirror pair.
- The proof (section 12) says: if any single deletion can make `s` a palindrome, then the
  deleted character is `s[left]` or `s[right]` for that first mismatch. Nothing else.
- Testing each candidate is then a palindrome check on a *sub-range* — `s[left+1 .. right]` or
  `s[left .. right-1]` — which we do with an **index-based helper**, not slicing, so no copying
  happens and the outer region is never re-examined.

The reason we do not need any auxiliary structure (no map, no stack, no DP table) is that the
palindrome condition is purely local and pairwise, and the budget is 1. If the budget were `k`,
the state "how much budget is left and where am I" would need memoising, and we would be
writing DP.

## What complexity does that remove?

- The `n` candidate deletions collapse to **2**.
- Each candidate check starts *inside* the already-matched region rather than at the string's
  ends, so no comparison is ever repeated across the two branches and the outer region is
  walked exactly once.
- The slicing disappears, taking the O(n) allocation with it.

Cost accounting for the optimal: the main sweep does at most `n/2` comparisons; the two helper
scans together do at most `n` more; the function returns immediately after the branch, so
nothing recurses. Total is bounded by `1.5n` comparisons: **O(n²) → O(n)** time, and
**O(n) → O(1)** space. Unlike most brute-force→optimal jumps, this one gives back space as
well as time, because the improvement came from deleting work rather than from caching it.

---

# 7. Optimal Approach

## Core Idea

Walk two pointers inward from both ends of `s`.

- While the characters agree, keep walking. These pairs are settled and never need to be looked
  at again.
- If the pointers meet or cross, `s` is already a palindrome: return `True` (zero deletions).
- At the first disagreement `s[left] != s[right]`, spend the single deletion here. There are
  exactly two ways to spend it: drop `s[left]`, leaving the range `s[left+1 .. right]`, or drop
  `s[right]`, leaving `s[left .. right-1]`. Return `True` if **either** of those ranges is a
  palindrome. No budget remains, so those two sub-checks are plain palindrome tests with no
  further branching.

## Why This Works

The two-pointer walk maintains a mirror guarantee about everything it has passed, which lets us
"peel" the outer layers away and reduce the question to the untouched middle. Inside that
middle, the two end characters disagree, and a single deletion that leaves both of them in
place cannot fix a disagreement between the first and last character of what remains. So the
deletion must remove one of those two, and testing both covers every possibility. Section 12
turns both of those sentences into an actual proof.

## Invariant

**At the top of the main `while` loop:**

1. `left + right == n - 1` — the pointers move in lockstep, so they are always mirror
   positions of each other.
2. For every `i < left`, `s[i] == s[n - 1 - i]`. Equivalently, `s[0 .. left-1]` is exactly the
   reverse of `s[right+1 .. n-1]`.
3. No deletion has been spent yet.

So at all times `s = A + M + reverse(A)` where `A = s[0 .. left-1]` and `M = s[left .. right]`.
That decomposition is what the correctness proof consumes.

**Inside the helper `is_palindrome(left, right)`:** for every already-consumed offset `d`,
`s[left0 + d] == s[right0 - d]`; the helper never spends a deletion, so a single mismatch there
is fatal for that branch.

---

# 8. Step-by-Step Optimal Algorithm

1. Write a helper `is_palindrome(left, right)` that takes **indices**, not a substring, and
   returns whether `s[left .. right]` (inclusive) reads the same both ways. It walks
   `left` up and `right` down while `left < right`, returning `False` on the first mismatch and
   `True` if the pointers meet or cross.
2. In the main routine set `left = 0` and `right = len(s) - 1`.
3. While `left < right`:
4. &nbsp;&nbsp;If `s[left] == s[right]`, advance: `left += 1`, `right -= 1`, and continue.
5. &nbsp;&nbsp;Otherwise this is the first mismatch. Return
   `is_palindrome(left + 1, right) or is_palindrome(left, right - 1)`.
   The `or` short-circuits, so the second check runs only when the first fails.
6. If the loop finishes, `s` is a palindrome already. Return `True`.

Two details that are easy to get wrong: step 5 **returns** — it does not continue the loop with
a flag — and step 6 returns `True`, not `False`.

---

# 9. Optimal Python Solution

```python
class Solution:
    def validPalindrome(self, s: str) -> bool:
        def is_palindrome(left: int, right: int) -> bool:
            """Is s[left..right] (inclusive) a palindrome?"""
            while left < right:
                if s[left] != s[right]:
                    return False
                left += 1
                right -= 1
            return True

        left, right = 0, len(s) - 1
        while left < right:
            if s[left] != s[right]:
                # First mismatch. The one deletion we are allowed must remove
                # s[left] or s[right] - no other position can help.
                return is_palindrome(left + 1, right) or is_palindrome(left, right - 1)
            left += 1
            right -= 1

        return True
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n).** Account for it in two parts.

The main loop moves `left` up by one and `right` down by one on every iteration that does not
return, so the gap `right - left` shrinks by 2 each time and the loop runs at most
`⌈n/2⌉` times, each iteration doing one character comparison — at most `n/2` comparisons.

When the mismatch fires we call the helper at most twice. The first call scans
`s[left+1 .. right]`, whose length is at most `n`; the second scans `s[left .. right-1]`,
also at most `n`. Each helper call does at most half its range in comparisons, so the two calls
cost at most `n/2 + n/2 = n` comparisons together. Critically, the helper **cannot trigger
another branch** — it has no deletion budget — and the main routine returns immediately
afterwards, so there is no recursion and no multiplicative blow-up.

Total: at most about `1.5n` character comparisons, i.e. **O(n)**, with no hidden allocation.

The worst case for the constant is a string like `"b" + "a"*(n-2) + "c"`: it mismatches at the
very first pair, then both helper calls walk the entire interior before failing.

## Space Complexity

**O(1)** auxiliary. The helper is a closure holding two integers; the main routine holds two
integers. Nothing is copied — `is_palindrome` takes indices into the original string rather
than a substring. That is the entire reason for the index-based helper: writing
`s[left+1:right+1] == s[left+1:right+1][::-1]` is equally O(n) in *time* but allocates two
strings of length up to `n`, making it O(n) space and noticeably slower in practice.

Python's recursion stack is untouched — the solution is fully iterative.

---

# 11. Why Is This Optimal?

**Time: yes, with a lower-bound argument.** Any correct algorithm must read essentially every
character. Suppose an algorithm returned `True` for some input without reading index `k`, where
`k` is not the position it "deleted". An adversary changes `s[k]` to a character that appears
nowhere else in `s`; the algorithm's observations are unchanged so it still answers `True`, but
now `s[k]` has no possible partner and one deletion cannot save the string. So Ω(n) reads are
necessary, and we achieve O(n). Optimal up to constant factors.

**Space: yes.** O(1) auxiliary is the floor, and we hit it.

The honest caveat about the constant: the `1.5n` bound is not the best conceivable — you could
avoid re-scanning the shared middle portion of the two branches with extra bookkeeping — but
that saves a fraction of one pass and costs real clarity. This is the standard
interview-optimal solution, and the tradeoff it makes (a slightly larger constant in exchange
for six lines of obviously-correct code) is the right one.

---

# 12. Correctness Reasoning

The greedy claim is strong enough that it deserves a real proof: *at the first mismatch, trying
exactly two deletions is sufficient, and no deletion anywhere else in the string ever needs to
be considered.* Here it is.

**Definition.** For a string `t`, write **fix(t)** for "`t` can be turned into a palindrome by
deleting at most one character". The empty string and any single character are palindromes, so
fix is `True` for them.

---

### Lemma 1 (peeling a matched pair is safe, in both directions)

*Let `t` have length `m >= 2` with `t[0] == t[m-1]`, and let `u = t[1 .. m-2]` (possibly
empty). Then `fix(t)` if and only if `fix(u)`.*

**(⇐)** Suppose deleting at most one character from `u` yields a palindrome `P`. Perform the
same deletion on `t`. The result is `t[0] + P + t[m-1] = t[0] + P + t[0]`. Its first and last
characters are equal and its interior `P` is a palindrome, so the whole thing is a palindrome.
We used the same number of deletions (0 or 1), so `fix(t)`.

**(⇒)** Suppose deleting at most one character from `t` yields a palindrome `Q`. Three cases.

- *Zero deletions.* Then `t` itself is a palindrome. Stripping the first and last characters of
  a palindrome leaves a palindrome, and that is exactly `u`. So `fix(u)` with zero deletions.

- *One deletion at an interior position `p`, with `1 <= p <= m-2`.* Then `Q` still begins with
  `t[0]` and still ends with `t[m-1]`, and `Q` is a palindrome. Strip `Q`'s first and last
  characters: the result is still a palindrome, and it is precisely `u` with position `p`
  deleted. So `fix(u)` with one deletion.

- *One deletion at `p = 0`.* Then `Q = t[1 .. m-1]` is a palindrome. Stripping its ends,
  `t[2 .. m-2]` is a palindrome. But `u = t[1] + t[2 .. m-2]`, so deleting `u`'s first
  character leaves the palindrome `t[2 .. m-2]`. So `fix(u)` with one deletion. (If `m == 2`
  then `u` is empty and the claim is trivial.)

- *One deletion at `p = m-1`.* Symmetric to the previous case: `Q = t[0 .. m-2]` is a
  palindrome, so `t[1 .. m-3]` is a palindrome, and `u = t[1 .. m-3] + t[m-2]`, so deleting
  `u`'s last character works. ∎

Lemma 1 is the formal content of "everything the two pointers already matched can be ignored".
Read the (⇒) direction carefully — it is the half that rules out deleting from the matched
outer region. It says that **any** witness, including one that deletes a character in the
matched prefix or suffix, can be converted into a witness that lives entirely inside the middle.

---

### Corollary (reduce to the mismatch window)

Run the two-pointer loop until it stops. By the invariant of section 7, it has matched pairs
`(0, n-1), (1, n-2), …, (left-1, right+1)`. Applying Lemma 1 once per matched pair — `left`
times in total, peeling from the outside in — gives

> `fix(s)` if and only if `fix(s[left .. right])`.

If the loop stopped because `left >= right`, the remaining window has length 0 or 1, `s` is a
palindrome, and `fix(s)` is `True`. That is exactly the `return True` at the end.

---

### Lemma 2 (at a mismatch, only the two ends are candidates)

*Let `m` be a string of length at least 2 with `m[0] != m[-1]`. Then `fix(m)` if and only if
`m[1:]` is a palindrome or `m[:-1]` is a palindrome.*

**(⇐)** Immediate: `m[1:]` is `m` with its first character deleted, and `m[:-1]` is `m` with
its last character deleted. Either being a palindrome witnesses `fix(m)`.

**(⇒)** `m` is not itself a palindrome, since `m[0] != m[-1]`. So any witness must use exactly
one deletion, at some position `p`. Suppose `p` is interior, i.e. `0 < p < len(m) - 1`. Then the
resulting string still starts with `m[0]` and still ends with `m[-1]`, and it has length at
least 2 (because `len(m) >= 3` in this case). A palindrome of length at least 2 has equal first
and last characters, forcing `m[0] == m[-1]` — contradicting the hypothesis. Therefore `p = 0`
or `p = len(m) - 1`, giving `m[1:]` or `m[:-1]` respectively. ∎

---

### Putting it together

At the first mismatch the algorithm returns
`is_palindrome(left + 1, right) or is_palindrome(left, right - 1)`. With
`m = s[left .. right]`, those two calls test precisely "is `m[1:]` a palindrome?" and "is
`m[:-1]` a palindrome?". By Lemma 2 that disjunction equals `fix(m)`, and by the Corollary
`fix(m) = fix(s)`. So the returned value is exactly the answer. If no mismatch occurs, the
window is empty or a single character, `s` is a palindrome, and returning `True` is correct
because zero deletions is permitted.

**Why the deletion is never needed elsewhere**, stated plainly: Lemma 1(⇒) shows deletions in
the matched outer region are never *necessary* (any such witness can be rewritten as a witness
inside the window), and Lemma 2(⇒) shows deletions strictly inside the window are never
*sufficient* (they leave the disagreeing pair `m[0]`, `m[-1]` intact at the two ends). Between
them, every position other than `left` and `right` is eliminated.

**Both branches really are needed.** Neither one alone suffices, so a one-sided greedy is
wrong, not merely fragile:

- `"aabccba"` — first mismatch at `(1, 5)`. Deleting the left character leaves `"bccb"`
  (palindrome, `True`); deleting the right leaves `"abcc"` (not a palindrome).
- `"abccbaa"` — first mismatch at `(1, 5)`. Now it is the right deletion that works: `"bccb"`
  again, while the left branch gives `"ccba"`.

**Termination.** The main loop strictly decreases `right - left` by 2 per iteration and exits
when `left >= right`; each helper call strictly decreases its own gap the same way. No
recursion, so no depth concerns even at `n = 10^5`.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Minimum input (n = 1) | `"a"` | Indexing `s[1]` or assuming a pair exists | `left = right = 0`, the `while left < right` body never runs → `True` |
| Two different characters | `"ab"` | Concluding `False` because "no pair matches" | Mismatch at `(0,1)`; both branches check a single-character range → `True` |
| Already a palindrome | `"racecar"`, `"abba"` | Returning `False` at the end because the deletion was never "used" | The loop exits normally and the final statement returns `True` |
| Deletion needed on the **left** | `"aabccba"` | A one-sided greedy that only ever drops `s[right]` returns `False` | Tests `is_palindrome(left+1, right)` first → `True` |
| Deletion needed on the **right** | `"abccbaa"` | A one-sided greedy that only ever drops `s[left]` returns `False` | The `or` falls through to `is_palindrome(left, right-1)` → `True` |
| Two independent mismatches | `"abcda"`, `"aabccbbbbbaa"` | Continuing the loop after spending the deletion and losing track of the budget | Both helper calls fail and the disjunction returns `False` immediately |
| All identical characters | `"aaaaaa"` | Off-by-one in the loop bound touching the same index twice | Every pair matches, `left` and `right` cross → `True` |
| Maximum size, mismatch at the outermost pair | `"b" + "a"*99998 + "c"` | O(n²) brute force times out; slicing versions allocate 2×10⁵ characters | One sweep plus two interior scans, ~1.5×10⁵ comparisons, no allocation |

---

# 14. Dry Run the Optimal Solution

`s = "abccbaa"` — length 7, indices 0–6. This case needs the **right** branch, so it exercises
the `or`.

Main loop:

| step | left | right | s[left] | s[right] | equal? | action |
| ---- | ---: | ----: | ------- | -------- | ------ | ------ |
| 1 | 0 | 6 | `a` | `a` | yes | advance to `left=1`, `right=5` |
| 2 | 1 | 5 | `b` | `a` | **no** | first mismatch → branch |

Branch A, `is_palindrome(2, 5)` — the range `s[2..5] = "ccba"`:

| left | right | s[left] | s[right] | equal? | result |
| ---: | ----: | ------- | -------- | ------ | ------ |
| 2 | 5 | `c` | `a` | no | return `False` |

Branch B, `is_palindrome(1, 4)` — the range `s[1..4] = "bccb"`:

| left | right | s[left] | s[right] | equal? | result |
| ---: | ----: | ------- | -------- | ------ | ------ |
| 1 | 4 | `b` | `b` | yes | advance |
| 2 | 3 | `c` | `c` | yes | advance |
| 3 | 2 | — | — | — | `left >= right` → return `True` |

`False or True` → the function returns **`True`**, which corresponds to deleting `s[5] = 'a'`
and leaving `"abccba"`.

Note what never happened: index 0 and index 6 were compared exactly once, and neither branch
re-examined them. That is the repeated work the brute force was paying for.

---

# 15. How I Would Explain This While Coding

> "First the baseline: delete each character in turn and test the result — O(n²), too slow at
> 10⁵. But look at what a palindrome check does. It matches pairs from the outside in, and
> those matched pairs are settled — whatever I do later, they're still mirror images.
> So I'll walk two pointers inward. If they cross, the string is already a palindrome and I
> return true, because 'at most one' lets me delete nothing.
> The interesting moment is the first mismatch. At that point the middle window starts with one
> character and ends with a different one, and I have exactly one deletion left. If I delete
> anything strictly inside the window, those two disagreeing characters are still the first and
> last of what remains, so it still isn't a palindrome — so the deletion has to remove one of
> them. And I don't have to consider deleting from the region I already matched, because any
> solution that did could be rewritten as one that doesn't.
> That leaves two candidates. I check whether the window without its first character is a
> palindrome, or the window without its last character is, and return the `or`. Both need
> checking — I'll write down `aabccba` and `abccbaa`, one needs each side.
> I'm writing the helper to take indices rather than slices so I don't copy the string: that
> keeps it O(1) space. The main sweep is at most n/2 comparisons and the two helper checks are
> at most n more, and nothing recurses because the helper has no deletion budget — so O(n)
> time, O(1) space."

---

# 16. How I Should Code It in an Interview

1. Write the **helper first**, and give it `left` and `right` **indices** — not a substring.
   Say why out loud: no copying, so O(1) space. This is the single highest-value line of
   narration in the problem.
2. Initialise `left, right = 0, len(s) - 1`.
3. `while left < right:` — strictly less-than. With `<=`, a single-character middle would
   compare `s[i]` with itself, which is harmless here but signals sloppy pointer reasoning.
4. On a match, advance **both** pointers. Forgetting one is an infinite loop, not a wrong
   answer, and it is embarrassing to debug live.
5. On a mismatch, `return` the two-branch disjunction immediately.
6. `return True` after the loop.

Order-of-operations traps that actually bite here:

> **Return the branch, do not "keep going with a flag."** The tempting alternative is one loop
> with a `deleted = False` flag: on a mismatch, set the flag and advance one pointer. But
> *which* pointer? You would have to explore both, which means the flag version has to
> backtrack — and a version that guesses one side is simply wrong (`"aabccba"` and `"abccbaa"`
> break the two guesses respectively). Branch and return.

> **Check both sides.** `is_palindrome(left + 1, right) or is_palindrome(left, right - 1)` —
> the `or` short-circuits, so the cost is still at most two scans. Writing only one side is the
> most common wrong submission for this problem.

> **The helper takes indices, the caller passes `left + 1` / `right - 1`.** Passing
> `left, right - 1` (inclusive on both ends) is right; passing `left, right` and hoping the
> helper is exclusive is the off-by-one that produces mystifying failures on even-length
> inputs. Decide inclusive-vs-exclusive once, and write it in the docstring.

> **The default is `True`, not `False`.** Falling out of the loop means every pair matched.
> Candidates who write `return False` at the bottom fail every already-palindromic input.

If you are short on time and the interviewer allows slicing, the slice version of the branch is
`s[left+1:right+1] == s[left+1:right+1][::-1] or s[left:right] == s[left:right][::-1]` — say
explicitly that it is the same O(n) time but O(n) space, and offer the index version as the
improvement. Do not pretend the slice version is O(1) space.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
s = "aba"
Expected: True
Already a palindrome, odd length. Catches a final `return False`, and catches code that insists
on spending the deletion.
```

```text
s = "abca"
Expected: True
The official "delete one" case. First mismatch at (1,2) after the outer 'a's match; deleting
'c' works. Catches a loop that stops at the first mismatch and returns False.
```

```text
s = "abc"
Expected: False
Both branches must be tried and both must fail. Catches a solution that returns True as soon as
it enters the branch.
```

```text
s = "aabccba"
Expected: True
The deletion must be on the LEFT of the mismatch (drop s[1], leaving "bccb"). Catches a
one-sided greedy that only ever drops the right character.
```

```text
s = "abccbaa"
Expected: True
Mirror image: the deletion must be on the RIGHT. Catches a one-sided greedy that only ever
drops the left character. Run this together with the previous test - either alone lets a broken
solution pass.
```

```text
s = "a"
Expected: True
Minimum input. Catches indexing s[1], and catches a loop condition of `left <= right` combined
with an unguarded comparison.
```

---

# 18. Common Interview Mistakes

- **Trying only one side at the mismatch.** By far the most common failure. `"aabccba"` and
  `"abccbaa"` are the two-line proof that both branches are required; memorise one of them.
- **Using a `deleted` flag and continuing the same loop.** It looks like it saves a helper, but
  it forces you to guess which pointer to advance, which is the bug above wearing a disguise.
- **Returning `False` after the loop**, which fails every already-palindromic input, including
  the official example `"aba"`.
- **Slicing inside the branch and calling it O(1) space.** `s[left+1:right+1]` copies up to `n`
  characters. The time is still O(n), so it passes, but the space claim is wrong and an
  interviewer will notice.
- **Off-by-one when passing the sub-range**, e.g. calling `is_palindrome(left + 1, right - 1)`.
  That drops *both* mismatched characters — two deletions, not one — so it wrongly accepts
  `"abcda"`: the mismatch is at `(1, 3)`, the range `s[2..2]` is the single character `"c"`,
  and the buggy version returns `True` when the answer is `False`. Delete exactly one:
  `(left + 1, right)` or `(left, right - 1)`.
- **Forgetting to advance both pointers** on a match, producing an infinite loop.
- **Reading "at most one" as "exactly one" and adding special handling** for already-palindromic
  strings. It is unnecessary here (the answers coincide — see section 20), and the extra branch
  is one more thing to get wrong.
- **Reaching for dynamic programming.** Longest-palindromic-subsequence DP does solve it
  (`n - LPS(s) <= 1`), but it is O(n²) time and will time out at `n = 10^5`. Recognising that
  the budget of 1 makes DP unnecessary is part of the answer.
- **Skipping the justification.** On an Easy problem the code is not the assessment. Saying
  "greedy: try both sides" without explaining why no other deletion can help is a partial
  answer.

---

# 19. Pattern Recognition

## Main Pattern

**Two pointers converging from both ends, with a single allowed exception handled by a
constant-width branch.** The sweep establishes a settled region; the exception is spent at the
first point of failure; the branch is bounded because the budget is bounded.

## What clues should make me think of it?

- The validity condition is **pairwise and symmetric** — `t[i]` must match `t[n-1-i]`. That
  shape (palindromes, matched brackets from both ends, meeting-in-the-middle sums on a sorted
  array) is what two pointers are for.
- The problem grants a **tiny fixed budget** of exceptions: "at most one deletion", "at most
  one swap", "at most one mismatch". A budget of 1 or 2 means branching a constant number of
  times, which keeps everything linear. A budget of `k` where `k` is part of the input does
  not.
- `n` is large enough (`10^5`+) to forbid the O(n²) DP that would otherwise be the safe answer.
- The answer is a **boolean**, so nothing has to be reconstructed — pure scanning suffices.

## When should I NOT use this pattern?

- When the budget is a **variable `k`**. "Delete at most `k` characters to make a palindrome"
  is *Valid Palindrome III*, and the right tool is the longest-palindromic-subsequence DP
  (`n - LPS(s) <= k`), O(n²) time. The same two-branch recursion does remain correct with a
  budget — each mismatch branches in two — but its cost is O(2^k · n), so it is only usable for
  genuinely tiny `k`.
- When you must return **how many** deletions or **which** characters, over a large input — then
  you need the DP's traceback, not a boolean sweep.
- When the condition is not symmetric, e.g. "delete one character so the string becomes sorted"
  — there is no mirror structure, so start the pointers at the left instead.
- When the string can be modified between queries; two pointers assume a static string and
  cheap random access.

## Related pattern

**Valid Palindrome I** (skip non-alphanumerics, case-fold, no deletions) is the same sweep
without the branch, and it is worth writing once so the skeleton is automatic. In the other
direction, *Longest Palindromic Substring* (problem 28) expands two pointers *outward* from
each centre rather than inward from the ends — same primitive, opposite direction, because
there the goal is to extend a palindrome rather than validate one. The general lesson: whenever
a condition couples position `i` with position `n-1-i`, put a pointer at each end before you
consider anything cleverer.

---

# 20. Interview Follow-Ups

**"What if I can delete at most `k` characters?"**
That is *Valid Palindrome III*. The clean answer is dynamic programming: the characters you
keep must form a palindromic subsequence, so the minimum number of deletions is
`n - LPS(s)`, and you return `n - LPS(s) <= k`. LPS is the standard interval DP —
`dp[i][j] = dp[i+1][j-1] + 2` when `s[i] == s[j]`, else `max(dp[i+1][j], dp[i][j-1])` — in
O(n²) time and O(n) space with a rolling row. The two-branch recursion from this problem does
generalise (branch at every mismatch, decrement the budget) and stays correct, but it costs
O(2^k · n), so it is only worth mentioning for `k <= 3` or so.

**"Return the index you deleted, not just true/false."**
Nothing structural changes: at the first mismatch, if `is_palindrome(left + 1, right)` succeeds
return `left`, else if `is_palindrome(left, right - 1)` succeeds return `right`, else return
`-1`. If the string was already a palindrome, return a sentinel meaning "no deletion needed".

**"Does the answer change if the problem says *exactly* one deletion?"**
No, for any non-empty string — which is a nice thing to be able to justify. If `s` is not a
palindrome, any witness already uses its one deletion. If `s` *is* a palindrome, deleting a
central character leaves a palindrome: for odd length `2t+1`, removing index `t` leaves
`A + reverse(A)`; for even length `2t`, removing index `t-1` leaves `A + s[t-1] + reverse(A)`
with `A = s[0..t-2]`. So a witness with exactly one deletion always exists. (For the empty
string the two readings differ, but the constraints exclude it.)

**"Now handle spaces, punctuation and mixed case, like Valid Palindrome I."**
Either pre-filter into a cleaned string — `"".join(ch.lower() for ch in s if ch.isalnum())` —
and run this algorithm on it, which costs O(n) extra space, or keep the pointers on the
original string and advance each past non-alphanumeric characters before comparing, which keeps
O(1) space but makes the "delete one" bookkeeping fiddlier because the branch endpoints must
also skip.

**"What if the string is enormous / stored on disk?"**
Two pointers need random access at both ends, which is fine for a memory-mapped file or a
seekable stream (read from the front and the back simultaneously). It is *not* streaming-
friendly in one direction — unlike the counting problems, you cannot answer this with a single
forward pass and O(1) memory unless you can also read backwards.

**"Can you do it without the helper function?"**
Yes, by inlining a `while` loop for each branch, but the helper is the clearer structure and
makes the "no budget left, so no further branching" argument obvious. Say that rather than
inlining for the sake of it.

**"What's the minimum number of deletions to make it a palindrome?"**
`n - LPS(s)`, the same quantity as the `k` follow-up. Worth naming even if you are not asked to
implement it, because it shows you know where this problem sits in the family.

---

# 21. Alternative Optimal Approach

**Recursive formulation with an explicit deletion budget.**

```python
class Solution:
    def validPalindrome(self, s: str) -> bool:
        def check(left: int, right: int, budget: int) -> bool:
            while left < right:
                if s[left] != s[right]:
                    if budget == 0:
                        return False
                    return (check(left + 1, right, budget - 1)
                            or check(left, right - 1, budget - 1))
                left += 1
                right -= 1
            return True

        return check(0, len(s) - 1, 1)
```

- Time: **O(n)** for `budget = 1`. The recursion tree has at most 2 leaves and the total
  pointer movement across all calls is bounded by `1.5n`, exactly as in the main solution.
- Space: **O(1)** auxiliary in terms of data, plus **O(budget)** stack depth — 2 frames here.

Why it is worth knowing: it makes the budget explicit, so the generalisation to "at most `k`
deletions" is a one-character change (`check(0, n-1, k)`), and its cost becomes an obvious
`O(2^k · n)`. That makes it the natural thing to write on the whiteboard when the interviewer
asks the `k` follow-up, before you decide whether `k` is small enough to avoid the DP.

Why the iterative version is the better primary answer: no recursion at all, no stack depth to
justify at `n = 10^5`, and the two-candidate structure is visible on one line.

The DP alternative — `n - LPS(s) <= 1` — is correct but O(n²) and would time out here; it
belongs in the follow-up discussion, not as the primary answer.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Two pointers inward, one greedy branch at the first mismatch
**Brute Force:** Delete each of the `n` characters in turn and test each result
**Brute Time:** O(n²) — `n` candidates × an O(n) palindrome check, with O(n) slicing on top
**Bottleneck:** Every candidate re-verifies the same already-matched outer pairs, and `n − 2` of
the `n` candidates provably cannot help
**Key Insight:** Peeling matched pairs is safe in both directions, so the question reduces to
the mismatch window; inside it, deleting anything but the two end characters leaves the same
disagreeing pair at the ends
**Optimal Algorithm:** Sweep `left`/`right` inward; on the first mismatch return
`is_palindrome(left+1, right) or is_palindrome(left, right-1)`; if the sweep completes return
`True`
**Optimal Time:** O(n) — at most `n/2` comparisons in the sweep plus `n` across the two branches
**Optimal Space:** O(1) — the helper takes indices, never slices
**Invariant:** At the top of the loop `left + right == n − 1` and `s[0..left−1]` is the exact
reverse of `s[right+1..n−1]`, with the deletion still unspent
**Main Edge Case:** `"aabccba"` needs the left deletion, `"abccbaa"` needs the right — test both
**Main Coding Trap:** Return the two-branch `or` immediately; do not set a flag and keep looping,
and do not return `False` when the sweep completes

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no `.py`
files, no notebooks. Searching by title, by the LeetCode slug (`valid-palindrome-ii`), by the
normalised filename (`066_valid_palindrome_ii`) and by the method name `validPalindrome` found
nothing to compare against.

If an implementation appears here later, the four things to check are: (a) does it try **both**
`is_palindrome(left+1, right)` and `is_palindrome(left, right-1)`, or only one side — run
`"aabccba"` and `"abccbaa"` against it; (b) does it return `True` when the sweep completes with
no mismatch, i.e. is `"aba"` handled; (c) does the sub-check take indices or slice the string,
which decides whether the O(1) space claim is honest; and (d) does the mismatch branch return
immediately rather than continuing the loop with a "deletion used" flag, which is the version
that silently guesses one side.
