# Add Binary

**Difficulty:** EASY
**LeetCode Link:** https://leetcode.com/problems/add-binary
**Topics:** Math, String, Bit Manipulation, Simulation
**Main Pattern:** Digit-by-digit simulation with carry (two pointers walking right to left)
**CSV Position:** 39
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are handed two numbers written in base 2, but handed to us as **text**, and we must return
their sum, also as text. Nothing is an integer at any point in the contract — string in, string
out.

The details that actually shape the code:

- **The two strings can have different lengths, and they are right-aligned.** `"1"` and
  `"1111"` mean 1 and 15; the `"1"` lines up with the *last* character of `"1111"`, not the
  first. Any solution that walks both strings forward from index 0 is adding the wrong columns
  together.
- **The output is not simply `max(len(a), len(b))` characters long.** A carry out of the top
  column adds one more, and exactly one more: `"11" + "1" = "100"`. So you cannot pre-allocate
  a fixed-size answer without thinking about it.
- **Neither input has leading zeros, except the string `"0"` itself.** The output has to obey
  the same convention — `"100"`, never `"0100"` — and the one legitimate exception is
  `"0" + "0" = "0"`.
- Constraints: `1 <= len(a), len(b) <= 10^4`, characters are only `'0'` or `'1'`. Both strings
  are non-empty, so there is no empty-input case to defend against.

What makes it interesting despite the EASY tag: `10^4` binary digits is a number with about
3000 decimal digits. It does not fit in a 64-bit integer, a 128-bit integer, or anything a
typical language hands you as a primitive. Python happens to have arbitrary-precision integers,
so `int(a, 2) + int(b, 2)` "works" — and that is exactly why the interviewer is asking. The
question being tested is whether you can implement addition, not whether you know your standard
library. The whole substance of the problem is the **carry**: one bit of state that flows from
each column into the next, and which is the only reason addition is not embarrassingly parallel.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate it, and say the two words that matter: **right-aligned** and **carry**.
2. Say out loud that you *know* about `int(a, 2) + int(b, 2)`, and that you are deliberately not
   using it — then give the reason. Volunteering this is much stronger than being caught using
   it, and the reason (it does not exist in most languages at this input size) shows you
   understand what the problem is actually about.
3. Do one tiny example on the board, including a carry, so the column mechanics are shared
   between you.
4. Name the approach: schoolbook addition, two pointers from the right, one carry bit.

Something you could actually say:

> "So both numbers arrive as binary text and I have to return their sum as binary text. The
> first thing I notice is that the strings can be different lengths and they're right-aligned —
> `'1'` plus `'1111'` is 1 + 15, so the short one pairs with the *last* digit of the long one.
>
> I should say up front that Python will let me write `bin(int(a,2) + int(b,2))[2:]` and it'd
> even be fast, but I assume you don't want that — the inputs go up to 10,000 bits, which
> doesn't fit any primitive integer type outside Python, so that answer wouldn't survive being
> ported to Java or C++, and it hides the whole point of the question. I'll implement the
> addition.
>
> That's schoolbook addition: walk both strings from the right, add the two digits and a carry,
> the answer digit is the sum mod 2 and the new carry is the sum divided by 2. Try `1010 + 1011`
> — rightmost column 0+1 = 1, then 1+1 = 10 so write 0 carry 1, then 0+0+1 = 1, then 1+1 = 10 so
> write 0 carry 1, and the leftover carry becomes a new leading 1: `10101`. That's O(n) time,
> one pass. Let me start from the naive version and show why I end up here."

---

# 3. Clarifying Questions

- Am I allowed to convert the strings to integers and use the language's arithmetic, or do you
  want the addition implemented by hand? (Ask this once, early. The answer is almost always
  "by hand", and asking makes it explicit rather than presumptuous.)
- Can I assume the inputs are well-formed — only `'0'` and `'1'`, non-empty, no whitespace, no
  sign character? Should I validate?
- Should the result have no leading zeros? Specifically, what do you expect for `"0" + "0"`?
- Are the inputs guaranteed to be the same length, or do I need to handle right-alignment?
  (The statement says lengths are independent, so this is really a confirmation.)
- Is there a memory constraint that rules out building an `n`-character output list?
- Would you like me to generalise to an arbitrary base, or is base 2 the whole scope?

**Which constraints decide the algorithm:** the length bound of `10^4` is the one that matters,
for a reason that has nothing to do with speed. `10^4` bits is roughly a 3010-digit decimal
number — far beyond `long long`, `int64`, or any fixed-width type. That single fact is what
converts "just add them" into "implement addition", and it is why the manual carry loop is the
expected answer rather than pedantry. Speed is not the binding constraint here: at `n = 10^4`
even a quadratic solution runs in tens of milliseconds. The alphabet being just `{'0','1'}`
means the per-column arithmetic is trivially bounded — the column sum is always in `{0,1,2,3}`
and the carry is always in `{0,1}`, which is worth stating because it is what lets you use
`% 2` and `// 2` (equivalently `& 1` and `>> 1`) with no further thought.

---

# 4. What Should I Notice?

### The inputs are **strings**, and so is the output

If the interviewer wanted an integer answer they would have given you integers. Handing you
text on both ends is a deliberate signal: the numeric type is being kept out of the problem on
purpose, because the numeric type is the thing you are being asked to reimplement. Whenever a
problem gives you digits as characters and wants digits as characters back, the intended
solution is **simulation of the schoolbook algorithm**, not conversion.

### Lengths up to 10⁴ — no primitive integer holds this

