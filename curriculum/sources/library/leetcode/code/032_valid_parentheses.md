# Valid Parentheses

**Difficulty:** EASY
**LeetCode Link:** https://leetcode.com/problems/valid-parentheses
**Topics:** String, Stack, Bracket Sequences
**Main Pattern:** Stack (LIFO matching of paired delimiters)
**CSV Position:** 32
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are handed a string built only from the six characters `(`, `)`, `[`, `]`, `{`, `}`. We
must answer one yes/no question: is this a well-formed bracket sequence?

The problem spells out three rules, and it is worth reading them as three *separate*
failure modes, because each one corresponds to a different line of code later:

1. **Type must match.** A `(` must be closed by `)`, never by `]` or `}`. This kills `"(]"`.
2. **Order must be correct.** Brackets nest; they do not interleave. This kills `"([)]"`,
   where each type has equal open and close counts and neither ever goes negative.
3. **Every closer needs an opener.** This kills `")("`, and more subtly `"()) ("`-style
   strings where a closer arrives while nothing is open.

Constraints that matter:

- `1 <= s.length <= 10^4`
- `s` contains **only** bracket characters — no letters, no digits, no whitespace. So we
  never need a "skip irrelevant characters" branch, and every character is either an opener
  or a closer.

What actually makes this hard is rule 2. Rules 1 and 3 are local and countable; rule 2 is
structural. A string like `"([)]"` satisfies "two `(`, two `)`, one `[`, one `]`, and no
prefix has more closers than openers of any type" and is still invalid. That single example
is the difference between an O(1)-state counting solution and a stack, and getting there is
the whole point of the problem.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it: validate a bracket string over three delimiter types.
2. Say out loud what "valid" means, and name a concrete string that fails **each** of the
   three rules. This proves you read the statement instead of pattern-matching the title.
3. Confirm the alphabet — only brackets, nothing else.
4. Note the property that decides everything: the most recently opened bracket must be the
   first one closed. That is LIFO, and LIFO is a stack.

Something you could actually say:

> "So I get a string of only brackets and I return true if it's well-formed. There are
> really three ways it can fail: wrong type — `(]`; wrong order — `([)]`; or a closer with
> nothing open — `)(`. The third one is a counting problem and the first one is a lookup,
> but the second one is the interesting one, because in `([)]` every bracket type has
> balanced counts. So counters alone can't work. What I actually need is, at every closer,
> the *most recent still-open bracket* — and 'most recent, still open' is exactly a stack.
> Let me first write the dumb version that just deletes matched pairs over and over so I
> have something correct to compare against, then do it in one pass."

---

# 3. Clarifying Questions

- Is the empty string valid? The constraint says length ≥ 1, so it never occurs here, but
  many variants of this question pass `""` and the conventional answer is `true`.
- Can the string contain anything other than the six bracket characters — letters, spaces,
  a `*` wildcard? The statement says no; the real-world version of this question usually
  says yes, and that changes the loop body.
- Do you want a boolean, or do you want the position of the first offending character?
  (The second is a common follow-up and costs nothing extra.)
- Is `s` given as a Python string, or as a stream I only get to see once? This decides
  whether an O(1)-space multi-pass trick is even on the table.
- Should I return as soon as I know the answer, or scan the whole string?

**Which constraints actually decide the algorithm:** `n <= 10^4` is small enough that even
the O(n²) delete-pairs baseline squeaks through on the judge — so, unusually, the
constraint is *not* what forces the stack. **Correctness** is. The alphabet size is 6,
which is the more informative constraint: it means the "what type is this bracket" lookup
is a three-entry dictionary and is genuinely O(1), and it means the per-open-bracket state
we must remember is just 1 of 3 possibilities. The other thing `n <= 10^4` tells us is that
nesting can be 5000 deep, which rules out a recursive formulation in Python, where the
default recursion limit is 1000.

---

# 4. What Should I Notice?

### "Open brackets must be closed in the correct order"

This is the sentence that names the data structure. "Correct order" here means: the bracket
you must close next is always the one you opened *most recently*. Last in, first out. Any
time a problem says the most recent unfinished thing is the next thing to be resolved, a
stack is the direct implementation of that sentence.

### "Closed by the same type of brackets"

