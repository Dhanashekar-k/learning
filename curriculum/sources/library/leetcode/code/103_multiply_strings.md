# Multiply Strings

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/multiply-strings
**Topics:** Math, String, Simulation
**Main Pattern:** Grade-school multiplication into a place-value digit array (`i + j + 1`)
**CSV Position:** 103
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We get two non-negative integers written as **strings of decimal digits**, `num1` and `num2`,
each up to 200 characters, and we must return their product, also as a string. The statement
adds one rule that defines the whole exercise:

> **You must not use any built-in BigInteger library or convert the inputs to integer directly.**

In Python that restriction bites harder than in most languages, because Python's `int` **is** an
arbitrary-precision integer type. `return str(int(num1) * int(num2))` is a correct, one-line
Python program and an automatic fail — it is exactly the BigInteger library the problem forbids.
So the task is: **implement long multiplication yourself, over digits.**

The details that matter:

- **Inputs are canonical.** "Neither contains leading zeros except `"0"` itself" means `num1`
  is either the single character `"0"` or a string whose first character is `1`–`9`. There is no
  `"007"` to normalise, and `num1 == "0"` is a complete test for "this operand is zero".
- **The output must be canonical too.** `"2" * "3"` is `"6"`, not `"06"`. Every intermediate
  representation we build will be fixed-width, so stripping leading zeros correctly — without
  stripping the answer away entirely — is a real step, not an afterthought.
- **Lengths up to 200** means the product can be up to 400 digits. Nothing here fits in a 64-bit
  integer, which is the point: no shortcut through machine arithmetic exists at any stage except
  on individual digits.
- **Digits only.** No sign, no decimal point, no whitespace.

What makes it hard: nothing conceptual. Everybody knows how to multiply on paper. The difficulty
is entirely **index discipline** — deciding which array slot a given pair of digits contributes
to, and getting carries and the zero case right. It is a problem about being precise, and the
two things that sink most attempts are the position formula and the string `"0"`.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate the input and output types, and say the restriction out loud so the interviewer knows
   you are not going to reach for `int()`.
2. Ask what counts as "converting to an integer" — decoding a *single character* to 0–9 is
   unavoidable and universally allowed; parsing the whole operand is not.
3. Do `12 × 34` on the board the way you did in school, and point at where the digits land.
4. Name the size of the answer before writing anything: at most `m + n` digits.

Something you could actually say:

> "So both numbers arrive as digit strings, up to 200 characters, and I have to return the
> product as a string without parsing them into integers. In Python that means I can't write
> `int(num1) * int(num2)` — Python's `int` is precisely the BigInteger the problem is banning.
> I'll assume decoding one character to its digit value with `ord(c) - ord('0')` is fine, since
> otherwise no arithmetic is possible at all; shout if you disagree.
>
> Let me do 12 times 34 on paper. 2×4 is 8 in the units column. 2×3 is 6 in the tens. 1×4 is 4
> in the tens. 1×1... sorry, 1×3 is 3 in the hundreds. So I need somewhere to accumulate column
> sums and then resolve the carries. Before I code: `num1` is under `10^m` and `num2` is under
> `10^n`, so the product is under `10^(m+n)` — it never needs more than `m + n` digits. That
> tells me exactly how big my working array has to be."

---

# 3. Clarifying Questions

Genuinely open here:

- **Is decoding a single character allowed?** `ord(c) - ord('0')` versus `int(c)` — both extract
  one digit and neither is a BigInteger operation, but I want to hear which you consider fair,
  and I'll use `ord` since it is unambiguous.
- **Can inputs have leading zeros?** (The statement says no, but confirming means I do not write
  normalisation code I do not need.)
- **Must the output be free of leading zeros?** (Yes — the examples imply it, and it drives the
  final strip.)
- **Are negative inputs or a decimal point ever in scope?** ("Non-negative integers" says no; I
  ask because sign handling would be a separate, easy layer on top.)
- **Is `+` on Python strings acceptable for shifting** (`partial + "0" * offset`), or do you want
  the array version? (Only matters for the intermediate approach.)

Do **not** ask "how long can the strings be" — the constraint is stated.

**Which constraints actually decide the algorithm:** lengths up to 200 mean the schoolbook
method does `200 × 200 = 40,000` single-digit multiplications. That is microseconds; the
constraints are *not* pushing you toward a clever algorithm. They are chosen so that the naive
`O(m·n)` approach passes comfortably and the naive-naive repeated-addition approach does not
finish before the heat death of the universe. So the discriminator is not asymptotics — it is
whether you can write a correct positional algorithm. If the lengths were `10^5`, `O(m·n)` would
be `10^10` and you would genuinely need Karatsuba or an FFT-based multiply (section 20).

---

# 4. What Should I Notice?

### The ban on `int()` is the problem, not a side condition

Strip it away and this is a one-liner in Python and a one-liner in Java with `BigInteger`. With
it, you have to supply what the language normally supplies: positional arithmetic. So the first
question is not "what algorithm?" but "what is the smallest arithmetic primitive I am still
allowed?" The answer is **one digit times one digit**, giving a value in `0..81`, plus addition
of small integers. Everything must be built from that.

### The product has at most `m + n` digits — and at least `m + n − 1`

`num1 < 10**m` and `num2 < 10**n`, so `num1 * num2 < 10**(m+n)`: the answer never needs more than
`m + n` digits. And if neither operand is zero, canonical form gives `num1 >= 10**(m-1)` and
`num2 >= 10**(n-1)`, so the product is at least `10**(m+n-2)`, which already has `m + n − 1`
digits.

So the length is **exactly one of two values**, which has a concrete consequence: if I allocate
a fixed array of `m + n` slots, **at most one leading zero** can ever need stripping. `9 × 9 =
81` fills both slots; `1 × 1 = 1` leaves one leading zero. That is why the strip is a tiny fixed
step and not a loop I have to worry about.

