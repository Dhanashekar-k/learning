# String to Integer (atoi)

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/string-to-integer-atoi
**Topics:** String, Simulation, Parsing
**Main Pattern:** Explicit four-state string parser with saturating (clamped) accumulation
**CSV Position:** 86
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are handed a string and must produce the 32-bit signed integer that C's `atoi` would
produce from it. There is no algorithm to discover. The entire problem is **reading a
specification carefully and turning it into code that does exactly that and nothing else.**

The specification is four ordered phases:

1. **Whitespace.** Skip leading `' '` characters. Not "whitespace" in general — the statement
   names the space character.
2. **Sign.** If the next character is `'-'` or `'+'`, consume it and remember the sign.
   Exactly one sign character, and only in this position. No sign means positive.
3. **Digits.** Read consecutive decimal digits, ignoring leading zeros, until a non-digit or
   the end of the string. If zero digits were read, the answer is `0`.
4. **Range.** If the value falls outside `[-2^31, 2^31 - 1]` = `[-2147483648, 2147483647]`,
   **clamp** it to the nearest endpoint. Not wrap around, not throw — clamp.

Wording details that change the code:

- **"Ignore any leading whitespace"** — leading only. Once phase 1 ends, a space is just
  another stop character. `"  +0 123"` is `0`, not `123`: the sign and the `0` are consumed,
  then the space terminates the digit run and the `123` is never looked at.
- **"skipping leading zeros"** — this is descriptive, not an extra step. Horner accumulation
  (`value = value * 10 + digit`) already ignores leading zeros because `0 * 10 + 0 = 0`.
- **"until a non-digit character is encountered"** — greedy longest digit prefix, no
  backtracking, no lookahead. That is what makes a single left-to-right pass sufficient.
- **"If no digits were read, then the result is 0"** — this one clause collapses four
  different-looking failures into one: `""`, `"   "`, `"+"`, `"words and 987"`.
- **"round the integer to remain in the range"** — saturating arithmetic. And the range is
  **asymmetric**: `-2147483648` is representable, `+2147483648` is not.

Constraints: `0 <= s.length <= 200`, and `s` contains only English letters (either case),
digits, `' '`, `'+'`, `'-'`, and `'.'`.

What actually makes it hard: nothing is conceptually deep, but roughly a dozen independent
requirements have to all be right simultaneously, and every one of them has a plausible-looking
wrong reading. It is Medium because of how many ways there are to fail, not because of what
you have to invent.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate the four phases in order, out loud, and say the words "in this order" — that signals
   you understood that the ordering *is* the specification.
2. Pin the two things the statement leaves genuinely ambiguous: which characters count as
   leading whitespace, and what to do on overflow.
3. Walk one input that exercises three phases at once, by hand.
4. Say up front that the range check is the part you will get wrong if you are not careful, and
   that you will handle it inside the digit loop.

Something you could actually say:

> "So this is a parser, not an algorithm. Four phases in a fixed order: skip leading spaces,
> read at most one sign, read a run of digits, stop at the first thing that isn't a digit.
> If I never read a digit the answer is zero. Then I clamp to the 32-bit signed range rather
> than wrapping or erroring.
> Two things I want to confirm. First, is 'whitespace' literally the space character, or do
> tabs and newlines count too? C's `atoi` uses `isspace`, but your statement says `' '`, and
> that changes one line. Second, you want clamping — so `-91283472332` becomes `-2147483648`,
> not an exception and not a wrapped value.
> Let me take `'  -042'`: two spaces skipped, a minus, then `0`, `4`, `2` — the leading zero
> just vanishes in the accumulation — and we end at `-42`.
> The bit I'm going to be careful about is the range. The interval is `[-2^31, 2^31 - 1]`,
> which isn't symmetric, so I can't compute the magnitude, clamp it at `2^31 - 1`, and then
> apply the sign — that would turn `-2147483648` into `-2147483647`."

---

# 3. Clarifying Questions

Only things the statement does not settle, or that differ between this spec and the real C
function:

- **Which characters count as leading whitespace — just `' '`, or `\t` / `\n` / `\r` too?**
  This problem says `' '`. C's `atoi` uses `isspace`. It is one line either way, but they give
  different answers on `"\t42"` (`0` here, `42` in C).
- **On out-of-range input: clamp, wrap, or raise?** Clamp here. A real parser usually wants an
  error or a "did it fit?" flag.
- **Is a lone `"+"` or `"-"` a zero or an error?** Zero here, because "no digits were read".
- **Should the function also report how many characters it consumed?** `strtol` does, via an
  end pointer, and it is what makes the function usable inside a bigger tokenizer.
- **Is the target always 32-bit signed, or should the width be a parameter?**
- **Any other numeric syntax to support — `0x` prefixes, `1e5`, thousands separators,
  a decimal point?** Here, no: `'.'` is just another stop character, so `"3.14"` is `3`.
- **Is the input guaranteed ASCII?** Matters more than it sounds; see section 18.

**Which constraints actually decide the approach.** `s.length <= 200` is tiny — it rules
nothing out, and it is a hint that time complexity is not what is being tested. Two other
constraints do all the work:

1. **The output range is 32 bits, but the input can be 200 digits long.** A 200-digit number
   does not fit anywhere except a big-integer type. So the algorithm has to decide
   "out of range" *while parsing*, not after — otherwise the solution only works in a language
   with arbitrary-precision integers, which is a bad thing to depend on in an interview.