We must remember not just *that* something is open, but *which* delimiter it was. So the
thing we push is not a tally — it is an identity. This is what forces a container of
symbols rather than a container of numbers.

### Three bracket types instead of one

With a single type, `"(((...)))"`, a plain integer depth counter is a complete solution:
increment on `(`, decrement on `)`, fail if it goes negative, succeed if it ends at zero.
That works because all openers at the same depth are indistinguishable — there is only one
kind of thing to be open. Add a second type and that stops being true: two prefixes can
have identical counters and still demand different next characters. `"(["` and `"[("` have
the same three counters, but the first must be closed `])` and the second `)]`. The counters
are not enough state, and no fixed number of counters ever will be (section 11 makes this
precise). **This is the observation the problem is built around.**

### The character stream is one-directional and each character is used once

There is no re-examination, no windowing, no ordering to impose. That points at a single
linear pass with auxiliary state, which is the shape of every stack-matching problem.

### `n` up to 10^4 with no other structure

Nesting can be 5000 deep. If your instinct is to write a recursive descent parser, it will
hit Python's recursion limit on `"[" * 5000 + "]" * 5000`. Keep the stack explicit.

---

# 5. Brute-Force Approach

## Intuition

Forget structure and think of it as a rewriting rule. A well-formed string always contains
at least one *adjacent* matched pair — `()`, `[]` or `{}` — sitting next to each other with
nothing between them: the innermost pair. Delete it. What remains is well-formed if and only
if the original was. Repeat until nothing changes. If we end at the empty string the input
was valid; if we end at a non-empty string that contains no adjacent matched pair, it was
not.

This is a legitimate, provably correct baseline, and it needs no insight about stacks at
all — which is exactly what makes it a good thing to write first.

## Algorithm

1. Remember the previous length as a sentinel that cannot equal a real length (`-1`).
2. While the length changed on the last pass:
   1. Record the current length.
   2. Delete every occurrence of `"()"`, then every `"[]"`, then every `"{}"`.
3. Return whether the string is now empty.

## Python Code

```python
class Solution:
    def isValid(self, s: str) -> bool:
        previous_length = -1

        # Deleting every adjacent matched pair can only expose new adjacent
        # matched pairs, so repeat until a whole pass changes nothing.
        while len(s) != previous_length:
            previous_length = len(s)
            s = s.replace("()", "").replace("[]", "").replace("{}", "")

        return s == ""
```

## Time Complexity

Each pass through the `while` body does three `str.replace` calls, and each `replace` scans
the whole current string once and builds a new one, so a pass costs O(len(s)) — call it
O(n). A pass either deletes at least one pair or leaves the string untouched, and an
untouched string ends the loop. There are at most `n / 2` pairs to delete, so there are at
most `n / 2 + 1` passes. Total: **O(n²)**.

That worst case is not hypothetical. On a fully nested string `"((((...))))"` only the single
innermost pair is adjacent, so each pass deletes exactly one pair and the loop runs the full
`n / 2` times, touching ~n characters each time — about 5×10⁷ character operations at
`n = 10^4`.

## Space Complexity

**O(n).** Python strings are immutable, so every `replace` allocates a fresh string of length
up to `n`. Only a constant number of these are alive at once, so live memory is O(n) — but
the total allocation churn over the whole run is O(n²) bytes, which is why this version is
slow in wall-clock terms even though `replace` itself runs in C.

## Why This Approach Is Too Slow / Not Ideal

The concrete waste: **every pass re-reads the entire string in order to delete one pair near
the middle of it.** On `"((((...))))"` pass number 2000 walks all 10⁴ characters, finds that
positions 0..1999 and 8001..9999 are exactly what they were on pass 1 and cannot possibly
have become deletable, and deletes one pair anyway. We keep no memory of what the previous
pass established, so we re-derive the same nesting structure from scratch every time.

It is worth being honest here: at `n = 10^4` this still passes on LeetCode, because
`str.replace` is C code. It is the wrong answer in an interview not because it TLEs but
because it throws away O(n) worth of already-computed structure on every pass, and the
interviewer is asking whether you can see that.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Each pass re-establishes the same fact: which openers are still unmatched, and in what
order. That fact does not change from pass to pass except at the one place a deletion
happened. We recompute a global property `n / 2` times instead of maintaining it once.