### Place value tells you exactly which slot each digit pair belongs in

This is the heart of the problem and it should be *derived*, never memorised. Index the array
left-to-right, so slot `k` carries place value `10**(m+n-1-k)` (slot 0 is the most significant).

- `num1[i]` is the `(m-1-i)`-th digit from the right, so its place value is `10**(m-1-i)`.
- `num2[j]` likewise has place value `10**(n-1-j)`.
- Their product therefore has place value `10**((m-1-i) + (n-1-j))` = `10**(m+n-2-i-j)`.

Solve `m + n - 1 - k = m + n - 2 - i - j` for the slot `k`:

```
k = i + j + 1
```

and the carry, being ten times heavier, goes one slot to the left, at `i + j`.

Two checks that pin it instantly and are worth doing out loud at the whiteboard:

- The **last** digits, `i = m-1` and `j = n-1`, must land in the **last** slot:
  `i + j + 1 = m + n - 1`, which is the final index of an `(m+n)`-length array. ✔
- The **first** digits, `i = j = 0`, produce the most significant contribution:
  `i + j + 1 = 1`, with carry into slot 0. ✔

If you ever cannot remember whether it is `i + j` or `i + j + 1`, run those two checks. They take
five seconds and they are decisive.

### Carries can be deferred because the working array holds integers, not characters

If you accumulate into a **string**, every column must be legal at all times, which forces a
carry pass after every partial product. If you accumulate into a **list of ints**, a slot is
allowed to hold 47 for a while. That single change is what turns "many string additions" into
"one array pass", and it is the reason the optimal solution builds an `int` array first and only
renders to characters at the very end.

### `"0"` is the one input that breaks the pretty version

The product of anything with `"0"` is `"0"` — a string that *starts with a zero digit*, the only
such legal output. Any strip written as `result.lstrip("0")` returns the **empty string** here.
Guard it, either with an early return or with a strip that refuses to consume the last digit.

---

# 5. Brute-Force Approach

## Intuition

Multiplication is repeated addition, and addition of decimal strings is something we *can*
build from digit primitives. So: implement `addStrings(a, b)` from scratch, then add `num1` into
a running total once for every unit in `num2`. To count the repetitions without parsing `num2`
into an integer, count *up* with the same helper — increment a string counter by `"1"` until it
equals `num2`, which is a valid comparison because both sides are in canonical form.

## Algorithm

1. Set `total = "0"` and `counter = "0"`.
2. While `counter != num2`:
3. &nbsp;&nbsp;`total = addStrings(total, num1)`.
4. &nbsp;&nbsp;`counter = addStrings(counter, "1")`.
5. Return `total`.

`addStrings` walks both strings from the right with a carry, exactly as taught in school, and
appends digits to a list which is reversed at the end.

## Python Code

```python
class Solution:
    def multiply(self, num1: str, num2: str) -> str:
        total = "0"
        counter = "0"

        # Add num1 into the running total once for every unit in num2.
        while counter != num2:
            total = self.addStrings(total, num1)
            counter = self.addStrings(counter, "1")

        return total

    def addStrings(self, a: str, b: str) -> str:
        i, j = len(a) - 1, len(b) - 1
        carry = 0
        digits = []

        while i >= 0 or j >= 0 or carry:
            column = carry
            if i >= 0:
                column += ord(a[i]) - ord("0")
                i -= 1
            if j >= 0:
                column += ord(b[j]) - ord("0")
                j -= 1
            digits.append(chr(ord("0") + column % 10))
            carry = column // 10

        return "".join(reversed(digits))
```

Note it handles `num2 == "0"` for free — the loop condition is false at once and `"0"` comes
straight back out — and `num1 == "0"` too, since adding `"0"` any number of times leaves `"0"`.

## Time Complexity

The loop runs once per **unit** of `num2`, i.e. `value(num2)` times. Each iteration performs two
additions; the expensive one walks the running total, which grows to `m + n` digits, so it costs
`O(m + n)`. Total: **O(value(num2) · (m + n))**.

That is the crucial thing to say precisely: the iteration count is driven by the *value* of the
input, not its *length*. Since `value(num2)` can be as large as `10**n - 1` with `n = 200`, the
cost is **exponential in the input size** — around `10**200` additions for
`num2 = "1" + "0"*199`. Writing it as `O(10**n · (m+n))` rather than "O(N)" makes the failure
obvious.

## Space Complexity

**O(m + n)** — the running total and the counter, each at most `m + n` characters, plus the
digit list inside `addStrings`.

## Why This Approach Is Too Slow / Not Ideal

This one really is hopeless, and the reason is worth naming precisely rather than waving at.

The wasted work is that **we keep re-adding the same value `num1`, over and over, and never
notice the structure in it.** After ten additions we have computed `10 × num1` — which
positional notation gives us for free by appending a `"0"`. After a hundred, `100 × num1`, again
free. We are re-deriving by brute repetition a fact the number system already encodes.

Concretely: `"123" * "456"` needs 456 additions, which is fine. `"123" * "456000000000"` needs
456 billion. And at the problem's actual limit — a 200-digit `num2` — the loop count has 200
digits. No constant-factor tuning rescues an algorithm whose step count is the input's numeric
value; the fix has to change what the loop counts.

---

# 6. The Key Interview Step: Brute Force → Optimal

There are two improvements stacked here, and walking them in order is what makes the final array
algorithm feel derived rather than recalled.

## What work is being repeated?

*First bottleneck:* the outer loop counts to `value(num2)`. Every iteration adds the identical
value `num1`, and the only thing distinguishing iteration 900 from iteration 901 is the counter.
We perform `value(num2)` additions to learn something determined by `num2`'s **200 digits**.