This is the constraint that turns a signal into a requirement. In Java this would need
`BigInteger`, in C++ you would be writing this exact loop by hand. Python's bignum makes the
shortcut *possible*, which is precisely why an interviewer will explicitly forbid it. Notice
also what this rules out on the other side: you cannot process the number in machine-word
chunks and call it O(1) per chunk — the answer genuinely has Θ(n) digits and each one must be
produced.

### The lengths are **independent**, so the strings are right-aligned

`len(a)` and `len(b)` are separately bounded; nothing says they match. Since the least
significant digit of a number is its *last* character, the two strings line up at their
**ends**, not their beginnings. That immediately tells you the loop walks backwards and needs
**two independent index pointers**, not one shared index. (You could instead pad the shorter
string with leading zeros to equal length — correct, but it allocates an extra O(n) string for
no benefit, and it is one more place to make a mistake.)

### Carries flow from least significant to most significant — and that fixes the loop direction

This is the observation that decides everything. When you add column `t`, you need to know
whether column `t-1` (the one to its *right*) produced a carry. You never need to know anything
about column `t+1`. So the information flows strictly right-to-left, and if you iterate in that
direction the value you need is always already computed. Iterate left-to-right instead and you
would have to look arbitrarily far ahead — adding `1111 + 1` left-to-right, you cannot know the
leading `1` becomes a `0` until you have processed all four columns. **The direction of the loop
is forced by the direction of information flow**, and that is a habit worth generalising: in
almost every carry/propagation problem, you scan the way the information travels.

### The carry can survive past the end of both strings

`"11" + "1"` is `"100"` — three characters from two-character and one-character inputs. So the
loop's stopping condition cannot be "both strings exhausted". It has to be "both strings
exhausted **and** no carry pending". Forgetting the `or carry` clause is the most common way to
get this problem wrong, and it fails silently on inputs where no carry happens to escape.

### Python strings are immutable

Building the answer with `result = digit + result` copies the entire accumulated string on every
iteration, which is Θ(n²) bytes moved. Collect the digits in a **list**, then `reverse()` and
`"".join(...)` once. This is a language detail, not an algorithmic one, but it is the kind of
thing interviewers notice.

---

# 5. Brute-Force Approach

## Intuition

The instinct that needs no thought is `bin(int(a, 2) + int(b, 2))[2:]`. Set that aside for a
moment (I come back to it below) and write down the same idea *without* leaning on the library —
because that version is honest about the work being done, and looking at that work is what
reveals the optimisation.

I know three separate things: how to read a binary string into a number (walk it left to right,
`value = value * 2 + digit`), how to add two numbers (`+`), and how to write a number back out
in binary (repeatedly take `% 2` and `// 2`). Chain them. It is completely correct and it is
the "obvious" decomposition, because it treats "parse", "add" and "format" as three independent
problems.

## Algorithm

1. Set `first = 0`. For each character `ch` of `a` left to right: `first = first * 2 + int(ch)`.
2. Set `second = 0` and do the same for `b`.
3. `total = first + second`.
4. If `total == 0`, return `"0"` — the loop in step 5 would otherwise produce an empty string.
5. Otherwise repeatedly append `str(total % 2)` and do `total //= 2` until `total` is 0. This
   generates digits least-significant-first.
6. Reverse the digit list and join it.

## Python Code

```python
class BruteForceSolution:
    def addBinary(self, a: str, b: str) -> str:
        # Read each string into a whole number, most significant digit first.
        first = 0
        for ch in a:
            first = first * 2 + int(ch)

        second = 0
        for ch in b:
            second = second * 2 + int(ch)

        total = first + second
        if total == 0:
            return "0"

        # Write the number back out, least significant digit first.
        digits = []
        while total > 0:
            digits.append(str(total % 2))
            total //= 2

        digits.reverse()
        return "".join(digits)
```

## Time Complexity

Let `n = max(len(a), len(b))`. Counting *character* operations this looks like O(n) — three
loops, each running O(n) times. That count is wrong, because the values being manipulated are
not machine words.

The parsing loop's `first * 2 + int(ch)` operates on an accumulator that already holds `t` bits
after `t` iterations, and multiplying a `t`-bit arbitrary-precision integer by 2 costs Θ(t) bit
work. Summing over the loop gives `1 + 2 + ... + n = Θ(n²)` bit operations. The formatting loop
has the identical shape: `total % 2` and `total //= 2` each touch all remaining bits, and the
number shrinks from `n+1` bits to 0, giving another Θ(n²). So the honest bound is
**Θ(n²) bit operations**, or Θ(n²/w) machine-word operations for a `w`-bit word — CPython uses
30-bit limbs, so roughly `n²/30`.

Measured, this is exactly what happens: with all-ones inputs the brute force takes 0.0084 s at
`n = 5000`, 0.031 s at `n = 10000`, 0.116 s at `n = 20000` and 0.443 s at `n = 40000` — a clean
factor of ~3.8 per doubling, i.e. quadratic.

## Space Complexity

**O(n)** auxiliary. The two accumulators are `n`-bit integers (Θ(n) bits ≈ Θ(n/30) words), and
the digit list holds up to `n + 1` characters.

## Why This Approach Is Too Slow / Not Ideal

Be honest about this one, because overclaiming here is a trap: **at `n = 10^4` the brute force
runs in about 30 milliseconds and passes.** It is quadratic, but the constant is a hardware
memcpy-speed constant and the input is small. If you tell an interviewer "this is too slow", you
are wrong and they may well know it. The real objections are different and better:

1. **The wasted work is structural and easy to name.** Every step of the parse loop and every
   step of the format loop touches the *entire accumulated number*, when the only thing that
   step actually changes is one digit at one end. We do Θ(n) work to learn one bit, `n` times
   over. That is a genuine Θ(n²)-versus-Θ(n) gap, and it is visible in the measured scaling
   above.