Reframed at the character level: when the brute force finally deletes the pair at positions
`(i, i+1)`, what it has really discovered is "the nearest unmatched opener to the left of
position `i+1` is at position `i`". That is a *local* question about one closer, and we are
answering it with a global rewrite.

## What information do I wish I had?

> "When I reach a closing bracket, I wish I could ask in O(1): *what is the nearest opening
> bracket to my left that has not been matched yet?*"

If I can answer that, I am done in one pass, because that opener is the only bracket this
closer is allowed to match. If it is the wrong type, the string is invalid (rule 1); if
there is no such opener, the string is invalid (rule 3); and matching it and moving on
enforces rule 2 automatically.

## Why can't I just keep counters? (the step from "count" to "stack")

This is the part worth working through slowly, because with **one** bracket type counters
genuinely are enough, and the reflex to reach for them is correct in that world.

One type: keep an integer `depth`. `(` increments, `)` decrements, fail if it ever goes
negative, succeed if it ends at 0. This is correct, O(n) time, **O(1) space**. Why does it
work? Because when I hit a `)`, I do not need to know *which* opener I am closing — every
still-open bracket is a `(`, so they are interchangeable. All the information I need about
the unmatched openers collapses into their *count*.

Three types: the natural generalisation is three counters, one per type. It is easy to
convince yourself it works, and it does handle `"(]"` and `")("`. Here it is, written out
honestly so it can be tested rather than argued about:

```python
def counter_only(s: str) -> bool:
    depth = {"(": 0, "[": 0, "{": 0}
    closer_to_opener = {")": "(", "]": "[", "}": "{"}
    for character in s:
        if character in depth:
            depth[character] += 1
        else:
            opener = closer_to_opener[character]
            depth[opener] -= 1
            if depth[opener] < 0:
                return False
    return all(value == 0 for value in depth.values())
```

Now feed it `"([)]"`:

| character | `(` count | `[` count | `{` count | negative? |
| --------- | --------: | --------: | --------: | --------- |
| `(`       | 1 | 0 | 0 | no |
| `[`       | 1 | 1 | 0 | no |
| `)`       | 0 | 1 | 0 | no |
| `]`       | 0 | 0 | 0 | no |

Every counter ends at zero, none ever went negative, so it returns `True`. But `"([)]"` is
invalid — the `(` and `[` interleave instead of nesting.

The reason is precise: **counters record how many of each type are open, but not the order in
which they were opened**, and with more than one type the order is exactly what rule 2
constrains. `"(["` and `"[("` are indistinguishable to any set of per-type counters — one `(`
open, one `[` open, in both cases — yet the first can only be completed as `"])"` and the
second only as `")]"`. Since a correct algorithm must treat them differently, and counters
cannot tell them apart, no amount of counting can be correct.

Note that the counters are not merely *incomplete* — they are the wrong **shape** of state.
Adding a fourth counter, or a "last type seen" variable, does not fix it: `"(([["` and
`"([(["` agree on both of those too, and still demand different completions. What is
genuinely needed is the whole ordered sequence of unmatched openers, and section 11 shows
that requirement is not an artefact of this particular algorithm — it is a lower bound.

## What data structure or technique provides that?

A **stack** of the still-unmatched opening brackets, in the order they were opened.

- Push on every opener: it is now the innermost unmatched bracket.
- On every closer: the stack top *is* the answer to the wish question above. Compare types,
  and pop.

The stack is not an optimisation bolted onto the counting solution — it is the counting
solution with the ordering information restored. A single-type stack is isomorphic to the
depth counter (a stack of `n` identical symbols carries no more information than the number
`n`), which is precisely why the counter works there and only there.

## What complexity does that remove?

It removes the outer repetition entirely. The brute force performs O(n) passes of O(n) work;
the stack performs one pass in which every character is pushed at most once and popped at
most once. **O(n²) → O(n) time**, with space going from O(n) transient string copies to O(n)
stack entries — the same order, but now every unit of that space is carrying information we
actually use, and the constant is one character per unmatched opener.

---

# 7. Optimal Approach

## Core Idea

Walk the string once, left to right, maintaining a stack of the opening brackets that are
still waiting to be closed. An opener is pushed. A closer must match the top of the stack:
if the stack is empty, or its top is a different bracket type, the string is invalid and we
can stop immediately. Otherwise pop and continue. At the end, the string is valid exactly
when the stack is empty.