*Second bottleneck (visible only after fixing the first):* once we switch to one partial product
per digit of `num2`, we still do `m` full-width **string** additions. Each one allocates a fresh
string of up to `m + n` characters and runs its own independent carry pass over it. So the same
column gets carried through, re-read, and re-written up to `m` separate times, and we allocate
`m` throwaway strings. That is not exponential, but it is `m` passes where one would do.

## What information do I wish I had?

> **Wish 1:** "I wish the number of operations depended on the number of **digits** in `num2`,
> not on its value."

> **Wish 2:** "I wish I could drop every single-digit product straight into the column it belongs
> in, let the columns hold whatever they hold, and resolve **all** the carries in one final
> sweep."

Wish 1 is granted by the distributive law, which is all that long multiplication ever was:

```
num1 × num2  =  num1 × Σ_j  d2(j) · 10**(n-1-j)
             =  Σ_j  (num1 × d2(j)) · 10**(n-1-j)
```

— one partial product per **digit** of `num2`, so `n` of them instead of `value(num2)`.

Wish 2 is granted by pushing the distributive law one level further, over the digits of `num1`
too:

```
num1 × num2  =  Σ_i Σ_j  d1(i) · d2(j) · 10**((m-1-i) + (n-1-j))
```

Now the answer is a **sum of `m·n` single-digit products**, each with a known place value. There
is no ordering requirement, no dependency between terms — every one of them is independent.
That is the shape that wants an accumulator array.

## What data structure or technique provides that?

**An integer array of length `m + n`, indexed by place value.**

Not a string, and that choice is the whole trick. A string forces every column into `0..9` at all
times, which is what made the intermediate version pay for `m` separate carry passes. A list of
`int`s lets a column hold 47 temporarily and be fixed up later, so each single-digit product is a
single `+=` into a slot.

Which slot? Exactly the derivation from section 4: `d1(i) · d2(j)` has place value
`10**(m+n-2-i-j)`, which in an `(m+n)`-slot array indexed from the most significant end is
**slot `i + j + 1`**, with the carry going to **slot `i + j`**.

The canonical implementation normalises as it goes — add the product into `digits[i+j+1]`, keep
the units digit there, push the tens into `digits[i+j]` — which keeps every stored value tiny
(measured: no column value ever exceeds 99 and no slot ever holds more than 18, even for
`"9"*200 × "9"*200`). The equally valid variant accumulates everything raw and carries once at
the end (section 21).

## What complexity does that remove?

- Wish 1 replaces a loop over `value(num2)` with a loop over its digits:
  **O(10\*\*n · (m+n)) → O(m · (m+n))**, exponential to polynomial. This is the improvement that
  actually matters.
- Wish 2 replaces `m` full-width string additions, each with its own allocation and carry pass,
  with `m·n` constant-time slot updates and **one** final render:
  **O(m · (m+n)) → O(m · n)**. When `m ≈ n` both are quadratic, so this second step is a
  constant-factor and code-clarity win rather than an asymptotic one — and it is worth saying so
  plainly instead of pretending it changes the exponent. What it *does* change is the number of
  places a carry bug can hide, from `m` independent passes down to one.

Space stays at `O(m + n)`, which is the size of the answer, so we are not paying anything we were
not already going to pay.

---

# 7. Optimal Approach

## Core Idea

Allocate `digits = [0] * (m + n)`. For every pair `(i, j)`, add `d1(i) * d2(j)` into slot
`i + j + 1`, keep that slot's units digit, and push its tens into slot `i + j`. When every pair
has been processed, the array holds the decimal digits of the product, most significant first,
with at most one leading zero to strip.

## Why This Works

Define the value of the array as the weighted sum

```
value(digits) = Σ_k  digits[k] · 10**(m+n-1-k)
```

allowing slots to hold any non-negative integer, not just `0..9`. Two facts make the algorithm
correct:

**1. The update step preserves `value(digits)` while adding one product to it.** Writing
`column = d1(i)*d2(j) + digits[low]` and then setting `digits[low] = column % 10` and
`digits[high] += column // 10` changes the weighted sum by

```
  (column % 10 - digits[low]) · 10**(m+n-1-low)  +  (column // 10) · 10**(m+n-1-high)
```

and since `high = low - 1`, the second weight is exactly ten times the first. Substituting
`column = 10·(column//10) + (column%10)` makes the whole expression collapse to
`d1(i)·d2(j)·10**(m+n-1-low)`, which by the section-4 derivation is precisely
`d1(i)·d2(j)·10**((m-1-i)+(n-1-j))` — the term we intended to add. So each iteration adds exactly
one product term at exactly the right weight, and nothing else changes.

**2. Summing all the terms gives the product.** After all `m·n` iterations,

```
value(digits) = Σ_i Σ_j d1(i)·d2(j)·10**((m-1-i)+(n-1-j)) = num1 × num2
```

by the distributive law.

**3. The final array is a legal decimal representation.** Every slot from index 1 onward is
normalised to `0..9` by the last write that touches it, and no carry lands on it afterwards
(the loop order — `i` descending outer, `j` descending inner — visits the pairs contributing a
carry to slot `p` strictly before the pair that finally normalises slot `p`). Slot 0 is never
normalised, but it cannot exceed 9 either: if it did, `value(digits) >= 10 · 10**(m+n-1) =
10**(m+n)`, contradicting `num1 × num2 < 10**(m+n)`.

**4. The zero case.** If either operand is `"0"`, every product term is 0, so the array stays all
zeros and represents 0 correctly — but the *rendering* has to produce `"0"` and not `""`. The
early return handles it explicitly; the guarded strip (which refuses to consume the final slot)
would handle it even without the early return.

## Invariant

**After processing the digit pair `(i, j)`, the weighted sum
`Σ_k digits[k] · 10**(m+n-1-k)` equals the sum of `d1(i')·d2(j')·10**((m-1-i')+(n-1-j'))` over
exactly the pairs `(i', j')` processed so far — and every slot with index ≥ 1 that will receive
no further product holds a value in `0..9`.**