2. **The permitted alphabet is exactly letters, digits, `' '`, `'+'`, `'-'`, `'.'`.** No tabs,
   no underscores, no Unicode digits. That narrow alphabet is what makes the sloppy
   "just call `int()`" approaches *accidentally* pass — and that accident is worth naming out
   loud, because it does not survive contact with real input.

---

# 4. What Should I Notice?

### The statement is numbered, and the numbers are the algorithm

When a problem hands you an ordered list of phases, the honest implementation is one index
`i` marching left to right through exactly those phases, once each. That is a **finite state
machine**, and writing it as one makes each requirement land in exactly one place in the code.
The alternative — a pile of `if`s over the whole string — is where bugs like "I skipped
whitespace again after the sign" come from.

### Phases are entered at most once and never revisited

Whitespace is skipped only at the front; the sign appears only immediately after it; digits run
until they stop and never resume. Nothing later in the string can send you back to an earlier
phase. That is exactly the condition under which a **single pass with a monotonically
increasing index** is sufficient — no backtracking, no second scan, no lookahead.

### "Until a non-digit character is encountered" means the parse is a prefix

The answer depends only on a prefix of the string. `"1337c0d3"` and `"1337"` give the same
answer, and so do `"42abc42"` and `"42"`. As soon as you notice that, the whole "what about the
987 later in the string?" question answers itself: it is unreachable.

### The magnitude only ever grows

Appending a digit maps `m` to `10m + d` with `d >= 0` and `m >= 0`, so the running magnitude is
**monotonically non-decreasing**. That single fact is what licenses the early clamp: the moment
the running value leaves the representable range, no future digit can bring it back, so the
answer is already decided and you can return immediately. Without monotonicity you would be
forced to parse everything first.

### The range is asymmetric, and the problem knows it

`[-2^31, 2^31 - 1]` has one more negative value than positive. Any design that computes an
unsigned magnitude, clamps it against `2^31 - 1`, and then applies the sign gets
`"-2147483648"` wrong by one. The clamp has to be aware of the sign, which is why the sign is
read *before* the digits rather than applied at the end.

### The permitted alphabet includes `'.'` but the spec says nothing about decimals

That is a deliberate trap. `'.'` is not special — it is a non-digit, so it terminates the run.
`"3.14"` is `3`. `".1"` is `0`, because no digits were read before the stop character.

### In Python specifically, the two obvious built-ins are both wrong tools

- `int(x)` accepts leading and trailing whitespace *including tabs and newlines*, accepts `_`
  as a digit separator (`int("1_0") == 10`), and has no notion of a 32-bit range.
- `str.isdigit()` is `True` for characters like superscript two and the Arabic-Indic digits,
  some of which `int()` then refuses to parse. `'0' <= c <= '9'` says what you actually mean.

Noticing that the language's convenience functions implement a *different specification* from
the one you were handed is the real senior-engineer moment in this problem.

---

# 5. Brute-Force Approach

## Intuition

If you do not want to write a parser, you can borrow one. Python already knows how to turn a
string into an integer — so strip the leading spaces, then hand `int()` every prefix of what
remains, longest-successful-parse wins, and clamp the result at the end.