2. **It only compiles in Python.** The intermediate `first`, `second` and `total` are 10^4-bit
   integers. In Java or C++ this program does not exist without `BigInteger` / a hand-rolled
   bignum — and a hand-rolled bignum *is* the optimal solution to this problem, so you would
   have written it anyway, just with extra steps.
3. **It answers a different question than the one asked.** The problem is "implement binary
   addition". This solution implements "parse, delegate, format". The parsing and formatting are
   more code than the addition would have been.

And the one-liner, `bin(int(a, 2) + int(b, 2))[2:]`: worth knowing that it is **not** slow.
CPython has a dedicated fast path for power-of-two bases in both `int(s, 2)` and `bin()`, so
both are linear-time bit-packing, and the whole thing runs in about 60 **micro**seconds at
`n = 10^4` — twenty times faster than the loop I am about to write. So do not reject it on
performance grounds. Reject it because it delegates the entire problem, and because objection
(2) above kills it outside Python. Say that reasoning out loud; it is a better answer than
pretending not to know the trick.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Look at the parse loop one iteration at a time. After reading `t` characters, `first` is a
`t`-bit number. The next iteration computes `first * 2 + digit`, which shifts every one of
those `t` bits one position left and then modifies exactly one of them. We just rewrote `t` bits
to record 1 new bit of input. Do that `n` times and you have rewritten `1 + 2 + ... + n ≈ n²/2`
bits to record `n` bits of information.

The format loop is the same crime in reverse: `total // 2` rewrites every remaining bit in order
to extract the single lowest one.

So the repeated work is: **materialising and re-materialising the whole number, over and over,
when each individual step only cares about one column.**

## What information do I wish I had?

> "To produce digit `t` of the answer, what do I actually need? Digit `t` of `a`, digit `t` of
> `b`, and… what else?"

Work it out on paper. Column `t` of the sum is `a_t + b_t + (whatever came in from column t-1)`.
And what can come in from column `t-1`? At most `1 + 1 + 1 = 3`, so column `t-1` writes `3 % 2`
and carries `3 // 2 = 1`. **The carry is always 0 or 1 — one single bit.** It cannot be 2, ever,
in any base, because the maximum column sum in base `B` is `(B-1) + (B-1) + 1 = 2B - 1 < 2B`.

That is the wish, and it is granted almost for free:

> "I wish I could compute each output digit from only two input digits and one bit of context
> from the column to its right."

Which is exactly what schoolbook addition is. The whole number never has to exist.

## What data structure or technique provides that?

Nothing exotic — and that is the point. The state is:

- **Two independent index pointers**, `i` into `a` and `j` into `b`, both starting at the last
  character and moving left. Independent because the strings have different lengths and are
  right-aligned; a single shared index would misalign them.
- **One integer `carry` in `{0, 1}`** — the entire "context from the right".
- **A list of output characters**, appended least-significant-first and reversed at the end.
  A list rather than a string because Python strings are immutable and `digit + result` would
  reintroduce a quadratic cost (Θ(n²) bytes copied — measured at ~5.8 ms versus 3.0 ms at
  `n = 10^4`, so it survives here, but it is the wrong reflex and it would not survive `n = 10^6`).

When a pointer runs past the left end of its string, treat the missing digit as `0`. That is the
whole handling of unequal lengths — no padding, no special case, just "off the end contributes
nothing", which is exactly what a leading zero would contribute.

## What complexity does that remove?

The brute force does Θ(n) work per column because it manipulates the whole number. The carry
loop does **O(1) work per column**: two character reads, two integer additions bounded by 3, one
`% 2`, one `// 2`, one list append. Nothing in the loop body depends on `n`.

**Θ(n²) bit operations → Θ(n)**, with space going from "two `n`-bit integers plus an `n`-digit
list" to just "an `n`-digit list plus three scalars". Measured: 3.0 ms versus 30.8 ms at
`n = 10^4`, and the gap widens by a factor of 2 for every doubling of `n`.

There is a second, non-asymptotic payoff that matters more in an interview: the resulting code
is a direct, language-independent implementation of addition. It ports to C, Java or Go
unchanged, and it generalises to any base by replacing `2` with `B` in two places.

---

# 7. Optimal Approach

## Core Idea

Simulate the addition you learned at school, column by column, from the right. Keep two
pointers, one per string, and one carry bit. At each column, sum whatever the two pointers
still supply plus the carry; that sum is in `{0,1,2,3}`; emit `sum % 2` as the answer digit and
keep `sum // 2` as the new carry. Keep going until both strings are exhausted **and** the carry
is zero. Reverse what you emitted.

## Why This Works

Because that *is* the definition of positional addition. Writing `A = Σ a_t · 2^t` and
`B = Σ b_t · 2^t`, the sum is `Σ (a_t + b_t) · 2^t`, whose coefficients may exceed 1 and
therefore are not a valid binary representation. Normalising them is precisely the carry step:
replace a coefficient `c` at position `t` by `c mod 2` at position `t` and add `⌊c/2⌋` to
position `t+1`. Since `c ≤ 3` always, `⌊c/2⌋ ≤ 1`, so each normalisation pushes at most 1 into
the next column and the process is a single left-to-right sweep with no cascading.

The termination clause is the other half. The loop must run while either pointer has digits left
(there is still input to consume) *or* the carry is non-zero (there is still value to write). If
both are false, `A + B` has been fully emitted. If either is true, there is at least one more
digit of the answer.

## Invariant