The first clause is what makes the algorithm correct at the end (all pairs processed ⇒ the
weighted sum is the product). The second is what makes the array *renderable* as characters
rather than merely arithmetically equal to the product.

---

# 8. Step-by-Step Optimal Algorithm

1. If `num1 == "0"` or `num2 == "0"`, return `"0"` immediately. Inputs are canonical, so this
   single string comparison is a complete zero test.
2. Let `m = len(num1)`, `n = len(num2)`, and allocate `digits = [0] * (m + n)`, all zeros. Slot 0
   is the most significant.
3. Loop `i` from `m - 1` down to `0`, decoding `left = ord(num1[i]) - ord("0")`.
4. &nbsp;&nbsp;Loop `j` from `n - 1` down to `0`, decoding `right = ord(num2[j]) - ord("0")`.
5. &nbsp;&nbsp;&nbsp;&nbsp;Set `low = i + j + 1` and `high = i + j`.
6. &nbsp;&nbsp;&nbsp;&nbsp;Compute `column = left * right + digits[low]` — read the slot's current
   contents **into** the sum before overwriting it.
7. &nbsp;&nbsp;&nbsp;&nbsp;Store `digits[low] = column % 10` and accumulate
   `digits[high] += column // 10`. The `+=` matters: `high` may already be holding a partial sum.
8. After both loops, find the first non-zero slot, but never advance past the last index — at
   most one leading zero can exist, and the guard is what stops an all-zero array from vanishing.
9. Join the surviving slots into a string and return it.

---

# 9. Optimal Python Solution

```python
class Solution:
    def multiply(self, num1: str, num2: str) -> str:
        if num1 == "0" or num2 == "0":
            return "0"

        m, n = len(num1), len(num2)
        digits = [0] * (m + n)  # digits[0] is the most significant slot

        for i in range(m - 1, -1, -1):
            left = ord(num1[i]) - ord("0")
            for j in range(n - 1, -1, -1):
                right = ord(num2[j]) - ord("0")

                # num1[i] carries place value 10**(m-1-i) and num2[j] carries
                # 10**(n-1-j), so their product sits at 10**(m+n-2-i-j), which is
                # array slot i + j + 1.  Its carry goes one slot to the left.
                low = i + j + 1
                high = i + j

                column = left * right + digits[low]
                digits[low] = column % 10
                digits[high] += column // 10

        # Both operands are non-zero, so the product has m+n or m+n-1 digits:
        # at most one leading zero can ever need stripping.
        start = 0
        while start < len(digits) - 1 and digits[start] == 0:
            start += 1

        return "".join(str(digit) for digit in digits[start:])
```

`ord(c) - ord("0")` decodes a single character to `0..9`; `str(digit)` renders a single `0..9`
back to a character. Neither is parsing an operand, which is what the problem forbids. If the
interviewer prefers `int(c)` for the decode, that is equally acceptable — the ban is on
`int(num1)`, not on reading one digit.

---

# 10. Optimal Complexity

## Time Complexity

**O(m · n).** The two loops together execute the body exactly `m × n` times — once per ordered
pair of digit positions, with no early exits and no repeated visits. Each body is a fixed handful
of constant-time operations on small integers: one array read, one multiply of two values in
`0..9`, one add, one `% 10`, one `// 10`, two array writes. So the inner work is `O(1)` and the
total is `O(m·n)`.

The tail costs `O(m + n)`: the strip advances at most one slot, and the join builds an
`(m+n)`-character string. Since `m·n >= max(m, n) >= (m+n)/2` for `m, n >= 1`, that term is
absorbed and the bound stands at **O(m·n)**. At the constraint limit that is
`200 × 200 = 40,000` iterations.

It is worth stating what does **not** appear in the bound: there is no `O(m)` factor for string
reallocation, because we never build an intermediate string — only the single final join. That is
the concrete pay-off from accumulating into an `int` array.

## Space Complexity

**O(m + n)** for the digit array. The output is itself `Θ(m + n)` characters, so the auxiliary
space is the same order as the answer we are obliged to produce — there is nothing to reclaim
here. Beyond the array, only a fixed number of scalars; no recursion, so no stack.

An implementation detail worth knowing for a fixed-width language: the intermediate values stay
tiny. `left * right <= 81`, and a slot picks up at most one un-normalised carry on top of a
normalised digit, so `column` never reaches 100 (measured maximum: 99, with the largest value
ever held in a slot being 18, on `"9"*200 × "9"*200`). A plain 32-bit `int` array is more than
sufficient in C++ or Java.

---

# 11. Why Is This Optimal?

**No — and this is a problem where overclaiming is easy to catch, so be precise.**

Schoolbook multiplication is `Θ(m·n)`, and that is *not* the asymptotic limit for integer
multiplication:

- **Karatsuba** splits each operand in half and gets away with 3 recursive multiplications
  instead of 4, giving `T(N) = 3T(N/2) + O(N)` and `O(N**log2(3)) ≈ O(N**1.585)`.
- **Toom–Cook** generalises that to more splits, and **Schönhage–Strassen** uses an FFT for
  `O(N log N log log N)`. Harvey and van der Hoeven's `O(N log N)` algorithm is the current
  theoretical best.

What *is* defensible:

- **A lower bound of Ω(m + n)** — any correct algorithm must read every digit of both inputs
  (change one and the product changes) and write up to `m + n` output digits.
- **This is the standard interview-optimal solution**, and the right one to write here. The
  named tradeoff: at `m = n = 200`, `O(m·n)` is 40,000 single-digit multiplies, i.e.
  microseconds, while Karatsuba's recursion, splitting, and three sub-additions carry a constant
  factor and an implementation risk that dwarf any gain at this size. Real bignum libraries do
  switch to Karatsuba once operands get large enough, so the distinction is not academic — it is
  just not this problem's scale.