This is a real approach with a real mental model ("let the language decide what a number
looks like"), and it is the thing a candidate reaches for when they want to avoid the
character-by-character work. It is worth writing down precisely so you can see what it costs.

## Algorithm

1. Strip leading `' '` characters.
2. Set `best = 0`.
3. For each prefix length `1, 2, ..., len(trimmed)`:
   - Try `int(prefix)`.
   - If it parses, overwrite `best` with the value; if it raises `ValueError`, skip it.
4. Clamp `best` into `[-2^31, 2^31 - 1]` and return it.

Overwriting rather than breaking is deliberate: the very first prefix of `"-42"` is `"-"`,
which does not parse, so an early `break` on the first failure would return `0`.

## Python Code

```python
class Solution:
    def myAtoi(self, s: str) -> int:
        INT_MIN, INT_MAX = -2 ** 31, 2 ** 31 - 1

        trimmed = s.lstrip(' ')

        best = 0
        for end in range(1, len(trimmed) + 1):
            prefix = trimmed[:end]
            try:
                # Let Python decide whether this prefix is a number at all.
                best = int(prefix)
            except ValueError:
                continue

        return max(INT_MIN, min(INT_MAX, best))
```

## Time Complexity

The loop runs `n` times, and iteration `k` builds a slice of length `k` and then asks `int()`
to scan it. Slicing is O(k) and parsing is O(k), so the total character work is
`1 + 2 + ... + n = n(n+1)/2`, i.e. **O(n²)**. With `n = 200` that is about 20,000 character
operations — instant in practice, which is exactly why this approach survives the grader and
teaches you nothing about the cost of what you wrote.

## Space Complexity

**O(n).** Each iteration allocates a fresh slice of up to `n` characters, and — the part that
matters — `int(prefix)` on a 200-digit prefix constructs a 200-digit **big integer**, roughly
`O(n)` machine words, before we clamp it back down to something that fits in 32 bits.

## Why This Approach Is Too Slow / Not Ideal

The quadratic cost is the least interesting problem. Three concrete objections:

**It re-does the same work `n` times.** Every `int(prefix)` call starts over from character 0.
Parsing `"1337"` re-parses the `"133"` it already parsed, which re-parses `"13"`, and so on.
The information "the first three characters are digits and they encode 133" is computed, thrown
away, and recomputed.

**It builds a number it has no use for.** On `"-9999999999999999999999999999999"` this
constructs the full 31-digit integer and then discards all but the clamped endpoint. In Python
that is merely wasteful; in C++ or Java the equivalent code is undefined behaviour or a wrapped
value, so this approach is not portable reasoning — and an interviewer will ask about overflow.

**It outsources the specification to a function that implements a different one.** `int()`
accepts `"\t42\n"`, accepts `"1_0"`, and accepts some Unicode digits. This solution is correct
here *only* because the constraints happen to exclude every character on which `int()` and
`atoi` disagree. That is not correctness, it is luck with a narrow input alphabet — and it is
the kind of thing that becomes a production bug the first time someone widens the input.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Every `int(prefix)` call is an independent left-to-right scan that starts at character 0. By the
time we call it on prefix length `k`, we have already scanned characters `0..k-2` in the
previous call and learned exactly what we needed: how far the digits ran, and what value they
encoded so far. None of that is carried forward. The loop is re-deriving a running state that
it had a moment ago and deleted.

Restated: the brute force treats "is this prefix a number?" as `n` unrelated questions, when
really it is **one scan with a small amount of carried state**.

## What information do I wish I had?

> "At each character, I wish I already knew (a) which phase of the specification I am in, and
> (b) the value of the digits I have consumed so far — so that the current character needs only
> a constant amount of thought."

And a second wish, specific to the range requirement:

> "I wish I could tell that the number has already escaped the 32-bit range **before** I finish
> reading it, so I never have to hold a 200-digit value at all."

Both wishes are about not throwing away what the previous character told me.

## What data structure or technique provides that?

Not a data structure — a **state machine plus an accumulator**, which together are the string
equivalent of a running sum.

- The "phase" is a tiny piece of state. Because the phases are entered in a fixed order and
  never revisited, you do not even need a variable for it: three sequential blocks of code
  sharing one index `i` *are* the state machine, and their order in the source is the order
  of the specification. That is a real advantage — you can point at the code and say
  "this block is step 2 of the statement".
- The "value so far" is **Horner's rule**: `magnitude = magnitude * 10 + digit`. It converts a
  digit string to a number in one pass and, as a free side effect, makes leading zeros vanish.
- The second wish is granted by the monotonicity from section 4: since `magnitude` never
  decreases, a single comparison per digit is enough to detect that the answer has been decided.
  This is **saturating accumulation** — the same trick you would use in a language where the
  accumulator has a fixed width and overflowing it is undefined.

## What complexity does that remove?

- **Time: O(n²) → O(n).** The index `i` only ever increases, and every character is examined a
  constant number of times, so total work is linear. In fact it is usually *sub*-linear in the
  input length, because the scan stops at the first non-digit — `"4" + "x" * 199` touches two
  characters, not two hundred.
- **Space: O(n) → O(1).** No slices are built, and the accumulator is provably bounded (see
  section 10), so a fixed number of bits suffices. This is the change that makes the solution
  expressible in a fixed-width language at all.
- **Dependency: removed.** The specification now lives in the code instead of inside `int()`.
  If the interviewer says "actually tabs count as whitespace too", that is a one-character edit
  to a condition you own, rather than a rewrite.

The honest summary for an interview: the asymptotic win is real but small at `n <= 200`; the
reason to write the state machine is that it is *the correct program*, and the brute force is
a program that happens to agree with the correct one on this alphabet.

---

# 7. Optimal Approach

## Core Idea

Walk one index `i` forward through the string through four phases, in the order the statement
gives them:

1. advance past `' '`;
2. read at most one `'+'`/`'-'` and set `sign`;
3. accumulate digits with Horner's rule, checking the 32-bit bound after each digit and
   returning the clamped endpoint the moment it is breached;
4. stop, and return `sign * magnitude`.

## Why This Works

Each phase consumes a (possibly empty) block of characters and hands control forward. Because
no phase can be re-entered, one linear scan visits exactly the characters the specification
says are relevant, and stops exactly where the specification says to stop.

The clamp is correct because of monotonicity. For `sign = +1`, if `magnitude > INT_MAX` at any
point, then after any further digits `magnitude' = 10 * magnitude + d >= magnitude > INT_MAX`,
so the final value is out of range no matter what follows, and `INT_MAX` is the right answer
now. The mirrored argument holds for `sign = -1` against `INT_MIN`. So returning early is not
an optimisation that risks correctness — it is the only way to answer without unbounded
arithmetic.

Reading the sign *before* the digits, and testing the two bounds separately, is what handles
the asymmetry of the range: the negative branch is allowed to reach a magnitude of `2^31`,
the positive branch only `2^31 - 1`.

## Invariant

At the top of each iteration of the digit loop, with `start` the index of the first digit:

- **`i` never decreases**, and every character at an index `< i` has been classified exactly
  once as leading space, sign, or digit.
- **`sign` is already final.** It is written once, in phase 2, and never touched again.
- **`magnitude` equals the integer value of `s[start .. i-1]`**, so leading zeros are already
  collapsed (`"0042"` and `"42"` produce the same `magnitude` by the time `i` reaches the end).
- **`sign * magnitude` is within `[INT_MIN, INT_MAX]`** — because any iteration that would
  break that returned immediately. Consequently `magnitude <= 2^31`, and after one more
  multiply-add it is at most `10 * 2^31 + 9 < 2^35`, which is the bound that makes the
  accumulator fixed-width.

---

# 8. Step-by-Step Optimal Algorithm

1. Set `INT_MIN = -2^31` and `INT_MAX = 2^31 - 1`. Set `n = len(s)` and `i = 0`.
2. **Phase 1 — whitespace.** While `i < n` and `s[i] == ' '`, increment `i`.
   Compare against `' '` specifically, not `s[i].isspace()`.
3. **Phase 2 — sign.** Set `sign = 1`. If `i < n` and `s[i]` is `'+'` or `'-'`, set `sign` to
   `-1` for `'-'` and `1` for `'+'`, then increment `i` **once**. Do not loop here — a second
   sign character is not a sign, it is a stop character.
4. **Phase 3 — digits.** Set `magnitude = 0`. While `i < n` and `'0' <= s[i] <= '9'`:
   1. `magnitude = magnitude * 10 + (ord(s[i]) - ord('0'))`.
   2. If `sign == 1` and `magnitude > INT_MAX`, return `INT_MAX` immediately.
   3. If `sign == -1` and `-magnitude < INT_MIN`, return `INT_MIN` immediately.
   4. Increment `i`.
5. **Phase 4 — stop.** Return `sign * magnitude`. Everything from `i` onwards is ignored.

Every `while` in this list needs its `i < n` guard first; that guard is the only thing standing
between you and an `IndexError` on `""`, `"   "`, `"+"` and `"-"`.

---

# 9. Optimal Python Solution

```python
class Solution:
    def myAtoi(self, s: str) -> int:
        INT_MIN, INT_MAX = -2 ** 31, 2 ** 31 - 1
        n = len(s)
        i = 0

        # State 1 - leading whitespace. The statement says ' ', not "whitespace",
        # so tabs and newlines are NOT skipped.
        while i < n and s[i] == ' ':
            i += 1

        # State 2 - at most one sign character, and it must be here or nowhere.
        sign = 1
        if i < n and (s[i] == '+' or s[i] == '-'):
            sign = -1 if s[i] == '-' else 1
            i += 1

        # State 3 - digits. Deliberately NOT s[i].isdigit(): that is also True
        # for non-ASCII digit characters, some of which int() then refuses.
        magnitude = 0
        while i < n and '0' <= s[i] <= '9':
            magnitude = magnitude * 10 + (ord(s[i]) - ord('0'))

            # Clamp the moment we leave the range. More digits can only make the
            # magnitude bigger, so the answer is already decided.
            if sign == 1 and magnitude > INT_MAX:
                return INT_MAX
            if sign == -1 and -magnitude < INT_MIN:
                return INT_MIN

            i += 1

        # State 4 - stop. Anything left in the string is ignored.
        return sign * magnitude
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n)**, where `n = len(s)`.

Derivation: `i` starts at 0, is only ever incremented, and never exceeds `n`. Each of the three
loops/blocks increments it at least once per iteration it performs, so the total number of loop
iterations across all phases is at most `n`. Each iteration does a constant amount of work —
one character comparison, or one multiply, one add, and two comparisons against constants.
Hence **O(n)** total.

Worth saying out loud: the bound is loose in the common case. The scan halts at the first
character that is not part of the number, so on `"1337c0d3"` it reads 5 characters regardless of
how long the tail is, and on `"words and 987"` it reads exactly 1. The worst case — `n`
characters actually examined — needs the whole string to be spaces followed by digits.

Since `n <= 200`, this is a fixed few hundred operations. Time is not the interesting axis here;
it is worth being explicit about that rather than pretending the O(n) is an achievement.

## Space Complexity

**O(1)** auxiliary, and this one *is* an achievement relative to the brute force.

We hold four scalars: `i`, `sign`, `magnitude`, and the two constants. No slices, no lists, no
recursion. The claim that `magnitude` is O(1) rather than O(n) bits needs the invariant from
section 7: the loop returns as soon as `magnitude` passes `2^31`, so at the top of any iteration
`magnitude <= 2^31`, and immediately after the multiply-add it is at most
`10 * 2^31 + 9 < 2^35`. That is a fixed bound independent of `n` — which is precisely the
statement "this fits in a 64-bit integer", i.e. the version of this code you would write in
Java or C++ accumulates into a `long` and is otherwise identical.

Contrast with the brute force, whose accumulator grows with the number of digits in the input
and therefore is genuinely O(n) space.

---

# 11. Why Is This Optimal?

Yes, with a defensible lower bound — though the bound is about the parse, not the string.

Let `k` be the index of the first character the specification says to stop at (the first
non-digit after the digit run, or `n`). Any correct algorithm must read every character in
`s[0..k-1]`: if it skipped position `j < k`, an adversary could change `s[j]` from a digit to a
letter, or from `'5'` to `'6'`, and change the answer without the algorithm noticing. So
**Ω(k)** character reads are necessary, and this algorithm performs exactly `k + 1` of them
(the `+1` being the terminator it inspects and rejects). It is optimal up to that one character.

Space is `O(1)` and cannot be less than the accumulator, so that is optimal too.

The caveat worth stating: for `n <= 200` none of this matters to the grader. The reason to
prefer this solution over the brute force is not the asymptotics — it is that this one
implements the stated specification directly, in constant space, in a way that transliterates
to a fixed-width language without changing its behaviour.

---

# 12. Correctness Reasoning

**Phase 1 consumes exactly the leading spaces.** The loop stops at the first character that is
not `' '`, or at the end of the string. Nothing before `i` can be anything but `' '`, and `s[i]`
(if it exists) is not `' '`. So no space is left unconsumed and no non-space is consumed.

**Phase 2 consumes at most one sign, and only where a sign is legal.** It is a single `if`, not
a loop, so `"++1"` consumes one `'+'`, then phase 3 sees `'+'`, which is not a digit, reads zero
digits, and returns `0` — which is what "no digits were read" requires. `"+-12"` behaves the
same way. Because phase 2 runs after phase 1 and before phase 3, a sign that is not immediately
after the leading spaces (as in `"4-2"`) is never treated as a sign.

**Phase 3 reads exactly the maximal digit run and computes its value.** By the invariant,
`magnitude` after processing `s[start..i-1]` equals that substring's numeric value; that is
Horner's rule, provable by induction on the number of digits with base case
`magnitude = 0` for the empty run. The loop exits at the first non-digit, which is the
"until a non-digit is encountered" requirement, and it exits immediately on an empty run, which
gives `magnitude = 0` and satisfies "if no digits were read, the result is 0".

**The clamp returns the right endpoint.** Shown in section 7 from monotonicity: once
`sign * magnitude` leaves `[INT_MIN, INT_MAX]` it can never re-enter, so the correct final
answer is the endpoint it left through, and returning it early is equivalent to returning it at
the end. The two branches are tested against different bounds, which is what makes
`"-2147483648"` return `-2147483648` and not `-2147483647`: with `sign = -1` and
`magnitude = 2147483648`, the test `-magnitude < INT_MIN` is `-2147483648 < -2147483648`, false,
so no clamp fires and the exact value is returned.

**It terminates.** Every loop body increments `i`, and every loop is guarded by `i < n`, so each
loop performs at most `n` iterations and the function returns after a bounded number of steps.

**It never raises.** Every character access is guarded by `i < n` in the same boolean expression,
evaluated left to right, so `s[i]` is never reached with `i == n`.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Empty or all-whitespace input | `""`, `"   "` | `IndexError` from reading `s[0]` without a bounds check | Every loop tests `i < n` before `s[i]`; both phases fall through and `magnitude` stays `0` |
| Sign with no digits after it | `"+"`, `"-"`, `"+-12"` | Returning `None`, or looping over signs and consuming both | Phase 2 is a single `if`; phase 3 then reads zero digits and returns `sign * 0 == 0` |
| Whitespace *inside* the number | `"  +0 123"` | Skipping spaces again after the sign, or resuming digits after a gap → `123` | Phase 1 runs once, before the sign; the space at index 4 fails the digit test and ends the scan at `0` |
| Leading zeros | `"  -0012a42"` | Special-casing zeros, or treating a leading `0` as octal | Horner handles it: `0, 0, 1, 12`, then `'a'` stops the run → `-12` |
| Non-digit stop characters that look numeric | `"3.14"`, `"0-1"`, `"1337c0d3"` | Treating `'.'` as a decimal point, or scanning the rest of the string for more digits | `'.'`, `'-'` and `'c'` all simply fail `'0' <= c <= '9'`, ending the parse → `3`, `0`, `1337` |
| Overflow well past the bound | `"-91283472332"`, `"9" * 200` | Wrapping, raising, or building a 200-digit integer first | The in-loop check fires on the digit that crosses the bound and returns the endpoint immediately |
| Exactly the negative bound | `"-2147483648"` | Clamping the magnitude to `2^31 - 1` and then negating → `-2147483647` | The negative branch tests `-magnitude < INT_MIN`, which is false at exactly `2^31`, so the exact value survives |
| Exactly the positive bound, plus one | `"2147483647"` vs `"2147483648"` | Using `>=` instead of `>` and clamping a value that was in range | `magnitude > INT_MAX` is false at `2147483647` and true at `2147483648` |

---

# 14. Dry Run the Optimal Solution

Input `s = "  -042x"`, so `n = 7`.

| i | `s[i]` | phase | sign | magnitude | what happens |
| - | ------ | ----- | ---- | --------- | ------------ |
| 0 | `' '` | 1 whitespace | 1 | – | space → `i = 1` |
| 1 | `' '` | 1 whitespace | 1 | – | space → `i = 2` |
| 2 | `'-'` | 1 → 2 | 1 | – | not a space, phase 1 ends |
| 2 | `'-'` | 2 sign | **-1** | – | sign consumed once → `i = 3` |
| 3 | `'0'` | 3 digits | -1 | `0*10+0 = 0` | in range → `i = 4` |
| 4 | `'4'` | 3 digits | -1 | `0*10+4 = 4` | in range → `i = 5` |
| 5 | `'2'` | 3 digits | -1 | `4*10+2 = 42` | in range → `i = 6` |
| 6 | `'x'` | 3 → 4 | -1 | 42 | not a digit, loop exits |
| – | – | 4 stop | -1 | 42 | return `-1 * 42 = -42` |

Note that the leading zero at `i = 3` needed no special handling, and that `'x'` was inspected
exactly once and never re-examined.

Now the clamp path, `s = "2147483648"`, jumping to the last two digits:

| i | `s[i]` | magnitude before | magnitude after | `> INT_MAX`? | action |
| - | ------ | ---------------: | --------------: | ------------ | ------ |
| 8 | `'4'` | 21474836 | 214748364 | no | `i = 9` |
| 9 | `'8'` | 214748364 | **2147483648** | **yes** | return `2147483647` |

The same string with a leading `'-'` reaches `magnitude = 2147483648`, tests
`-2147483648 < -2147483648` → false, and returns `-2147483648` exactly.

---

# 15. How I Would Explain This While Coding

> "I'll write this as four blocks in the same order as the statement, sharing one index, so each
> requirement lands in exactly one place.
> First block: while I'm in bounds and looking at a space, advance. I'm comparing to a literal
> space rather than calling `isspace`, because the statement specifies the space character.
> Second block: one `if`, not a loop — if the current character is a plus or minus I record the
> sign and advance past it. A single `if` is what makes `'+-12'` come out as zero, because the
> minus then hits the digit loop and immediately fails it.
> Third block: while I'm in bounds and looking at an ASCII digit, `magnitude = magnitude * 10 +
> digit`. That's Horner's rule, and it means leading zeros need no special case at all.
> The important part is inside this loop: after each digit I check the bound. I can return
> early because appending digits only ever makes the magnitude larger, so once I'm out of range
> I'm out of range forever, and I never have to hold a 200-digit number. I check the two bounds
> separately, against the sign, because the 32-bit range isn't symmetric — if I clamped the
> magnitude at `2^31 - 1` and negated afterwards I'd get `-2147483648` wrong by one.
> Then I return sign times magnitude and ignore whatever is left. One pass, `O(n)` time,
> `O(1)` space, and the accumulator provably stays under `2^35`, so in Java or C++ this is the
> same code with a `long`."

---

# 16. How I Should Code It in an Interview

1. Write the two bounds as named constants on line one. Typing `2147483647` inline four times
   is how you end up with a typo you cannot see.
2. Write the three phases as three consecutive blocks in the statement's order, sharing `i`.
   Resist the urge to merge them into one loop with a `state` variable — it is longer, and the
   ordering guarantee stops being visible.
3. Put `i < n` **first** in every condition, before any `s[i]`. Python's `and` short-circuits
   left to right, so this is what makes `""` and `"+"` safe.
4. Say out loud that phase 2 is an `if` and not a `while`.
5. Inside the digit loop, do the accumulate, then the bound check, then the increment — and say
   why that order is forced.

Order-of-operations traps that actually bite here:

> **Skip whitespace before reading the sign, and never again afterwards.** If you skip spaces
> a second time after the sign, `"  +0 123"` returns `123` instead of `0`. If you skip them
> before *and* the sign check is inside the same loop, `"  -  42"` returns `-42` instead of `0`.

> **Check the bound after the multiply-add and before the increment.** Checking before the
> multiply-add tests a value you already know is fine and lets the *next* digit escape. Checking
> after the increment is fine in Python but is exactly one digit too late in a fixed-width
> language, where the overflow has already happened by then.

> **Clamp with the sign, not after it.** `return sign * min(magnitude, INT_MAX)` looks
> symmetric and is wrong on `"-2147483648"`. Two separate comparisons, one per sign.

> **Do not call `s.strip()` or `s.lstrip()` with no argument.** Both strip `\t`, `\n` and `\r`
> as well as spaces, which contradicts the statement. If you want the one-liner, it is
> `s.lstrip(' ')` — and note it also allocates a copy, which throws away the `O(1)` space claim
> on a 200-character input.

> **Use `'0' <= c <= '9'`, not `c.isdigit()`.** Then say why: `isdigit()` is `True` for
> characters like superscript two, which `int()` then refuses to parse — so the two "obvious"
> built-ins do not even agree with each other.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
s = "  -042"
Expected: -42
Three requirements at once: leading spaces, a negative sign, and leading zeros.
Catches skipping whitespace after the sign, and any special-casing of '0'.
```

```text
s = "  +0 123"
Expected: 0
The nastiest input in the set. If you skip whitespace a second time, or resume the digit
run after a gap, this returns 123. It also checks that '+' is consumed but does not by
itself produce a digit.
```

```text
s = "+-12"
Expected: 0
Catches a `while` loop over sign characters instead of a single `if`, and catches any code
that treats "I saw a sign" as "I am now reading a number".
```

```text
s = "words and 987"
Expected: 0
Catches searching the whole string for digits instead of parsing a prefix. The 987 is
unreachable; if your answer is 987 you did not implement `atoi`.
```

```text
s = "-91283472332"
Expected: -2147483648
The clamp. Catches wrapping, catches raising, and catches returning the raw parsed value.
In a fixed-width language it also catches accumulating into a 32-bit int.
```

```text
s = "-2147483648"
Expected: -2147483648
The asymmetry of the range. Any solution that clamps the magnitude at 2^31 - 1 and then
applies the sign returns -2147483647 here and passes every other test in this list.
```

The full battery I would run, as a table — each row is a distinct requirement:

| Input | Expected | What it pins down |
| ----- | -------: | ----------------- |
| `""` | 0 | empty string, no `IndexError` |
| `"   "` | 0 | whitespace-only, phase 3 never entered |
| `"42"` | 42 | happy path, no sign, no spaces |
| `"  -042"` | -42 | spaces + sign + leading zeros |
| `"words and 987"` | 0 | prefix parse, not a digit search |
| `"1337c0d3"` | 1337 | stops at a letter |
| `"0-1"` | 0 | stops at a sign character mid-number |
| `"3.14"` | 3 | `'.'` is a stop character, not a decimal point |
| `".1"` | 0 | stop character before any digit |
| `"+-12"` | 0 | at most one sign |
| `"  +0 123"` | 0 | whitespace is skipped only once, at the front |
| `"-91283472332"` | -2147483648 | negative clamp |
| `"2147483648"` | 2147483647 | positive clamp, one past the bound |
| `"2147483647"` | 2147483647 | exactly the bound, must **not** clamp |
| `"-2147483648"` | -2147483648 | exactly the negative bound, must **not** clamp |
| `"9" * 200` | 2147483647 | maximum length, clamp fires early and often |

---

# 18. Common Interview Mistakes

- **Using `s.strip()` or bare `s.lstrip()`.** Strips tabs and newlines too, which this
  specification does not allow, and quietly allocates a copy of the string.
- **Looping over sign characters.** A `while` in phase 2 makes `"--5"` return `5`.
- **Skipping whitespace after the sign**, so `"- 42"` returns `-42` instead of `0`.
- **Searching the whole string for the first digit.** This turns `"words and 987"` into `987`.
  It is the single most common wrong reading of the statement.
- **Parsing everything and clamping at the end.** Works in Python, is undefined behaviour or a
  silent wrap in C++/Java, and will draw the "what if I ran this in C?" follow-up. The in-loop
  check costs one comparison per digit and makes the answer language-independent.
- **Clamping the magnitude and then applying the sign**, which is off by one at exactly
  `-2147483648`. The one test case most people never write.
- **Using `>=` in the bound check**, clamping `2147483647` down to itself by accident — harmless
  here, but the same slip on the negative side turns `-2147483648` into `-2147483648`... or
  into `-2147483647`, depending on which side you wrote it. Test both bounds explicitly.
- **`c.isdigit()` instead of `'0' <= c <= '9'`.** Fine under LeetCode's alphabet, wrong in
  general, and the interviewer may well know it.
- **Forgetting `i < n` in a loop condition**, which is an `IndexError` on `""`, `"   "`, `"+"`
  and `"-"` — four of the cheapest test cases in the problem.
- **Handling leading zeros with an explicit "skip while `s[i] == '0'`" loop.** Harmless but
  redundant; Horner already does it, and the extra loop is one more place to forget `i < n`.
- **Returning `None` on the "no digits" path** because the digit branch is the only one with a
  `return`. The function must return `0`.

---

# 19. Pattern Recognition

## Main Pattern

**Single-pass finite state machine over a string, with saturating accumulation.** The states
are entered in a fixed order and never revisited, so the machine is three sequential code
blocks sharing one forward-only index, and the numeric accumulator carries a bound check.

## What clues should make me think of it?

- The statement is a **numbered list of phases** and the phrase "in this order" or equivalent
  appears. That is a specification, and specifications are implemented as state machines.
- The parse is a **prefix**: "until a non-digit is encountered", "stop at the first invalid
  character". No backtracking means no recursion and no second pass.
- There is a **fixed-width output type** with a defined behaviour on overflow (clamp, wrap, or
  error). That always means the check belongs inside the accumulation loop, not after it.
- The problem is described in terms of characters and positions rather than sets, sums or
  orderings — there is nothing to search and nothing to sort.

## When should I NOT use this pattern?

- When the grammar has **nesting or recursion** — parentheses, nested expressions, JSON. A flat
  state machine cannot count depth; you need a stack (see *Valid Parentheses*, problem 32) or a
  recursive-descent parser.
- When the decision at a character depends on **characters ahead of it**. Then you need
  lookahead or two passes, and a straight-line forward scan will not do.
- When the states are numerous and genuinely interconnected — *Valid Number* (LC 65) has enough
  transitions that an explicit table or an honest regex beats hand-written blocks.
- When the language's own parser implements *exactly* the specification you were given. Then
  call it and move on; the whole argument in section 5 was that here it does not.

## Related pattern

**Reverse Integer** (problem 53 in this list) is the same clamp problem with the parsing
removed: same asymmetric `[-2^31, 2^31 - 1]` range, same requirement to detect the breach
before it happens rather than after. If you can explain why `atoi` checks the bound inside the
digit loop, you have already explained why *Reverse Integer* checks it inside the digit-popping
loop. **Valid Number** (LC 65) is the same state-machine idea scaled up until the state variable
becomes unavoidable, and is the natural follow-up if the interviewer wants to push.

---

# 20. Interview Follow-Ups

**"Also return how many characters you consumed."**
Return `(value, i)` instead of `value`. `i` is already the answer — it is the parser's cursor —
which is a good sign the decomposition is right. This is what `strtol` does with its `endptr`,
and it is what lets you use the function inside a larger tokenizer.

**"Now support any base from 2 to 36."**
Replace the digit test with a lookup from character to digit value, reject values `>= base`, and
change `* 10` to `* base`. The bound check is unchanged in structure but the pre-multiply
threshold becomes `INT_MAX // base`. Everything else survives, which is the payoff of having
written a state machine rather than a call to `int()`.

**"What if you couldn't use a 64-bit accumulator — say the widest type you have is 32 bits?"**
Check *before* multiplying instead of after: if `magnitude > INT_MAX // 10`, or
`magnitude == INT_MAX // 10 and digit > INT_MAX % 10`, then the next step would overflow, so
clamp now. This is the standard idiom and the interviewer is usually fishing for it.

**"Make it wrap around instead of clamping, like C's `strtol` on some platforms doesn't."**
Accumulate modulo `2^32` and reinterpret the top bit as the sign. Say clearly that this is a
different specification, not a tweak — clamping and wrapping disagree on every out-of-range
input, and silently choosing one is how currency bugs happen.

**"Tabs and newlines should count as leading whitespace after all."**
One condition: `while i < n and s[i] in ' \t\n\r\f\v'`. The fact that this is a one-line change
localised to phase 1 is the concrete argument for the state machine over the brute force, where
it would mean auditing what `int()` does.

**"Handle a decimal point and return a float."**
Now the grammar has an optional fractional part and possibly an exponent, states can be entered
conditionally, and "valid" becomes a non-trivial predicate. That is *Valid Number* (LC 65), and
it is the point where an explicit transition table or a well-anchored regex starts to win over
hand-written blocks.

**"How would you test this?"**
Enumerate the requirements, not the inputs: one test per clause of the specification, plus both
range endpoints and both endpoints ± 1. Then fuzz against a reference implementation over the
permitted alphabet — which is precisely what the brute force in section 5 is good for, even
though it is a bad final answer.

---

# 21. Alternative Optimal Approach

**Anchored regex plus a clamp.**

```python
import re


class Solution:
    def myAtoi(self, s: str) -> int:
        INT_MIN, INT_MAX = -2 ** 31, 2 ** 31 - 1

        # [0-9], not \d: on str patterns \d also matches Unicode decimal digits
        # such as the Devanagari or Arabic-Indic forms.
        match = re.match(r'[-+]?[0-9]+', s.lstrip(' '))
        if match is None:
            return 0

        return max(INT_MIN, min(INT_MAX, int(match.group())))
```

- Time: **O(n)** — `re.match` is anchored at position 0, so it scans the matching prefix and
  stops; the `lstrip(' ')` copy is the only extra pass.
- Space: **O(n)**, because of that copy and because `int()` on the matched text builds a
  big integer before the clamp. Strictly worse than the state machine, which is `O(1)`.

It is correct — it agrees with the state machine on every one of the 60,000 randomised inputs
the verification script threw at it — and it is a perfectly good thing to mention as a
"here's the two-line version" aside. It is a bad thing to *offer* as your answer, for three
reasons: it hides every requirement inside a pattern the interviewer now has to decode; it
relies on `int()` for the numeric part, which is the same outsourcing problem as the brute
force; and it does not answer the "what if you only had 32-bit arithmetic?" follow-up at all.

Two details in it are load-bearing and worth knowing regardless: `re.match` anchors at the start
(`re.search` would find `987` inside `"words and 987"` and return the wrong answer), and `\d`
on a `str` pattern matches Unicode decimal digits unless you pass `re.ASCII` — which is why the
character class is written out.

**The clamp-at-the-end variant** — accumulate the whole digit run into a Python `int` and finish
with `max(INT_MIN, min(INT_MAX, sign * magnitude))` — is shorter than the shipped solution and
also correct *in Python*. It is worth writing on the board and then explicitly rejecting: it is
`O(n)` space for a 200-digit input, and it is the one version of this code that cannot be
transliterated to Java or C++ without changing its behaviour.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Four-phase forward-only state machine (spaces → one sign → digits → stop) with a
saturating bound check inside the digit loop
**Brute Force:** `lstrip(' ')`, then `int()` every prefix, keep the longest that parses, clamp
**Brute Time:** O(n²) — prefix `k` costs O(k) to slice and O(k) to parse
**Bottleneck:** Every prefix parse restarts at character 0 and rebuilds state it just deleted;
it also builds a 200-digit integer it immediately throws away
**Key Insight:** The phases are entered in a fixed order and never revisited, so one forward
index suffices; and the magnitude only grows, so the range can be decided *during* the scan
**Optimal Algorithm:** Skip `' '`; read at most one sign with a single `if`;
`magnitude = magnitude * 10 + digit` while `'0' <= c <= '9'`, returning `INT_MAX`/`INT_MIN` the
moment the bound is crossed; return `sign * magnitude`
**Optimal Time:** O(n), and in practice O(length of the consumed prefix)
**Optimal Space:** O(1) — `magnitude` provably stays below `2^35`, i.e. a `long` in Java/C++
**Invariant:** `i` never decreases, `sign` is final once written, `magnitude` is the value of
the digits read so far, and `sign * magnitude` is still inside `[-2^31, 2^31 - 1]`
**Main Edge Case:** `"  +0 123"` → `0` (whitespace is skipped once, at the front only)
**Main Coding Trap:** The range is asymmetric — check `magnitude > INT_MAX` and
`-magnitude < INT_MIN` separately, never clamp the magnitude and negate afterwards

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no Python files,
no notebooks. A search by problem title, by LeetCode slug (`string-to-integer-atoi`), by
normalised filename and by folder name turned up no implementation to compare against.

If code shows up here later, check it in this order, because each item catches a different
class of bug: (a) run it on `"-2147483648"` — the asymmetric-range bug survives every other
test; (b) run it on `"  +0 123"` and `"words and 987"` — those catch re-skipping whitespace and
searching for digits instead of parsing a prefix; (c) check that the range test is *inside* the
digit loop rather than after it, since a version that clamps at the end is Python-only; and
(d) check the digit test is `'0' <= c <= '9'` rather than `c.isdigit()`, and that the whitespace
skip names `' '` rather than calling `strip()`.