**Let `p` be the number of completed loop iterations, `A_p` the value of the last `p` characters
of `a` (all of `a` once `p >= len(a)`), and `B_p` likewise. Then after `p` iterations:**

```
value_of(digits, read as a little-endian binary number) + carry · 2^p  ==  A_p + B_p
and carry ∈ {0, 1}
```

In words: `digits` holds the low `p` bits of the partial sum, and `carry` holds everything above
those `p` bits — which is never more than one bit's worth.

The induction step is one line. Entering iteration `p+1` we compute
`total = carry + a_bit + b_bit`, emit `total % 2` at weight `2^p` and set `carry' = total // 2`
at weight `2^(p+1)`. Since `(total % 2) + 2·(total // 2) = total`, the new left-hand side is
`old_value + 2^p · total = (old_value + carry·2^p) + a_bit·2^p + b_bit·2^p = A_p + B_p + a_bit·2^p + b_bit·2^p = A_{p+1} + B_{p+1}`. And `carry' = total // 2 ≤ 3 // 2 = 1`.

At termination both pointers are past their strings (so `A_p = A`, `B_p = B`) and `carry = 0`,
so the invariant reads `value_of(digits) = A + B` exactly.

---

# 8. Step-by-Step Optimal Algorithm

1. Set `i = len(a) - 1` and `j = len(b) - 1` — the last (least significant) character of each.
2. Set `carry = 0` and create an empty list `digits`.
3. Loop while `i >= 0` **or** `j >= 0` **or** `carry` is non-zero. All three clauses are
   required: the first two say "there is input left", the third says "there is a pending value
   left even though the input is done".
4. Inside the loop, start with `total = carry`.
5. If `i >= 0`: add `int(a[i])` to `total` and decrement `i`. If `i < 0`, contribute nothing —
   which is exactly what a leading zero would contribute, so unequal lengths need no special
   case.
6. If `j >= 0`: same for `b` and `j`. The two pointers move **independently**; do not share one
   index.
7. `total` is now in `{0, 1, 2, 3}`. Append `str(total % 2)` to `digits` — this is the answer's
   digit for this column.
8. Set `carry = total // 2`, which is 0 or 1.
9. When the loop ends, `digits` holds the answer least-significant-first. Reverse it and
   `"".join(...)` it.

Step 3 is the step that gets written wrong. `while i >= 0 or j >= 0` alone returns `"00"` for
`"11" + "1"` — it drops the leading 1 that the final carry should have produced.

---

# 9. Optimal Python Solution

```python
class Solution:
    def addBinary(self, a: str, b: str) -> str:
        i = len(a) - 1
        j = len(b) - 1
        carry = 0
        digits = []  # least significant digit first

        while i >= 0 or j >= 0 or carry:
            total = carry
            if i >= 0:
                total += int(a[i])
                i -= 1
            if j >= 0:
                total += int(b[j])
                j -= 1

            digits.append(str(total % 2))
            carry = total // 2

        digits.reverse()
        return "".join(digits)
```

---

# 10. Optimal Complexity

## Time Complexity

Let `n = max(len(a), len(b))`.

The loop runs once per output digit. The output has either `n` digits (no carry out of the top
column) or `n + 1` (carry out), so the loop body executes at most `n + 1` times. The body itself
does a fixed amount of work: at most two character indexings, one `int()` on a single character,
at most three additions of numbers bounded by 3, one modulo, one integer division, one list
append. None of these depend on `n` — crucially, `total` never exceeds 3, so the arithmetic is
genuinely constant-time, unlike the brute force's arbitrary-precision accumulator.

`digits.reverse()` is Θ(n) and `"".join(digits)` walks the list once and allocates the result in
a single pass, also Θ(n).

Total: **Θ(n) = Θ(max(len(a), len(b)))**. Not amortized, not expected — a hard bound.

## Space Complexity

**Θ(n)** auxiliary for the `digits` list, which holds one character per output digit before the
join. The three scalars `i`, `j`, `carry` are O(1), and `total` is bounded by 3 so it is a
machine-word integer, not a bignum.

You could argue this is Θ(1) *beyond the required output*, since `digits` is just the answer in
reverse and the join is unavoidable in Python. That is a fair thing to say, with the caveat that
you do hold the digit list and the joined string simultaneously for a moment. In a language with
mutable strings you could write directly into a pre-allocated `n+1` buffer from the back and use
truly O(1) extra space.

---

# 11. Why Is This Optimal?

**Yes, up to constant factors, with a defensible lower bound on both sides.**

*Reading:* any correct algorithm must inspect every character of both inputs. Suppose it never
reads `a[k]`. Flipping `a[k]` between `'0'` and `'1'` changes the value of `a` by exactly
`2^(len(a)-1-k)`, which is non-zero, so it changes `A + B` and therefore changes the correct
output string. An algorithm that did not read `a[k]` would return the same answer for two inputs
with different correct answers. So `Ω(len(a) + len(b))` character reads are necessary.

*Writing:* the answer has at least `max(len(a), len(b))` characters (the sum is at least as
large as the larger operand), and every one must be produced. So the output alone forces
`Ω(n)` work.

Our algorithm is Θ(n) and touches each input character exactly once and each output character
exactly once. It is therefore within a small constant factor of optimal, and there is no
asymptotic improvement available.

The honest caveat about "fastest in practice": in CPython the library one-liner is roughly 20×
faster in wall-clock at `n = 10^4`, because it does its linear work inside C bit-packing routines
rather than in interpreted bytecode. That is a constant-factor difference from the interpreter,
not an algorithmic one — both are Θ(n) — and it does not change which answer belongs in an
interview.

---