So: optimal for the interview, optimal for these constraints, **not** asymptotically optimal for
integer multiplication in general. Saying exactly that is a stronger answer than claiming
optimality you cannot defend.

---

# 12. Correctness Reasoning

**It computes the right number.** Section 7 establishes the invariant: each iteration adds
exactly `d1(i)·d2(j)·10**((m-1-i)+(n-1-j))` to the array's weighted value and changes nothing
else, because the `% 10` / `// 10` split moves value between two adjacent slots whose weights
differ by exactly a factor of ten. After all `m·n` iterations the weighted value is
`Σ_i Σ_j d1(i)·d2(j)·10**((m-1-i)+(n-1-j))`, which is `num1 × num2` by the distributive law
applied to both operands' positional expansions.

**The array is a valid digit string at the end.** Every slot `p >= 1` is left in `0..9` by the
final write that touches it, and the descending loop order guarantees no carry arrives at slot
`p` after that write. Slot 0 is bounded by 9 because the product is strictly below `10**(m+n)`
and all lower slots are already `< 10`.

**The rendering is canonical.** The array has exactly `m + n` slots and the product has `m + n`
or `m + n - 1` digits (section 4), so either slot 0 is non-zero and nothing is stripped, or slot
0 is zero and exactly one slot is stripped. The strip's `start < len(digits) - 1` guard means it
can never consume every slot, so the returned string is always non-empty.

**The zero case is handled.** If `num1 == "0"` or `num2 == "0"`, the early return produces `"0"`.
The inputs are canonical, so those two comparisons detect every zero operand; there is no `"00"`
to miss.

**It terminates.** Two bounded `for` loops with no mutation of the loop variables, followed by a
strip that advances a strictly increasing index bounded by `len(digits) - 1`.

**Where it differs from the brute force.** The brute force computes the same number by a
different route (repeated addition), and randomised differential testing on several hundred small
input pairs confirms the two agree — including on every pair of values `0..60`, and against
Python's own big-integer multiplication for random operands up to the full 200-digit limit.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Either operand is `"0"` | `"0" × "52"` | The array is all zeros; `lstrip("0")` returns `""` and a naive strip loop runs off the end of the array | Explicit early return of `"0"`; and the strip's `start < len(digits) - 1` guard would preserve one digit even without it |
| Both operands `"0"` | `"0" × "0"` | Same as above, plus a `"".join` on an empty slice | Early return fires on the first comparison |
| Minimum non-zero input | `"1" × "1"` | Returning `"01"` — the array is `[0, 1]` and the leading zero must go | Product has `m+n-1 = 1` digit, so exactly one zero is stripped |
| Product fills all `m+n` slots | `"9" × "9"` → `"81"` | Stripping unconditionally, which would return `"1"` | Slot 0 holds 8, so the strip loop's condition fails immediately and nothing is removed |
| Long carry chain | `"999" × "999"` → `"998001"` | Overwriting `digits[high]` with `=` instead of `+=`, or forgetting to fold `digits[low]` into `column` before the modulo | `column = left*right + digits[low]` reads the slot first; the carry uses `+=` so multiple carries into one slot accumulate |
| Internal and trailing zeros | `"100" × "100"` → `"10000"`, `"500" × "20"` → `"10000"` | A digit loop that skips zero digits, or a shift implemented by string concatenation that loses a zero | Zero digits contribute `0` products like any other and occupy their slots normally |
| Product far beyond 64-bit | `"123456789" × "987654321"` → `"121932631112635269"` | Any solution that routes through a machine integer at any stage | Every value handled is a single-digit product plus a small carry; nothing wide is ever formed |
| Maximum size | `"9"×200 × "9"×200` → 400 digits, all slots used | An array sized `m+n-1` or `max(m,n)+1`, leaving no slot for the top carry | The array is sized `m + n`, which section 4 proves is always enough; an under-sized array raises `IndexError` on the very first write to `digits[i+j+1]` |

---

# 14. Dry Run the Optimal Solution

`num1 = "12"`, `num2 = "34"`. So `m = n = 2`, `digits = [0, 0, 0, 0]`, and slots carry place
values `1000, 100, 10, 1` from left to right.

| step | `i` | `j` | `left` | `right` | `low = i+j+1` | `high = i+j` | `column = left*right + digits[low]` | `digits` after |
| ---- | --: | --: | -----: | ------: | ------------: | -----------: | ----------------------------------: | -------------- |
| 1 | 1 | 1 | 2 | 4 | 3 | 2 | `8 + 0 = 8` | `[0, 0, 0, 8]` |
| 2 | 1 | 0 | 2 | 3 | 2 | 1 | `6 + 0 = 6` | `[0, 0, 6, 8]` |
| 3 | 0 | 1 | 1 | 4 | 2 | 1 | `4 + 6 = 10` | `[0, 1, 0, 8]` |
| 4 | 0 | 0 | 1 | 3 | 1 | 0 | `3 + 1 = 4` | `[0, 4, 0, 8]` |
| strip | — | — | — | — | — | — | slot 0 is zero, advance once | `start = 1` |
| return | — | — | — | — | — | — | — | `"408"` |

Two rows earn their place:

- **Step 3** is the read-before-write. `1 × 4 = 4` lands in slot 2, which already held 6 from
  step 2, so `column = 10`: the units digit `0` stays in slot 2 and the ten is pushed left into
  slot 1. Written as `digits[low] = (left * right) % 10` instead, the 6 would be destroyed and
  the answer comes out **`"348"`**.