## Why This Works

The three rules map one-to-one onto three checks, which is why the code has exactly three
`return` points:

- **Rule 3** (closer with no opener) → the `not stack` test when a closer arrives.
- **Rule 1** (type mismatch) → the `stack[-1] != closer_to_opener[character]` test.
- **Rule 2** (wrong order) → falls out for free. Because we always match against the *top*,
  a closer can only ever pair with the most recent unmatched opener. Interleaved brackets
  like `"([)]"` cannot pass: when `)` arrives, the most recent unmatched opener is `[`, not
  `(`, so the type check fires. We never had to write an "order" check at all — using a
  stack *is* the order check.
- The final `not stack` handles openers that were never closed, e.g. `"(("`.

## Invariant

**After processing the first `i` characters of `s`, the stack contains — bottom to top,
in the order they were opened — exactly the opening brackets among `s[0..i-1]` that have not
yet been matched by a closer, and `stack[-1]` is the innermost currently open bracket.**

Two consequences worth stating out loud:

- Every push is matched by at most one pop and every pop consumes exactly one push, so the
  stack depth after `i` characters equals (openers so far) − (closers so far), and it never
  goes negative because a closer on an empty stack returns immediately.
- The stack is empty at the end **iff** every opener found its closer. That is why the last
  line is a check and not just `return True`.

---

# 8. Step-by-Step Optimal Algorithm

1. Build a dictionary `closer_to_opener` mapping each closing bracket to the opening bracket
   that must match it: `{")": "(", "]": "[", "}": "{"}`. Keying it by *closer* is deliberate
   — membership in this dict is also how we tell closers from openers.
2. Create an empty list `stack`.
3. For each `character` in `s`:
   1. If `character` is a key of `closer_to_opener` (so it is a closer):
      1. If `stack` is empty, return `False` — a closer with nothing open (rule 3).
      2. If `stack[-1] != closer_to_opener[character]`, return `False` — the innermost open
         bracket is the wrong type (rules 1 and 2).
      3. Otherwise `stack.pop()`: this pair is now resolved.
   2. Else `character` is an opener: `stack.append(character)`.
4. After the loop, return `True` if `stack` is empty, `False` otherwise.

Note step 3.1.1 must come before 3.1.2: `stack[-1]` on an empty list raises `IndexError`.

---

# 9. Optimal Python Solution