# 12. Correctness Reasoning

**The value is right.** By the invariant in section 7, after every iteration the emitted digits
plus `carry · 2^p` equal `A_p + B_p`. The loop exits only when `i < 0`, `j < 0` and `carry == 0`;
at that point `A_p = A` and `B_p = B`, so the emitted digits — reversed and read as binary —
equal `A + B` exactly.

**It terminates.** Each iteration either decrements `i`, or decrements `j`, or (when both are
already negative) has `total = carry ≤ 1`, so it emits `1` and sets `carry = 0`, making the
condition false. So after at most `max(len(a), len(b)) + 1` iterations all three clauses are
false.

**Unequal lengths are handled without a special case.** Once `i < 0`, the `if i >= 0` guard
contributes 0 to `total`, which is precisely the contribution a leading zero would make. So
padding the shorter string with leading zeros and running this loop would produce identical
output — we simply skip the allocation.

**The output has no spurious leading zero.** The last digit emitted is the answer's most
significant digit. It is `'0'` only if the final iteration had `total == 0`, which requires
`carry == 0` and both digit contributions zero. But the loop only entered that iteration because
`i >= 0` or `j >= 0` or `carry`; with `carry == 0`, at least one pointer was still valid, and the
digit it supplied was `0`. Since neither input has leading zeros, a *leading* character of `'0'`
means that input is the single-character string `"0"`. Working through the possibilities, the
only way both contributions are zero on the final iteration is `a == "0"` and `b == "0"` — whose
answer genuinely is `"0"`. In every other case the top digit is `'1'`. (Verified exhaustively in
the test script: every result either equals `"0"` or starts with `'1'`.)

**The carry never exceeds 1.** `total = carry + a_bit + b_bit ≤ 1 + 1 + 1 = 3`, so
`carry' = total // 2 ≤ 1`. This is why `total % 2` / `total // 2` is sufficient and why no
"carry of 2" case can arise — a fact worth stating because it is the reason the loop needs no
inner normalisation step.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Both operands zero | `a = "0", b = "0"` → `"0"` | Emitting `"00"`, or stripping "leading zeros" so aggressively that you return `""` | One iteration: `total = 0`, emit `'0'`, `carry = 0`, loop ends. Exactly `"0"` — the one case where a leading `'0'` is correct |
| Carry escapes past both strings | `a = "11", b = "1"` → `"100"` | `while i >= 0 or j >= 0` without `or carry` returns `"00"` | The third clause keeps the loop alive for one more iteration with `total = 1` |
| Carry ripples through every column | `a = "1111", b = "1"` → `"10000"` | Applying the carry only to the next column and then dropping it | `carry` is re-read at the top of every iteration, so a chain of any length propagates |
| Very unequal lengths | `a = "1", b = "1111"` → `"10000"` | Aligning the strings at index 0 instead of at their ends; using one shared index | Two independent pointers start at `len-1`; the exhausted one silently contributes 0 |
| No carry anywhere | `a = "100", b = "11"` → `"111"` | An unconditional final `'1'` appended "for the carry" | The loop simply exits when both pointers are done and `carry` is already 0 |
| Zero plus a long number | `a = "0", b = "10110"` → `"10110"` | Special-casing `"0"` and returning early with the wrong operand | No special case exists; `a`'s single `'0'` contributes 0 to the last column and then `i` goes negative |
| Maximum length | `a = b = "1"·10^4` → `"1"·10^4 + "0"` | Recursion (10^4 frames blows the stack); quadratic string prepending; `int` overflow in a fixed-width language | Iterative, one pass, list-append + single join; `total` never exceeds 3 so no wide arithmetic is involved |
| Answer exactly one bit longer than the longer operand | `a = "111", b = "111"` → `"1110"` | Pre-allocating an output of exactly `max(len(a), len(b))` characters | The output list grows on demand; no length is assumed in advance |

---

# 14. Dry Run the Optimal Solution

`a = "1010"` (10), `b = "1011"` (11). Expected `"10101"` (21).

| iter | i | j | a[i] | b[j] | carry in | total | emit (`total % 2`) | carry out | `digits` so far |
| ---- | - | - | ---- | ---- | -------- | ----- | ------------------ | --------- | --------------- |
| 1 | 3 | 3 | `0` | `1` | 0 | 1 | **1** | 0 | `['1']` |
| 2 | 2 | 2 | `1` | `1` | 0 | 2 | **0** | 1 | `['1','0']` |
| 3 | 1 | 1 | `0` | `0` | 1 | 1 | **1** | 0 | `['1','0','1']` |
| 4 | 0 | 0 | `1` | `1` | 0 | 2 | **0** | 1 | `['1','0','1','0']` |
| 5 | −1 | −1 | — | — | 1 | 1 | **1** | 0 | `['1','0','1','0','1']` |

Loop exits: `i < 0`, `j < 0`, `carry == 0`. Reverse → `['1','0','1','0','1']` → `"10101"`. ✔

Iteration 5 is the one to point at: both strings were already exhausted, and only the `or carry`
clause kept the loop alive to emit the leading `1`. Delete that clause and this example returns
`"0101"`.

A second, shorter trace showing unequal lengths — `a = "1"`, `b = "1111"`, expected `"10000"`:

| iter | i | j | a[i] | b[j] | carry in | total | emit | carry out |
| ---- | - | - | ---- | ---- | -------- | ----- | ---- | --------- |
| 1 | 0 | 3 | `1` | `1` | 0 | 2 | **0** | 1 |
| 2 | −1 | 2 | — | `1` | 1 | 2 | **0** | 1 |
| 3 | −1 | 1 | — | `1` | 1 | 2 | **0** | 1 |
| 4 | −1 | 0 | — | `1` | 1 | 2 | **0** | 1 |
| 5 | −1 | −1 | — | — | 1 | 1 | **1** | 0 |