- **Step 4** shows the carry being collected. Slot 1 holds the `1` deposited in step 3, and
  `column = 3 + digits[1] = 4` folds it back in before the slot is overwritten. That is the same
  read-before-write mechanism doing a second job: it is how carries actually get *added* to the
  digit above them.
- What this example does **not** catch is `digits[high] = column // 10` written with `=` instead
  of `+=`. Here every slot receives at most one carry, so assignment and accumulation coincide
  and the buggy version also answers `"408"`. You need a column that is carried into twice —
  `"999" × "999"` answers `"899101"` instead of `"998001"` under that bug, which is why that test
  is in section 17.

`12 × 34 = 408`. ✔

---

# 15. How I Would Explain This While Coding

> "First the zero guard: if either string is `"0"`, the answer is `"0"` and I return early —
> partly because it is the right answer and partly because it is the one case where the leading-
> zero strip at the end could eat the whole result.
>
> Now the array. `num1` is under `10^m` and `num2` under `10^n`, so the product is under
> `10^(m+n)` and never needs more than `m + n` digits. I allocate that many integer slots, most
> significant first, all zero.
>
> Then the double loop, both descending, though the order barely matters — what matters is where
> each product lands. `num1[i]` is `m-1-i` places from the right and `num2[j]` is `n-1-j` places
> from the right, so their product sits `m+n-2-i-j` places from the right, which in an
> `m+n`-slot array indexed from the left is slot `i + j + 1`. Quick sanity check: the two last
> digits, `i = m-1` and `j = n-1`, give `i+j+1 = m+n-1`, the last slot. Good. The carry goes one
> slot left, at `i + j`.
>
> Inside, I add the product **to whatever is already in that slot** — that's the bit people get
> wrong — keep the units digit there, and push the tens into the slot to its left with `+=`, not
> `=`, because that slot may already be holding a carry from an earlier pair.
>
> At the end I have `m + n` digits, all in range. The product has either `m+n` or `m+n-1` digits,
> so at most one leading zero, and I strip it with a loop that refuses to consume the last slot.
> Then join and return. It's `m` times `n` single-digit multiplies — 40,000 at the limits, which
> is nothing — and `O(m+n)` space for the array."

---

# 16. How I Should Code It in an Interview

1. Zero guard first: `if num1 == "0" or num2 == "0": return "0"`.
2. Allocate `digits = [0] * (m + n)`. Say the `< 10**(m+n)` reason out loud as you type the size.
3. Write both loops descending and decode with `ord(...) - ord("0")`.
4. **Name `low` and `high` as variables** rather than inlining `i + j + 1` and `i + j`. It makes
   the narration possible and it makes an index slip visible.
5. `column = left * right + digits[low]` — the read comes first.
6. `digits[low] = column % 10`, then `digits[high] += column // 10`.
7. Guarded strip, then `"".join`.

Order-of-operations traps that actually bite here:

> **Fold `digits[low]` into `column` *before* you overwrite the slot.** Writing
> `digits[low] = (left * right) % 10` discards everything previously accumulated in that column.
> This is the number-one bug in this problem and it is invisible on `"2" × "3"` — it only shows
> up once two different digit pairs share a column, which first happens at `"12" × "34"`
> (step 3 of the dry run).

> **Carry with `+=`, never `=`.** Slot `i + j` can receive carries from several pairs before it
> is itself normalised. Assigning clobbers them.

> **Get `i + j + 1` right by *checking*, not remembering.** Plug in `i = m-1, j = n-1`: the last
> two digits must land in the last slot, index `m + n - 1`. `i + j + 1` gives exactly that;
> `i + j` gives `m + n - 2`, one slot too far left, and the whole answer comes out divided by ten
> with the top digit lost.

> **Size the array `m + n`, not `m + n - 1` or `max(m, n) + 1`.** The very first pair processed
> is `i = m-1, j = n-1`, which writes to index `m + n - 1` — so an under-sized array raises
> `IndexError` immediately rather than producing a subtly wrong answer. That is the friendly
> failure mode, but only if you actually run a test: `"9" × "9"` triggers it in one line.

> **Never `lstrip("0")` the result.** On the all-zero array it returns `""`. Use an index-based
> strip with `start < len(digits) - 1`, which cannot consume the final digit — that guard makes
> the code correct even if you forget the zero early-return.

> **Do not write `int(num1)` at any point**, including "just to check my answer". In Python that
> is the BigInteger the problem bans, and reviewers look for it.

If you are running short on time, say: "I'll accumulate all the products first and do a single
carry pass at the end" — that variant (section 21) has fewer places to slip, and it is easier to
finish correctly than the interleaved version.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
num1 = "0", num2 = "52"
Expected: "0"
The zero trap. Catches lstrip("0") returning the empty string, and catches a strip loop
without the "stop at the last slot" guard, which walks off the end of the array.
```

```text
num1 = "12", num2 = "34"
Expected: "408"
The smallest case where two different digit pairs land in the same column and produce a
carry. Catches "digits[low] = (left*right) % 10", which loses the 6 deposited by the
previous pair and answers "348". It does NOT catch the "=" vs "+=" carry bug — see the
999 x 999 test for that.
```

```text
num1 = "9", num2 = "9"
Expected: "81"
The product fills all m+n slots. Catches an unconditional leading-zero strip (which
would answer "1") and an array sized m+n-1 (which drops the 8).
```

```text
num1 = "1", num2 = "1"
Expected: "1"
The opposite branch of the length rule: the product has m+n-1 digits, so exactly one
leading zero must be removed. Together with the previous test this pins the strip.
```

```text
num1 = "999", num2 = "999"
Expected: "998001"
Maximum carry propagation, and a zero in the middle of the answer. This is the test for
the "=" vs "+=" carry bug: a slot here is carried into more than once, so assigning
instead of accumulating answers "899101". The overwrite bug shows up here too, as
"811111".
```

```text
num1 = "123456789", num2 = "987654321"
Expected: "121932631112635269"
Eighteen digits — beyond what a signed 64-bit integer holds. Catches any solution that
sneaks the operands or a partial result through a machine integer.
```

---

# 18. Common Interview Mistakes

- **`return str(int(num1) * int(num2))`.** The explicit prohibition, and in Python it is
  precisely the BigInteger the statement rules out. Even as a "let me check my answer" line, it
  reads as not having understood the exercise.
- **Overwriting the accumulator instead of adding to it** — `digits[low] = (left*right) % 10`
  rather than folding `digits[low]` into `column` first. Passes `"2" × "3"`; the smallest input
  that exposes it is `"2" × "15"` (answers `"20"` instead of `"30"`), and `"12" × "34"` answers
  `"348"`.
- **Assigning the carry rather than accumulating it** (`digits[high] = column // 10`). Same
  family, but a *different* test catches it: you need a slot that is carried into twice, so
  `"12" × "34"` passes and `"99" × "99"` fails (`"9001"` instead of `"9801"`). Two similar bugs
  with disjoint witnesses is exactly why the test list needs both cases.