```python
class Solution:
    def isValid(self, s: str) -> bool:
        closer_to_opener = {")": "(", "]": "[", "}": "{"}
        stack = []

        for character in s:
            if character in closer_to_opener:
                # A closer is legal only if the most recent still-unmatched
                # opener is its exact partner.
                if not stack or stack[-1] != closer_to_opener[character]:
                    return False
                stack.pop()
            else:
                stack.append(character)

        # Anything left on the stack is an opener that was never closed.
        return not stack
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n).** The loop body runs once per character, so `n` times. Inside it we do at most one
dictionary membership test, one dictionary lookup, one list index, and one `append` or one
`pop` — all O(1). `list.append` is amortised O(1): Python over-allocates the backing array
geometrically, so the occasional resize copies `k` elements but happens only after ~`k`
appends, and the cost spread over the whole run is constant per append. `pop()` from the end
never resizes downward in a way that costs more than O(1) amortised.

Counting stack operations instead: each character is pushed at most once and popped at most
once, so there are at most `2n` stack operations over the whole run. Nothing is ever
re-examined — this is a strictly one-directional pass with no back-tracking.

Also worth noting: the dictionary has exactly three entries regardless of `n`, so its lookups
are O(1) with a tiny constant, not O(1) "on average over an unbounded key space".

## Space Complexity

**O(n)** auxiliary, in the worst case `n` when the input is all openers, e.g.
`"(" * 10000` — every character gets pushed and nothing is popped. In the best case (a
flat string like `"()()()"`) the stack never exceeds depth 1. The recursion depth is zero
because the algorithm is iterative, which matters here: nesting can reach 5000 and a
recursive version would exceed Python's default limit of 1000 frames.

---

# 11. Why Is This Optimal?

Yes, in both time and space, and both bounds are defensible rather than assumed.

**Time — Ω(n).** Any correct algorithm must read every character. Suppose one skipped
`s[k]`; then it returns the same answer for `s` and for the string with `s[k]` replaced by a
different bracket. But flipping one character can always change validity — take
`"()" * (n/2)` and change any single character to `"("`, and the string becomes invalid. So
every position must be examined, giving Ω(n), and our algorithm is O(n).

**Space — Ω(n) bits for any single left-to-right pass.** This is the more interesting bound,
and it is the formal version of "counters are not enough". Consider all `2^L` prefixes of
length `L` built from `(` and `[` only. Take any two distinct such prefixes `p` and `q`.
There is exactly one suffix that completes `p` into a valid string — the mirrored closers in
reverse order — and that suffix does **not** complete `q`, because the completion is
determined uniquely by the prefix. So a streaming algorithm must be in a different internal
state after reading `p` than after reading `q`; otherwise it would give the same answer to
one valid and one invalid string. That forces at least `2^L` distinguishable states, i.e. at
least `L` bits of memory. With `L = n / 2` that is **Ω(n) bits**, so no streaming algorithm
can use `o(n)` space. Our stack stores at most `n` symbols from a 3-letter alphabet, which is
`n · log₂3 ≈ 1.58n` bits — within a constant factor of the bound.

The tradeoff worth naming: that lower bound only applies to a **single pass**. If the string
sits in read-only memory and we may re-scan it, we can get O(1) extra space at the cost of
O(n²) time — for each closer, scan left keeping a generic depth counter to locate its
structural partner, then check the two types agree. That is a real alternative if memory is
the binding constraint, and never otherwise.

---

# 12. Correctness Reasoning

**It never accepts an invalid string.** Suppose the algorithm returns `True`. Then it
consumed every character without an early return and finished with an empty stack. Empty
stack means every opener was popped, and an opener is popped only by a closer whose required
partner equals it, so every opener is paired with a same-type closer. No closer was left
unpaired either, since the "closer on empty stack" path returns `False`. Finally, the pairing
is properly nested: a closer always pops the *top*, so if opener `a` is pushed before opener
`b` and `b` is still on the stack, then `b` must be popped before `a` — pairs cannot cross.
A bracket string in which every bracket is paired with a same-type partner and no two pairs
cross is by definition valid.

**It never rejects a valid string.** Suppose `s` is valid. Then it has a unique proper
nesting. Induct on the loop: by the invariant, when the algorithm reaches the closer of some
pair, everything opened after that pair's opener has already been closed and popped (their
closers precede this one, by properness), so the pair's own opener is on top. It has the
right type, so we pop rather than return `False`. Every pair is resolved this way, so no
early return fires, and every opener is popped, so the final stack is empty and we return
`True`.

**It terminates.** The `for` loop is bounded by `len(s)` and no index moves backwards.

**Both failure branches are needed.** `not stack` alone would crash (`IndexError`) on `")"`.
The type comparison alone would accept `"()]"`-style strings only if the stack happened to be
non-empty; and dropping the final `not stack` would accept `"("`. Each of the three checks
rejects a string the other two accept: `")"` needs check 1, `"(]"` needs check 2, `"("` needs
check 3.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Closer first, empty stack | `")"` | `stack[-1]` raises `IndexError` | `not stack` is evaluated first and short-circuits before the index |
| Unclosed opener at the end | `"("` or `"(("` | Returning `True` once the loop ends | The final `return not stack` catches leftovers |
| Balanced counts, wrong order | `"([)]"` | Any per-type counter approach accepts it | The `)` sees `[` on top, type check fails |
| Type mismatch buried deep | `"{[(])}"` | Only comparing "is it a closer", not which one | Comparison is against the exact partner of the top |
| Maximum nesting depth | `"[" * 5000 + "]" * 5000` | A recursive parser hits Python's 1000-frame limit | Fully iterative; the stack lives on the heap |
| Maximum length, zero nesting | `"()" * 5000` | O(n²) pair-deletion churn | Each pair is pushed then popped immediately; stack depth stays at 1 |
| Valid prefix then garbage | `"[({})](]"` | Returning `True` from inside the loop on a completed pair | We only ever return `True` after the whole string is consumed |
| Empty string | `""` | An `s[0]` peek before the loop | The loop body never runs; empty stack → `True` (matches the usual convention) |

---

# 14. Dry Run the Optimal Solution

`s = "{[()]}"` — full nesting across all three types.

| i | char | closer? | stack before | check | action | stack after |
| - | ---- | ------- | ------------ | ----- | ------ | ----------- |
| 0 | `{` | no  | `[]`            | —                       | push `{` | `['{']` |
| 1 | `[` | no  | `['{']`         | —                       | push `[` | `['{','[']` |
| 2 | `(` | no  | `['{','[']`     | —                       | push `(` | `['{','[','(']` |
| 3 | `)` | yes | `['{','[','(']` | top `(` == partner `(`  | pop      | `['{','[']` |
| 4 | `]` | yes | `['{','[']`     | top `[` == partner `[`  | pop      | `['{']` |
| 5 | `}` | yes | `['{']`         | top `{` == partner `{`  | pop      | `[]` |

Loop ends, stack is empty → **`True`**.

Now the case that defeats counting, `s = "([)]"`:

| i | char | closer? | stack before | check | action | stack after |
| - | ---- | ------- | ------------ | ----- | ------ | ----------- |
| 0 | `(` | no  | `[]`        | —                        | push `(`      | `['(']` |
| 1 | `[` | no  | `['(']`     | —                        | push `[`      | `['(','[']` |
| 2 | `)` | yes | `['(','[']` | top `[` != partner `(`   | **return `False`** | — |

Two characters of state that a counter cannot hold — the *order* of `(` and `[` — is
precisely what rejects this string at index 2.

---

# 15. How I Would Explain This While Coding

> "First the baseline: repeatedly delete adjacent matched pairs until nothing changes, and
> check that the string emptied out. That's correct but it's O(n²) — on a fully nested
> string each pass removes only the innermost pair while re-reading everything.
>
> The thing each pass is rediscovering is 'for this closer, which is the nearest unmatched
> opener to its left'. So I'll maintain that as I go. I'll keep a stack of openers I haven't
> matched yet. Openers get pushed. When I see a closer, the top of the stack is the only
> bracket it's allowed to close — so if the stack is empty, that's a closer with nothing
> open, and if the top is the wrong type, that's either a mismatch or interleaving. Either
> way, false.
>
> I want to point out why a counter doesn't work here, because with one bracket type it
> would: `([)]` has both types balanced and never negative, but it's invalid. Counters lose
> the *order* the brackets were opened in, and with three types the order is what the rules
> constrain. The stack keeps it.
>
> I'm keying the dictionary by the closing bracket, so the same `in` test tells me whether a
> character is a closer and gives me its partner. And I check emptiness before indexing the
> top, otherwise `)` alone throws. At the end I return whether the stack is empty — not
> `True` — because `((` never fails inside the loop. One pass, O(n) time, O(n) space, worst
> case being an all-openers string."

---

# 16. How I Should Code It in an Interview

1. Write the dictionary **closer → opener** first and say why that direction: `character in
   closer_to_opener` doubles as the "is this a closing bracket" test, so you never need a
   second membership set.
2. `stack = []`. Say out loud that it holds unmatched openers, innermost last.
3. `for character in s:` — iterate characters directly, not indices. Nothing here needs `i`.
4. In the closer branch, write the two guards **in this order**:
   `if not stack or stack[-1] != closer_to_opener[character]: return False`.
5. `stack.pop()` **after** the guard passes.
6. The `else` branch is a bare `append`. Because the alphabet is only brackets, "not a
   closer" means "is an opener" — say that assumption out loud, and say that with mixed
   input you would instead test `character in "([{"` and ignore everything else.
7. Final line: `return not stack`.

Order-of-operations traps that actually bite here:

> **Check `not stack` before touching `stack[-1]`.** Python evaluates `or` left to right and
> short-circuits, so `if not stack or stack[-1] != ...` is safe. Reverse the two conditions
> and the input `")"` raises `IndexError` instead of returning `False`.

> **Pop after the type check, not before.** If you write `top = stack.pop()` first and then
> compare, you must remember that the stack is now damaged — which is harmless when you are
> about to `return False` anyway, but it is a real bug if you later add "count the errors and
> continue" behaviour for a follow-up.

> **Return `not stack`, not `True`.** This is the single most common submission failure on
> this problem. Everything inside the loop only detects *closers* that go wrong; an opener
> that is never closed produces no event at all, and is visible only as leftover stack.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
s = "()[]{}"
Expected: True
Flat, all three types, no nesting. Catches a wrong entry in the closer→opener map
(e.g. mapping "]" to "{"), which a single-type test would never expose.
```

```text
s = "([)]"
Expected: False
The interleaving case. This is the ONLY test that distinguishes a stack from three
independent depth counters — every counter ends at zero and none goes negative.
```

```text
s = ")"
Expected: False
Closer on an empty stack. Catches indexing stack[-1] before checking emptiness
(IndexError instead of a clean False).
```

```text
s = "("
Expected: False
Opener never closed. Catches `return True` at the end instead of `return not stack`.
This one passes every other test in this list, which is what makes it dangerous.
```

```text
s = "{[(])}"
Expected: False
Mismatch three levels deep, with the outer brackets perfectly balanced. Catches a check
that only asks "is the top an opener?" rather than "is the top *this* closer's partner?".
```

```text
s = "[" * 5000 + "]" * 5000
Expected: True
Maximum nesting depth. Catches a recursive implementation (RecursionError at depth 1000)
and confirms the O(n²) pair-deletion baseline is the thing you replaced.
```

---

# 18. Common Interview Mistakes

- **Reaching for counters and stopping there.** Three depth counters look like a clever O(1)
  space win and are simply wrong. If you propose it, propose `"([)]"` in the same breath and
  watch it die — that is a much better interview moment than being handed the counterexample.
- **Returning `True` after the loop.** Passes `"()"`, `"([)]"`, `")"` and fails `"("`.
- **Indexing the stack top before checking that the stack is non-empty.** Produces an
  exception rather than `False` on `")"`, `"]"`, `"}"`.
- **Mapping opener → closer but then comparing against the opener** (or vice versa). Pick one
  direction, name the dictionary after it — `closer_to_opener` — and the comparison writes
  itself.
- **Comparing only "is the top some opener"** rather than the exact partner. Accepts `"(]"`.
- **Writing it recursively.** It is elegant on paper and dies at depth 1000 on the largest
  legal input.
- **Assuming the string has even length is enough to matter.** Odd length is a valid early
  exit (`if len(s) % 2: return False`) but it is an optimisation, not a correctness check —
  do not present it as one.
- **Skipping the brute force.** For an Easy problem the code is not the interesting part; the
  "why isn't counting enough" derivation is. Jumping straight to `stack = []` skips the only
  thing being tested.

---

# 19. Pattern Recognition

## Main Pattern

**Stack — LIFO matching of paired delimiters.**

## What clues should make me think of it?

- The problem talks about things being **opened and closed**, and says the most recent open
  item is the one that must be closed next. That phrase is a stack, verbatim.
- There is more than one **kind** of open item, so you must remember identity, not just a
  count. (One kind → a counter suffices; this is the fork in the road.)
- The valid structures are **nested, never crossing**. Nesting is a tree, and a stack is how
  you walk a tree written down as a linear string.
- You need "the nearest earlier unresolved thing to my left" at each position. That is the
  same wish that drives the *monotonic* stack family (next greater element, largest
  rectangle, trapping rain water); here the "unresolved" condition is delimiter matching
  rather than an ordering comparison.

## When should I NOT use this pattern?

- **Single delimiter type and O(1) space required** — use an integer counter. A stack of
  identical symbols carries no information beyond its height.
- **Wildcards that can be either bracket** (LeetCode 678, `'*'`): a plain stack cannot commit
  to an interpretation. Track a *range* of possible open counts, or use two stacks of indices.
- **You need the length or position of the best valid substring**, not just a yes/no
  (LeetCode 32, *Longest Valid Parentheses*): push **indices**, not characters, so you can
  measure spans — a different stack, used differently.
- **The structure is not properly nested at all** — e.g. matching HTML tags that may be
  implicitly closed, or interval overlap questions. A stack assumes crossing is illegal.

## Related pattern

**Monotonic stack.** Same machinery, different pop condition: here you pop when the incoming
character *closes* the top; there you pop while the incoming value *dominates* the top. Both
rely on the same amortised argument — each element is pushed once and popped once, so the
pass is O(n) even though a single step can pop many items. Recognising that the two families
share one accounting argument is worth more than memorising either.

---

# 20. Interview Follow-Ups

**"Return the index of the first invalid character instead of a boolean."**
Iterate with `enumerate` and return `i` at each of the two failure points inside the loop. For
the "unclosed opener" case, push `(character, i)` tuples so the leftover's index is available
at the end — return the index of the *bottom-most* leftover if you want the earliest error.

**"What if the string can also contain letters and spaces?"**
Add an explicit opener test rather than relying on `else`: `if character in "([{": push`,
`elif character in closer_to_opener: ...`, and ignore everything else. Complexity is unchanged.

**"What's the minimum number of insertions to make it valid?"**
For a single type this is a classic counter problem: sweep, and every time depth would go
negative, count one insertion and reset depth to 0; the answer is that count plus the
leftover depth. For multiple types it is unsolvable in the same sense — a mismatch like
`"(]"` cannot be fixed by insertion alone, only by deletion or substitution.

**"What if `*` can be `(`, `)` or empty?"**
LeetCode 678. Maintain `low` and `high`, the minimum and maximum possible number of open
brackets: `(` bumps both, `)` drops both, `*` drops `low` and bumps `high`. Clamp `low` at 0,
fail if `high` goes negative, succeed if `low` reaches 0 at the end. O(n) time, O(1) space —
the counting idea comes *back* here, because with one bracket type order no longer matters.

**"Can you do it in O(1) extra space?"**
Not in one pass — section 11 gives the Ω(n)-bit argument. With re-reads: for each closer,
scan left with a generic depth counter to find its structural partner and compare types.
O(n²) time, O(1) space.

**"Validate that a stream of brackets is *still* extendable to something valid."**
Same stack, but you only ever report failure on the two in-loop checks and never on the final
emptiness test — an unclosed prefix is fine, it just is not finished.

---

# 21. Alternative Optimal Approach

**Push the expected closer instead of the opener.**

```python
class Solution:
    def isValid(self, s: str) -> bool:
        expected_closer = {"(": ")", "[": "]", "{": "}"}
        stack = []

        for character in s:
            if character in expected_closer:
                stack.append(expected_closer[character])
            else:
                if not stack or stack.pop() != character:
                    return False

        return not stack
```

Same complexity — **O(n) time, O(n) space** — and the same invariant, restated: the stack
holds the sequence of closing brackets that must still arrive, next one on top. The gain is
that the comparison at pop time is directly against the current character, with no second
dictionary lookup on the hot path; the cost is that the stack no longer literally shows you
the openers, which makes it slightly harder to reuse for follow-ups that want to report *what*
was left open.

Both are worth being able to write. If an interviewer asks "can you do it without looking
anything up when you pop", this is the answer.

**Not** worth presenting as an alternative: the three-counter version. It is not a slower
correct solution, it is an incorrect one, and section 6 is where it belongs.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Stack of unmatched openers; the top is the only bracket a closer may match
**Brute Force:** Repeatedly delete `()`, `[]`, `{}` until the string stops changing; valid iff empty
**Brute Time:** O(n²) — up to n/2 passes, each rescanning O(n) characters
**Bottleneck:** Every pass re-derives the whole nesting structure to delete one innermost pair
**Key Insight:** Counters work for one bracket type but lose *ordering*; `"([)]"` balances every
counter and is still invalid, so the state must be the ordered list of open brackets
**Optimal Algorithm:** One pass — push openers; on a closer, fail if the stack is empty or the top
is the wrong type, else pop; return `not stack`
**Optimal Time:** O(n)
**Optimal Space:** O(n) — provably necessary for a single pass (Ω(n) bits)
**Invariant:** The stack holds exactly the unmatched openers seen so far, innermost on top
**Main Edge Case:** `"("` — never fails inside the loop, only via the final emptiness check
**Main Coding Trap:** Test `not stack` **before** reading `stack[-1]`, and return `not stack`
rather than `True`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — there are no source directories and no
Python, notebook or other implementation files. Searching by title, by the LeetCode slug
(`valid-parentheses`), and by the normalised filename `032_valid_parentheses` turned up
nothing to audit.

If an implementation shows up later, the four things to check it against are: (a) does it
return `not stack` at the end rather than `True`, (b) is the empty-stack guard evaluated
before `stack[-1]`, (c) does it compare the top against the *specific* partner of the current
closer rather than merely asserting the top is an opener, and (d) is it iterative — a
recursive version fails on the 5000-deep nesting that the `10^4` length limit permits.