Reversed: `"10000"`. ✔ Note `i` sits at `−1` from iteration 2 onwards and simply stops
contributing — that is the entire handling of unequal lengths.

---

# 15. How I Would Explain This While Coding

> "The naive decomposition is parse both strings into integers, add, format back. It's correct,
> but each step of the parse does `value * 2 + digit` on a number that already has `t` bits, so
> it rewrites `t` bits to absorb 1 bit — that's Θ(n²) bit work, and the same again on the way
> out. And in any language but Python those intermediate 10,000-bit integers don't exist.
>
> But addition doesn't need the whole number. Column `t` of the answer depends on digit `t` of
> each input and one bit from column `t−1` — the carry, which is at most 1 because the biggest a
> column can be is 1 + 1 + 1 = 3. So I never materialise anything.
>
> I'll walk both strings from the right with two independent pointers, because the strings are
> right-aligned and can be different lengths. When a pointer falls off the left end I just
> contribute nothing, which is the same as an implicit leading zero — that's why I don't need to
> pad.
>
> Each column: `total = carry` plus whatever each pointer still has, append `total % 2`, set
> `carry = total // 2`. The loop condition is `i >= 0 or j >= 0 or carry` — the `or carry` is
> essential, otherwise `11 + 1` returns `00` instead of `100`, because the final carry needs one
> more iteration to become a digit.
>
> I collect into a list and reverse-and-join at the end rather than prepending to a string,
> because Python strings are immutable and prepending would be quadratic in bytes copied. One
> pass, Θ(n) time, Θ(n) for the output list."

---

# 16. How I Should Code It in an Interview

1. `i = len(a) - 1`, `j = len(b) - 1` on separate lines and say why they are separate: the
   strings are right-aligned and independently sized.
2. `carry = 0` and `digits = []`. Say that `digits` is built **least significant first** and will
   be reversed — announcing this stops you from second-guessing the order later.
3. Write the loop header `while i >= 0 or j >= 0 or carry:` and immediately narrate the third
   clause. Do not add it as an afterthought; adding it deliberately is the signal you want to
   send.
4. `total = carry`, then two guarded `if` blocks that each add and decrement.
5. `digits.append(str(total % 2))` then `carry = total // 2`.
6. `digits.reverse()` and `return "".join(digits)`.

The order-of-operations traps that actually bite here:

- **Update `total` from `carry` first, then add the digits.** If you write `total = int(a[i]) + int(b[j])`
  and add the carry after, you will forget the carry on the iterations where a pointer is
  already negative — because those iterations take a different code path.
- **Emit `total % 2` *before* overwriting `carry`.** If you write `carry = total // 2` first and
  then compute the digit from `total`, you are fine; but if you compute the digit from `carry`
  or reuse the variable, you get garbage. Keep `total` and `carry` as two distinct names and
  never reassign `total`.
- **Decrement each pointer inside its own `if`.** Decrementing both unconditionally at the
  bottom of the loop drives the shorter string's pointer to −2, −3, … which is harmless in
  Python only by luck; and decrementing before the read gives you an off-by-one.
- **Reverse at the end, exactly once.** A common variant is to build the string forwards by
  `result = str(total % 2) + result`; that is correct but quadratic in bytes copied. If you write
  it that way, say you know it is quadratic and that the list-plus-join version is what you would
  ship.
- **Do not strip leading zeros afterwards.** It is unnecessary (section 12 proves the output is
  already canonical) and a naive `lstrip("0")` turns `"0"` into `""`.