- **Getting the slot formula backwards** — using `i + j` for the digit and `i + j - 1` for the
  carry. Instead of memorising, plug in `i = m-1, j = n-1` and confirm you land on the last index.
- **Sizing the array `max(m, n) + 1`** by analogy with addition. Multiplication needs `m + n`;
  addition is the one that needs `max + 1`.
- **`lstrip("0")` on the final string.** Returns `""` for a zero product, and would also destroy
  a legitimate result if the array were ever all zeros for another reason.
- **Forgetting the output is a string.** Returning a list of ints, or `"".join(digits)` on
  integers, which raises `TypeError`.
- **Reversing one operand but not the other**, or reversing the array at the end when it was
  already built most-significant-first. Pick one orientation, state it in a comment, and stick
  to it — mixed orientations are the hardest bugs here to see.
- **Presenting repeated addition as a serious baseline without pricing it.** It is a fine place
  to *start* the conversation, but you must immediately say the loop count is the operand's
  *value*, not its length, which makes it exponential in the input size.
- **Claiming `O(m·n)` is optimal.** Karatsuba and FFT-based multiplication are asymptotically
  faster. Say "standard and correct for these constraints" instead.

---

# 19. Pattern Recognition

## Main Pattern

**Simulation of grade-school arithmetic on a place-value digit array.**

The recurring machinery: choose an orientation (most significant first, or reversed), size the
array from a magnitude bound, derive an index formula from place values, accumulate into `int`
slots, normalise carries, strip leading zeros, render.

## What clues should make me think of it?

- **The number arrives as a string or an array of digits**, and the statement forbids converting
  it — or the value is simply too large for any machine integer type.
- **The operation is elementary school arithmetic**: add, subtract, multiply, increment, compare.
- **The output is also a digit string**, which means canonicalisation (leading zeros, the zero
  value itself) is part of the problem rather than a formatting afterthought.
- **A tight bound on the output length is derivable from the input lengths** — `max(m,n)+1` for
  addition, `m+n` for multiplication. When you can size the answer before computing it, an array
  accumulator is almost always the right shape.

## When should I NOT use this pattern?

- **When the language's native integers are big enough and not forbidden.** If values fit in
  64 bits, or you are in Python without the restriction, digit simulation is pure overhead and
  strictly more bug surface.
- **When the operands are genuinely enormous** (tens of thousands of digits and performance
  matters). Then `O(m·n)` is the problem, not the solution, and you want Karatsuba or an FFT
  multiply.
- **When only a property of the result is needed, not the result.** For the last `k` digits work
  modulo `10**k`; for the digit count use logarithms; for divisibility use digit-sum rules. Do
  not compute a 400-digit product to answer a one-digit question.
- **When the operation is not positional.** Sorting digits, counting digits, or checking a
  palindrome are string problems, not arithmetic ones.

## Related pattern

**Add Strings / Add Binary** (problem 39 in this list) is the same machine with a simpler index
map — one carry chain, array size `max(m,n)+1`, and it is exactly the `addStrings` helper the
brute force here needs. **Add Two Numbers** (problem 27) is the same arithmetic over a linked
list stored least-significant-first, which is why that version needs no reversal at all.
**Plus One** and **Add to Array-Form of Integer** are the degenerate cases where one operand is
tiny. The whole family shares one lesson: **decide your orientation first, and size the output
array from a magnitude bound before you write the loop.**

---

# 20. Interview Follow-Ups

**"Implement `addStrings` too."**
Two indices walking from the right, a carry, `while i >= 0 or j >= 0 or carry`. Array size
`max(m,n)+1`. That helper appears in full in the brute force above, and the `or carry` clause is
what handles `"999" + "1"` growing a digit.

**"Now do it faster than `O(m·n)`."**
Karatsuba. Split each operand into high and low halves of length `h`:
`x = a·10**h + b`, `y = c·10**h + d`. Then
`x·y = ac·10**(2h) + ((a+b)(c+d) − ac − bd)·10**h + bd` — three half-size multiplications instead
of four, because the middle term is recovered from the other two. `T(N) = 3T(N/2) + O(N)` gives
`O(N**1.585)`. Worth naming and sketching; not worth writing on a whiteboard unless asked, since
the base case, the sub-additions and the shifts are where all the bugs live.

**"What if the numbers can be negative, or have a decimal point?"**
Sign is a thin wrapper: strip the signs, multiply magnitudes, XOR the signs, and normalise
`"-0"` back to `"0"`. A decimal point is also positional bookkeeping: drop both points, multiply
as integers, then re-insert the point `(scale1 + scale2)` places from the right, padding with
leading zeros if the product is shorter than that.

**"What about a base other than 10?"**
The structure is unchanged; only three constants move. Slot count stays `m + n`, the position
formula stays `i + j + 1`, and `% 10` / `// 10` become `% base` / `// base`. This is exactly how
a real bignum library works, except its "digits" are 32- or 64-bit limbs rather than decimal
digits — same algorithm, base `2**64`.

**"Implement division of two digit strings."**
Long division: repeatedly find the largest digit `q` with `q × divisor <= current remainder`
(at most 9 trial multiplications per output digit, or binary search over `0..9`), append `q`,
subtract, bring down the next digit. It needs `multiply` and `subtract` helpers plus a string
comparison, and it is `O(n × m)` per output digit — noticeably fiddlier than multiplication,
which is why it is usually asked as a stretch.

**"One operand is 200 digits and the other is a single digit — does anything change?"**
Not structurally: `m·n` degenerates to `O(m)`, so it is already linear. If that is the *only*
case you ever see, a specialised single-digit multiply with one carry chain is simpler and
avoids the `m+n` array entirely.

**"How would you test this?"**
Every pair of small values exhaustively against a reference, then randomised operands up to the
full 200-digit limit compared against Python's own big-integer multiply (using `int()` in the
*test* is fine — the ban is on the solution), then the specific shapes that stress carries and
zeros: all-nines, powers of ten, and anything times `"0"`.

---

# 21. Alternative Optimal Approach

**Accumulate every product first, then carry in a single pass.**

```python
class Solution:
    def multiply(self, num1: str, num2: str) -> str:
        m, n = len(num1), len(num2)
        digits = [0] * (m + n)

        # Phase 1: drop every single-digit product into its column, carries ignored.
        for i in range(m):
            left = ord(num1[i]) - ord("0")
            for j in range(n):
                digits[i + j + 1] += left * (ord(num2[j]) - ord("0"))

        # Phase 2: one right-to-left sweep normalises every column to 0..9.
        for k in range(m + n - 1, 0, -1):
            digits[k - 1] += digits[k] // 10
            digits[k] %= 10

        start = 0
        while start < len(digits) - 1 and digits[start] == 0:
            start += 1

        return "".join(str(digit) for digit in digits[start:])
```

Same `O(m·n)` time and `O(m+n)` space, and in several ways an *easier* solution to get right:

- **Phase 1 has no carry logic at all** — it is a pure `+=` into a slot, so the read-before-write
  trap from section 16 cannot occur. Both loops may run in either direction.
- **Phase 2 is a textbook carry sweep** over a fixed array, independent of the multiplication.
- **It needs no `"0"` early return.** An all-zero array survives phase 2 unchanged and the
  guarded strip leaves exactly one `"0"`. (The early return in the main version is clarity, not
  necessity — the guard is what actually does the work.)

The cost of the deferral: slots hold larger intermediates. Each column accumulates at most
`min(m, n)` products of at most 81, so a slot can reach `200 × 81 = 16,200` before phase 2 — still
trivially inside a 32-bit `int`, but worth checking rather than assuming in a fixed-width
language. By contrast the interleaved version keeps every stored value under 19.

Which to write: the interleaved version in section 9 is the one you will see in editorials and it
keeps all values tiny; this one is the one to reach for if you are worried about slipping on the
read-before-write step under time pressure. Both are worth being able to produce.

The **partial-products** version from section 6 — one string addition per digit of `num2` — is a
third correct option at `O(m·(m+n))`. It is not worth writing here: it is the same asymptotics
when `m ≈ n`, allocates `m` throwaway strings, and requires a working `addStrings` on top of
everything else.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Grade-school long multiplication into a place-value `int` array
**Brute Force:** Build `addStrings` from digits, then add `num1` into a total once per unit of
`num2`, counting up with the same helper
**Brute Time:** O(value(num2) · (m+n)) — the loop count is the operand's *value*, so it is
exponential in the input length; ~`10**200` additions at the limit
**Bottleneck:** Re-adding the same value instead of exploiting positional notation; then, after
switching to partial products, `m` separate full-width string additions each with its own carry
pass
**Key Insight:** `num1 × num2 = Σ_i Σ_j d1(i)·d2(j)·10**((m-1-i)+(n-1-j))` — every single-digit
product has a known column, so accumulate them all into one `int` array and carry once
**Optimal Algorithm:** `digits = [0]*(m+n)`; for each `(i, j)` set
`column = d1*d2 + digits[i+j+1]`, `digits[i+j+1] = column % 10`, `digits[i+j] += column // 10`;
strip at most one leading zero; join
**Optimal Time:** O(m·n) — exactly `m·n` constant-time slot updates; 40,000 at the limits
**Optimal Space:** O(m+n) — the digit array, which is the size of the answer anyway
**Invariant:** After each pair, the array's weighted sum `Σ digits[k]·10**(m+n-1-k)` equals the
sum of exactly the digit products processed so far
**Main Edge Case:** Either operand `"0"` — the array is all zeros, and `lstrip("0")` returns the
empty string
**Main Coding Trap:** Fold `digits[low]` into `column` **before** overwriting the slot, and carry
with `+=` not `=`; verify `i + j + 1` by checking that `i = m-1, j = n-1` lands on the last index

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no
`.py`/`.java`/`.cpp` files, no notebooks. Searching by title ("Multiply Strings"), by LeetCode
slug (`multiply-strings`), by problem number (43) and by normalised filename found nothing, so
there is no prior implementation to compare against.

If one turns up here later, four checks decide whether it is right: (a) does it avoid `int(num1)`
and any BigInteger type anywhere in the solution path; (b) is the working array sized `m + n`,
with products going to `i + j + 1` and carries to `i + j`; (c) does the inner step read
`digits[low]` into the column **before** overwriting it, and accumulate the carry with `+=`; and
(d) does the leading-zero strip refuse to consume the last digit, so that `"0" × "52"` returns
`"0"` and not `""`.