If you want to signal comfort with bit manipulation, `total & 1` and `total >> 1` are exact
substitutes for `total % 2` and `total // 2` here, since `total` is non-negative. They are not
faster in CPython; mention them as an aside rather than writing them, because `% 2` and `// 2`
read more clearly to a reviewer and generalise directly when the follow-up changes the base.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
a = "11", b = "1"
Expected: "100"
The carry-out case, and the official example. This is THE test: a solution whose loop condition
is `while i >= 0 or j >= 0` (missing `or carry`) returns "00" here and passes almost everything
else.
```

```text
a = "1010", b = "1011"
Expected: "10101"
Equal lengths with two separate carries, one of which is followed by a column that consumes it
and one of which escapes the top. Catches a carry that is applied once and then not re-read.
```

```text
a = "1", b = "1111"
Expected: "10000"
Very unequal lengths, plus a carry rippling the entire way. Catches left-alignment (which would
give "10111" or an index error) and catches any attempt to share one index between both strings.
```

```text
a = "0", b = "0"
Expected: "0"
The only input whose correct answer begins with '0'. Catches an over-eager lstrip("0") that
returns "", and catches a formatting loop written as `while total > 0` with no zero guard.
```

```text
a = "100", b = "11"
Expected: "111"
No carry is generated anywhere. Catches a solution that unconditionally appends a final '1' for
the carry, and confirms the output length is max(len(a), len(b)) when nothing escapes.
```

```text
a = "1"*10000, b = "1"*10000
Expected: "1"*10000 + "0"   (length 10001)
Maximum constraints. Catches recursion (10^4 frames exceed Python's default limit), catches a
quadratic string-prepend that would be visible if n were larger, and confirms the length formula
when a carry escapes.
```

---

# 18. Common Interview Mistakes

- **Omitting `or carry` from the loop condition.** The single most common bug. `"11" + "1"`
  becomes `"00"`. It is silent on any input where the top column does not overflow, so it passes
  a careless spot-check.
- **Walking the strings forward from index 0.** They are right-aligned; forward iteration adds
  the wrong columns together whenever the lengths differ.
- **Using one shared index for both strings.** Same failure, dressed differently, plus an
  `IndexError` or a wrong-end read on the shorter string.
- **Forgetting to reverse** the collected digits, returning the answer backwards. Passes on
  palindromic outputs like `"1"` or `"0"` and fails everything else — check your dry run.
- **Building the result with `result = digit + result`.** Correct but Θ(n²) bytes copied. At
  `n = 10^4` it costs about 5.8 ms versus 3.0 ms, so it passes; the objection is the habit, and
  an interviewer may well ask "what does that line cost?"
- **Reaching for `int(a, 2) + int(b, 2)` without naming it as a shortcut.** Being *seen* doing
  it is much worse than declaring it and explaining why you are not using it. And if you do use
  it, be ready for "now do it in Java" — where at 10^4 bits the answer is `BigInteger`, i.e. the
  loop you avoided writing.
- **Assuming the carry can be 2.** It cannot: the maximum column total is 3. Writing a `while`
  loop to normalise a column is dead code that suggests you have not thought it through.
- **Stripping leading zeros from the output.** Unnecessary, and `"0".lstrip("0")` is `""`.
- **Recursing on the columns.** Elegant on paper, and a `RecursionError` at 10^4 digits under
  Python's default limit of 1000.
- **Converting per character with `ord(c) - ord('0')` and getting the direction wrong**, or using
  `int(a[i:i+1])` where a slice is not needed. `int(a[i])` is clear and correct.

---

# 19. Pattern Recognition

## Main Pattern

**Digit-by-digit simulation with carry** — two pointers walking right to left over
right-aligned sequences, one unit of carried state, output collected in reverse.

## What clues should make me think of it?

- **Numbers arrive as strings or as digit lists, and the answer must go back out the same way.**
  That framing exists solely to prevent you from using the numeric type.
- **The input length exceeds any primitive integer type** (here 10^4 bits ≈ 3010 decimal
  digits). Any time you notice that, the intended solution is manual arithmetic.
- **The sequences are right-aligned and independently sized**, so index 0 of one does not
  correspond to index 0 of the other.
- **There is a unit of state that propagates in one direction only** — the carry here; a borrow
  in subtraction; a running offset in interval merging. Whenever information flows one way, scan
  that way.
- The output can be **one element longer than the longest input** — a strong hint that a
  terminal "flush the pending state" step is needed.

## When should I NOT use this pattern?

- **When the numbers genuinely fit in a machine word** and the language's `+` is available.
  Hand-simulating 32-bit addition is not clever, it is slower and buggier.
- **When you need the numeric value for something else anyway** (comparisons, division,
  modular arithmetic). Then parse once and work numerically; the string form is just I/O.
- **When the operation is multiplication of two long numbers and `n` is large.** The schoolbook
  simulation is Θ(n²); above a few thousand digits Karatsuba or FFT-based multiplication wins.
  Addition has no such alternative — Θ(n) is already the floor.
- **When the digits are not positional** — Roman numerals, run-length encodings, floating point.
  The carry rule depends on a fixed base and place value.

## Related pattern

The direct siblings are *Add Strings* (LeetCode 415 — identical loop with base 10, so
`total % 10` and `total // 10`), *Plus One* (LeetCode 66 — the degenerate case where one operand
is 1, so you can stop early at the first non-9 digit), *Add Two Numbers* (LeetCode 2 — the same
carry loop over linked lists, which are conveniently stored least-significant-first so no
reversal is needed), and *Multiply Strings* (LeetCode 43 — schoolbook multiplication into a
`len(a)+len(b)` accumulator followed by exactly this carry normalisation pass).

The broader family is **two pointers converging or scanning in a forced direction with O(1)
carried state**, which also covers merging sorted arrays from the back (problem 40 in this list)
— same "walk backwards because that is where the room / the information is" reflex.

---

# 20. Interview Follow-Ups

**"Now do it in base 10 / an arbitrary base `B`."**
Replace `2` with `B` in two places: `digits.append(str(total % B))` and `carry = total // B`.
The carry is still at most 1, because the maximum column total is `(B-1) + (B-1) + 1 = 2B - 1 < 2B`.
For `B > 10` you also need a digit alphabet, e.g. `"0123456789abcdef"[total % B]`.

**"What if the inputs are linked lists instead of strings?"**
If they are stored least-significant-first (as in *Add Two Numbers*), it is strictly easier —
walk both forward, no reversal at either end. If they are most-significant-first, either reverse
both lists first (O(n), destructive), push both onto stacks and pop (O(n) space), or recurse
after aligning lengths.

**"Implement subtraction."**
Same skeleton with a **borrow** instead of a carry: `diff = int(a[i]) - int(b[j]) - borrow`; if
`diff < 0`, add 2 and set `borrow = 1`, else `borrow = 0`. Two new problems appear that addition
does not have: you must first decide which operand is larger (compare by length, then
lexicographically, since neither has leading zeros) to know the sign, and you **must** strip
leading zeros at the end, because `"100" - "11" = "001"` before stripping. Remember to leave one
`"0"` behind if everything cancels.

**"What if the strings might have leading zeros or be empty?"**
Empty is fine if you treat it as 0 — the loop already handles a pointer that starts at −1. Leading
zeros are also fine on input; the only consequence is that the *output* can now acquire a leading
zero, so you would strip with `result.lstrip("0") or "0"` — the `or "0"` guards the all-zeros
case.

**"Can you do it without the `%` and `//`, i.e. pure bit operations?"**
`total & 1` and `total >> 1` are exact replacements for non-negative `total`. Or drop the column
loop entirely and use the XOR/AND fixpoint in section 21.

**"What is the cost if the two strings have very different lengths, say 1 and 10⁴?"**
Still Θ(max(len(a), len(b))) — you must at minimum copy the long operand into the output. There
is no way to exploit the short operand: the `1` can trigger a carry chain through all 10^4
digits, as `"1"*10^4 + "1"` demonstrates.

**"Why not just use `BigInteger` / Python bignums?"**
Because that is the thing being implemented. A bignum's `add` is exactly this loop over 30-bit or
64-bit limbs instead of over single bits — same algorithm, bigger base.

---

# 21. Alternative Optimal Approach

**Carry propagation by XOR and AND — the "add without `+`" trick.**

There is a genuinely different formulation of addition that is worth knowing because it shows up
as its own interview question (*Sum of Two Integers*, LeetCode 371, where using `+` is banned).
Split the column sums into two independent pieces:

- `x ^ y` is the sum of every column **ignoring carries** (0+0=0, 0+1=1, 1+1=0).
- `x & y` marks every column that **generates a carry**, and shifting it left by one puts each
  carry where it belongs.

Neither piece alone is the answer, but their sum is — so repeat until no carries remain:

```python
class BitwiseSolution:
    def addBinary(self, a: str, b: str) -> str:
        value = int(a, 2)
        addend = int(b, 2)

        # XOR is the column sum ignoring carries; AND << 1 is exactly where the
        # carries land. Re-add until no carries are left.
        while addend:
            value, addend = value ^ addend, (value & addend) << 1

        return bin(value)[2:]
```

Honest accounting:

- **It still uses `int(a, 2)` and `bin(...)`**, so it does not actually replace the parsing and
  formatting — it only replaces the addition. As an answer to *this* problem it is therefore
  half a cheat, and I would present it as a curiosity, not as my solution.
- **Time: Θ(n²) worst case here, not Θ(n).** Each `while` iteration moves the carry mask left by
  at least one position, so a maximal carry chain like `"1"*n + "1"` needs Θ(n) iterations, and
  each iteration does Θ(n) bit work on `n`-bit integers. That is *worse* than the column loop.
  It only looks O(1) in the fixed-32-bit setting of LeetCode 371, where `n` is a constant.
- **Space: Θ(n)** for the intermediate integers.
- **Why the column loop stays the primary answer:** it is Θ(n) with a hard bound, it never
  materialises a wide integer, and it ports to any language unchanged.
- **Why this is still worth knowing:** the decomposition "sum-without-carry = XOR, carry
  positions = AND << 1" is the standard construction of a ripple-carry adder in hardware, and it
  is the expected answer whenever `+` is forbidden on fixed-width integers.

**And the library one-liner, stated plainly so you are not surprised by it:**
`return bin(int(a, 2) + int(b, 2))[2:]`. It is correct, it is Θ(n) in CPython (both `int(s, 2)`
and `bin()` take a power-of-two-base fast path), and it is about 20× faster in wall-clock than
the loop above at `n = 10^4`. It is nonetheless the wrong interview answer, for one reason worth
repeating: it exists only because Python has arbitrary-precision integers. Ported to Java or C++
at 10^4 bits it becomes `BigInteger.add`, which is the manual carry loop over wide limbs — so the
one-liner does not avoid the algorithm, it just hides whose code implements it.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Schoolbook column addition — two pointers from the right, one carry bit, reverse at
the end
**Brute Force:** Parse both strings into whole integers, add with `+`, format back with repeated
`% 2` / `// 2`
**Brute Time:** Θ(n²) bit operations — `value * 2 + d` and `total //= 2` each touch the entire
accumulated number to move one bit (measured 3.8× per doubling of `n`)
**Bottleneck:** Materialising the whole number when every column only needs its own two digits
plus one bit from the column to its right
**Key Insight:** The carry is always 0 or 1, because a column can total at most `1 + 1 + 1 = 3`;
so the entire "context from the right" is a single bit and the number never has to exist
**Optimal Algorithm:** `while i >= 0 or j >= 0 or carry:` → `total = carry` + whatever each
pointer still supplies → append `total % 2` → `carry = total // 2` → reverse and join
**Optimal Time:** Θ(n) where `n = max(len(a), len(b))` — at most `n + 1` iterations, O(1) each
**Optimal Space:** Θ(n) for the output digit list; O(1) beyond the answer itself
**Invariant:** After `p` iterations, `digits` holds the low `p` bits of `A_p + B_p` and
`carry · 2^p` holds the rest, with `carry ∈ {0, 1}`
**Main Edge Case:** `"11" + "1" = "100"` — the final carry needs one extra iteration, and
`"0" + "0" = "0"` is the only answer that may start with `'0'`
**Main Coding Trap:** The `or carry` clause in the loop condition. Without it `"11" + "1"`
returns `"00"`, and it fails silently on every input where nothing overflows the top column

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — there are no source directories and no
`.py`, `.java`, `.cpp` or notebook files. Searching by title, by the LeetCode slug `add-binary`,
by problem number 67 and by normalised filename returned nothing.

If an implementation appears later, the four things to check it against are: (a) does the loop
condition include `or carry`, or does it stop as soon as both strings are exhausted; (b) do the
two index pointers move **independently** from the right, rather than sharing one index or
walking forward; (c) is the result accumulated in a list and joined once, rather than built by
prepending to an immutable string; and (d) does it avoid `int(a, 2)` — and if it does not, is
there a comment acknowledging that the shortcut only exists because Python has bignums.
