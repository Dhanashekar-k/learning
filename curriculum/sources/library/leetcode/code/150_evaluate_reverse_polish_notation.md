# Evaluate Reverse Polish Notation

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/evaluate-reverse-polish-notation
**Topics:** Array, Math, Stack
**Main Pattern:** Stack — postfix (RPN) evaluation
**CSV Position:** 150
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are given a list of string tokens that spell out an arithmetic expression in **postfix**
order: an operator is written *after* the two values it acts on. `["2", "1", "+", "3", "*"]`
means "take 2 and 1, add them, then take that result and 3, multiply" — i.e. `(2 + 1) * 3 = 9`.
Return the integer value of the whole expression.

The rules, and what each one actually costs you if you miss it:

- **Operators are exactly `+`, `-`, `*`, `/`, all binary.** No unary minus, no parentheses, no
  precedence — postfix has no need for either, because position alone fixes the grouping.
- **Operands may themselves be expressions.** That is the recursive part: the "2" in the example
  above could be replaced by any complete subexpression and nothing else changes.
- **Division between two integers truncates toward zero.** `13 / 5` is `2`, and `7 / -3` is
  `-2` — *not* `-3`. Python's `//` operator floors, so `7 // -3 == -3`, which is the wrong
  answer. The statement calls this rule out explicitly, which is a strong hint that it is the
  thing most solutions get wrong.
- **No division by zero will occur** and **the input is a valid RPN expression.** So no
  validation is required: every operator will find two operands waiting, and exactly one value
  will be left at the end.
- **The answer and every intermediate value fit in a 32-bit signed integer.** In Python that
  means nothing needs guarding — but it does buy us something concrete later (section 12): it
  makes float-based truncation provably exact.

Constraints: `1 <= len(tokens) <= 10^4`; each token is either one of the four operators or an
integer in `[-200, 200]`.

That last constraint has a sharp consequence that trips people up: **a token can begin with a
minus sign and still be a number.** `"-11"` appears in the official third example. So the test
"is this token an operator?" cannot be `not token.isdigit()`, and it cannot be "does it contain
a `-`".

What actually makes this problem non-trivial is not the algorithm — it is that three separate
details all have to be right at once: operand *order*, division *semantics*, and token
*classification*. Get any one wrong and you fail on a specific, findable test.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Say what postfix means in one sentence and check it against the first example out loud, so
   the interviewer sees you actually parsed the notation rather than pattern-matched the title.
2. Name the two traps immediately — operand order for `-` and `/`, and truncation toward zero —
   because both are decisions you have to make before writing a single line.
3. Note that `"-11"` is a number, not an operator, so classification has to be exact.
4. Give the naive "reduce the leftmost operator repeatedly" version and its cost, then the
   stack version.

Something you could actually say:

> "Postfix means the operator follows its operands, so reading left to right, whenever I hit an
> operator its two operands are the two most recently completed values. Checking example one:
> `2 1 +` gives 3, then `3 3 *` — the computed 3 and the literal 3 — gives 9. Yes.
>
> Two things I want to pin down before coding. First, order: `a b -` is `a - b`, so whichever
> value I pop first is the *right*-hand operand. Second, the statement says division truncates
> toward zero, and Python's `//` floors instead — `-7 // 2` is `-4` but this problem wants `-3`.
> So I'll use `int(a / b)` and I'll say why.
>
> The brute-force version would repeatedly find the leftmost operator, replace those three
> tokens with their result, and loop — that's quadratic. But 'the two most recent values' is
> literally the definition of a stack, so one left-to-right pass with a stack does it in O(n)."

---

# 3. Clarifying Questions

- **Is the expression guaranteed well-formed,** or do I need to detect "too few operands" and
  "leftover values at the end"? (The statement guarantees valid; ask anyway, because the answer
  changes how much code you write.)
- **Are there unary operators?** A unary minus in postfix is genuinely ambiguous with binary
  minus unless it gets its own token, so this is a real question, not a formality.
- **Confirm the division rule:** truncate toward zero, or floor? Ask even though the statement
  says it — restating it back is how you show you noticed.
- **Can a single token be just a number with no operators at all** (`["42"]`)? That decides
  whether the "return the last remaining value" step needs a special case. (It does not, but
  only if you write it correctly.)
- **Should I return an `int` or handle overflow explicitly?** In Python no; the question is
  worth asking so you can say what you would do in Java/C++.

**Which constraints actually decide the algorithm:** `len(tokens) <= 10^4` is small — even the
quadratic reduction would likely pass the judge — so the constraints do *not* force the stack.
What forces it is that the stack version is both simpler and asymptotically better, so there is
no reason to defend a slower one. The constraint that genuinely changes code is
`tokens[i] in [-200, 200]` **as a signed range**: it guarantees negative operand strings exist,
which rules out `isdigit()`-style classification. And the 32-bit promise on intermediates is
what makes `int(a / b)` safe rather than merely convenient.

---

# 4. What Should I Notice?

### "The operator comes after its operands"

That single sentence tells you which data structure to use, if you unpack it. Reading left to
right, when you meet an operator, the values it needs were produced *just now* — they are the
most recent complete results. "Most recently produced, consumed first" is the definition of
**LIFO**, and LIFO is a stack. There is nothing else to discover; the notation *is* a stack
protocol written down as text.

Compare with infix (`2 + 1 * 3`), where the operator sits between its operands and you cannot
evaluate left to right at all — you need precedence rules and parentheses, which is why
infix evaluation needs the shunting-yard algorithm or two stacks. Postfix exists precisely to
delete that problem. Noticing *why* the notation is easier is what makes the stack feel
inevitable rather than remembered.

### "Each operand may be an integer or another expression"

This is a recursive grammar:

```
expr := number | expr expr operator
```

A recursive grammar means a **tree**. The tokens are the post-order traversal of that expression
tree: left child, right child, then the node itself. And "evaluate a tree bottom-up in
post-order" is exactly what a stack does iteratively. Seeing the tree behind the token list is
what lets you answer the follow-ups (prefix notation, infix conversion) without new ideas.

### "Division between two integers should truncate toward zero"

When a statement spells out a rule that a language already has an operator for, it is telling
you the language's operator is wrong. Python's `//` implements *floor* division, which rounds
toward negative infinity:

| expression | `//` (floor) | required (truncate) |
| ---------- | -----------: | ------------------: |
| `13 / 5`   | 2            | 2 |
| `-7 / 3`   | −3           | **−2** |
| `7 / -3`   | −3           | **−2** |
| `-1 / 2`   | −1           | **0** |

The two agree whenever the result is exact or both operands share a sign, which is why this bug
survives the first three examples and dies on a later test.

### Tokens are strings, and operands can be negative

`"-11"` is a number. So the classification test must be exact string equality against the four
operator tokens — `token in {"+", "-", "*", "/"}` or membership in a dict keyed by those four.
Two tempting alternatives are both wrong: `token.isdigit()` returns `False` for `"-11"` (so a
negative literal gets treated as an operator), and `token in "+-*/"` is a *substring* test that
returns `True` for the empty string.

### "The input represents a valid RPN expression"

This is permission to skip all error handling — but say out loud that you are taking it. It
guarantees two things you would otherwise have to check: every operator finds at least two
values on the stack, and exactly one value remains when the tokens run out.

---

# 5. Brute-Force Approach

## Intuition

Work directly from the definition of the notation instead of thinking about data structures.

In a valid postfix expression, look at the **leftmost operator**. Everything before it is, by
definition of "leftmost", a plain number. An operator's operands are the two complete
subexpressions immediately preceding it — and since the two tokens immediately preceding are
single numbers, and a single number *is* a complete subexpression, those two tokens are exactly
its operands.

So: find the leftmost operator, compute its value from the two tokens before it, and splice
those three tokens down to one. The result is a shorter but still-valid RPN expression. Repeat
until a single token remains; that token is the answer.

## Algorithm

1. Copy the token list so the caller's input is not mutated.
2. While more than one token remains:
3. &nbsp;&nbsp;Scan from index 0 for the first token that is one of `+ - * /`; call its index `i`.
4. &nbsp;&nbsp;Read `left = int(items[i-2])` and `right = int(items[i-1])`.
5. &nbsp;&nbsp;Apply the operator, using truncation toward zero for `/`.
6. &nbsp;&nbsp;Replace `items[i-2 : i+1]` with the single stringified result.
7. Return the integer value of the one remaining token.

## Python Code

```python
from typing import List


class SolutionBruteForce:
    def evalRPN(self, tokens: List[str]) -> int:
        items = list(tokens)  # never mutate the caller's list

        while len(items) > 1:
            # Scan for the LEFTMOST operator. Everything to its left is a plain
            # number, so its two operands are exactly the two tokens before it.
            i = 0
            while items[i] not in ("+", "-", "*", "/"):
                i += 1

            left = int(items[i - 2])
            right = int(items[i - 1])
            if items[i] == "+":
                value = left + right
            elif items[i] == "-":
                value = left - right
            elif items[i] == "*":
                value = left * right
            else:
                value = int(left / right)  # truncate toward zero, not floor

            items[i - 2:i + 1] = [str(value)]  # three tokens collapse into one

        return int(items[0])
```

## Time Complexity

**O(n²).**

First, how many reductions are there? An expression built from binary operators is a binary
tree whose leaves are numbers and whose internal nodes are operators; a binary tree with `k`
internal nodes has exactly `k + 1` leaves. So `n = k + (k + 1) = 2k + 1`, giving
`k = (n - 1) / 2` operators, and each loop iteration removes exactly one of them. That is
`Θ(n)` iterations.

Each iteration costs two `Θ(n)` operations: the left-to-right scan for the operator, and the
list splice, which shifts every element after the cut point. So the total is
`Θ(n) × Θ(n) = Θ(n²)`. With `n = 10^4` that is on the order of `2.5 × 10^7` interpreted scan
steps plus the same again in memory movement.

## Space Complexity

**O(n)** — the working copy of the token list. It shrinks by two entries per iteration, but it
starts at `n`.

## Why This Approach Is Too Slow / Not Ideal

The wasted work is concrete and easy to name: **every reduction restarts the scan at index 0**
and re-reads the whole run of numbers that it already read on the previous iteration, learning
nothing new — they were numbers last time and they are still numbers. On a right-leaning
expression like `["1","1",...,"1","+","+",...,"+"]`, where all 5000 operands come first, the
scan walks past ~5000 numbers on *every one* of the ~5000 reductions.

The second waste is the splice. `items[i-2:i+1] = [value]` has to memmove the entire tail of the
list two slots left. That is O(n) of pure bookkeeping per operator, unrelated to the arithmetic
we actually care about.

And there is a third, quieter cost: every intermediate value is converted back into a **string**
so it can sit in the token list, then parsed back into an integer on the next reduction. We are
round-tripping through text purely because we chose to keep the answer inside the input array.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

Three distinct repetitions, and it is worth separating them because they have different fixes:

1. **Re-scanning the prefix of numbers.** Reduction `t` scans from index 0 to find the operator.
   Reduction `t + 1` scans from index 0 again. The numbers at the front are examined `Θ(n)`
   times each, and the answer ("still a number") never changes.
2. **Re-shifting the tail.** Every splice moves the untouched right-hand portion of the list.
   Nothing about those tokens changed; they just live at different offsets now.
3. **Re-serialising values.** Integer → string → integer, once per reduction, for no reason
   other than storage format.

All three exist because we insisted on keeping results *in place*, inside the token sequence.
Once you say that out loud, the fix suggests itself: keep the computed values somewhere else.

## What information do I wish I had?

> "When I walk left to right and land on an operator, I want its two operands **immediately** —
> no searching, no scanning backwards — and I want them as integers, not strings."

Push on "no searching backwards" and ask *which* two values those are. Trace the first example
by hand: `2`, `1`, then `+` needs 1 and 2 — the two values produced most recently, and it needs
the *later* one (`1`) as the right-hand operand. Then `3`, then `*` needs 3 and the just-computed
`3` — again the two most recent, with the later one on the right.

So the wish sharpens into something very specific:

> "I want a container that hands me the **two most recently added** values, newest first, in
> O(1), and lets me put the combined result back in O(1)."

## What data structure or technique provides that?

That description is the definition of a **stack** (LIFO). Python's `list` with `append` and
`pop` gives both operations in O(1) — `pop()` from the end never shifts anything, unlike the
`pop(0)` / splice that made the brute force quadratic.

Why the two most recent values are *always* the right operands is the part worth proving rather
than assuming, and it comes straight from the grammar `expr := number | expr expr operator`. If
you process tokens left to right and maintain the rule *"the stack holds the values of the
complete subexpressions seen so far, in left-to-right order"*, then when an operator token
arrives, the grammar says the two things immediately before it are two complete subexpressions —
which are precisely the top two stack entries. The deeper one is the left operand (it started
earlier), the shallower one is the right operand.

That also settles the order trap once and for all, structurally rather than by memorisation:
**the first value you pop is the right operand**, because the right operand is the one that
finished last.

There is a second, equivalent way to see it that is worth having in your pocket: the token list
is the **post-order traversal** of the expression tree, and a stack is the standard way to
rebuild a tree bottom-up from its post-order. The stack contents at any moment are the roots of
the completed subtrees, left to right — the "forest so far".

## What complexity does that remove?

- The scan disappears: we no longer look for operators, we walk past them in order. **O(n) per
  operator → O(1).**
- The splice disappears: `pop()` and `append()` touch only the end of the list. **O(n) per
  operator → O(1).**
- The string round-trip disappears: we call `int()` exactly once per numeric token, on the way
  in, and never stringify anything.

Total: **O(n²) → O(n) time**, with O(n) worst-case stack space in exchange — and even that space
is not really new, since the brute force already held an O(n) list.

---

# 7. Optimal Approach

## Core Idea

One left-to-right pass with a stack of integers.

- Numeric token → parse it and push it.
- Operator token → pop twice (**first pop is the right operand**), combine, push the result.

When the tokens run out, the stack holds exactly one value: the answer.

## Why This Works

The token list is a valid postfix expression, which by the grammar means it is a concatenation
of complete subexpressions and operators arranged so that every operator is immediately preceded
by its two operand subexpressions. Processing left to right, each complete subexpression
collapses to exactly one stack entry at the moment its final token is consumed. So an operator
always arrives with its two operands sitting on top of the stack, in the order they were
completed.

Nothing about precedence, associativity or parenthesisation is ever needed, because postfix has
already encoded all of it in the token order — that is the entire reason the notation exists.

## Invariant

**After processing the first `t` tokens, the stack contains — bottom to top — the values of the
maximal complete subexpressions within `tokens[0..t-1]`, in left-to-right order.**

Consequences, each of which is a thing that could otherwise be a bug:

- When `tokens[t]` is an operator, the top two entries are its right operand (top) and left
  operand (just beneath). The pop order follows from the invariant, not from memory.
- The stack never underflows: the input is a valid RPN expression, so an operator token is only
  ever reached when at least two complete subexpressions precede it.
- After the last token, the number of complete subexpressions is exactly one — the whole
  expression — so `len(stack) == 1` and `stack[-1]` is the answer. This is also why
  `["42"]` needs no special case: the invariant already says a lone number is a complete
  subexpression.

---

# 8. Step-by-Step Optimal Algorithm

1. Build a lookup from each operator string to the function that applies it, with `/` defined as
   `int(a / b)` so that it truncates toward zero.
2. Create an empty list `stack`.
3. For each `token` in `tokens`:
4. &nbsp;&nbsp;If `token` is one of the four operator keys:
5. &nbsp;&nbsp;&nbsp;&nbsp;`right = stack.pop()` — the **second** operand comes off first.
6. &nbsp;&nbsp;&nbsp;&nbsp;`left = stack.pop()`.
7. &nbsp;&nbsp;&nbsp;&nbsp;Apply the operator as `op(left, right)` and push the result.
8. &nbsp;&nbsp;Otherwise it is a number: push `int(token)`.
9. Return `stack[-1]`.

Step 4 must be exact-key membership. Checking "is it an operator" *before* "is it a number" is
the right order and avoids ever needing to ask whether a string parses as an integer.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def evalRPN(self, tokens: List[str]) -> int:
        # "/" must truncate TOWARD ZERO. Python's // floors, so -7 // 2 == -4
        # where this problem wants -3. int(a / b) truncates, which is correct.
        operations = {
            "+": lambda a, b: a + b,
            "-": lambda a, b: a - b,
            "*": lambda a, b: a * b,
            "/": lambda a, b: int(a / b),
        }

        stack = []

        for token in tokens:
            if token in operations:
                right = stack.pop()  # the SECOND operand pops off first
                left = stack.pop()
                stack.append(operations[token](left, right))
            else:
                stack.append(int(token))  # handles "-11" too; isdigit() would not

        return stack[-1]
```

---

# 10. Optimal Complexity

## Time Complexity

**O(n)**, and this one can be counted exactly rather than estimated.

Let `k` be the number of operator tokens and `k + 1` the number of numeric tokens, so
`n = 2k + 1`. Numeric tokens perform one `int()` parse and one `append`. Operator tokens perform
one dict lookup, two `pop()`s, one arithmetic operation and one `append`. So the totals are
`k + 1` parses, `n` dict membership tests, `2k` pops and `n` appends — every one of them O(1),
because `append` and `pop` act on the end of a Python list and never shift elements.

Total work is therefore linear in `n` with a small constant. There is no amortisation subtlety
to argue about here: unlike a monotonic-stack problem, each token causes a fixed number of stack
operations, not a variable number.

The only per-token cost that is not strictly constant is `int(token)`, which is O(len(token)) —
but token lengths are bounded by 4 characters (`-200`), so it is O(1) in this problem.

## Space Complexity

**O(n)** worst case for the stack. The worst case is a fully right-leaning expression —
all `k + 1` numbers first, then all `k` operators — where the stack grows to `(n + 1) / 2`
entries before the first pop. A fully left-leaning expression (`a b + c + d + ...`) never
exceeds two entries.

So the stack depth is `Θ(n)` in the worst case and `Θ(1)` in the best; the bound is set by the
shape of the expression tree, specifically by its maximum "right spine" depth.

---

# 11. Why Is This Optimal?

**Time is optimal.** Every token must be read: if the algorithm skipped `tokens[j]`, an
adversary could change that token — say a `+` to a `*`, or a `5` to a `6` — producing a
different correct answer that the algorithm could not distinguish. So `Ω(n)` reads are
necessary, and this algorithm does `O(n)` work. Up to constants, it cannot be beaten.

**Space is optimal in total, but not in auxiliary terms.** The `Θ(n)` stack depth is real — a
right-leaning expression genuinely has `Θ(n)` values pending simultaneously — but those values
do not need a *new* array. Since the input is randomly accessible, you can use the token array
itself as the stack, overwriting `tokens[top]` with computed integers and tracking `top` with an
index. That gives **O(1) auxiliary space** on top of the input. It is worth naming in an
interview as the follow-up answer; it is not worth writing by default, because it mutates the
caller's data and buys nothing asymptotically once you count the input.

So the accurate claim is: this is the standard interview-optimal solution, asymptotically
optimal in time, with an O(1)-auxiliary-space variant available at the cost of mutating input.

---

# 12. Correctness Reasoning

**The grammar.** A valid RPN expression is generated by `expr := number | expr expr operator`.
Define the *value* of an expression in the obvious way, with `/` meaning truncation toward zero.

**The invariant holds inductively.** Claim: after consuming the first `t` tokens, the stack
holds the values of the maximal complete subexpressions of that prefix, bottom to top in
left-to-right order.

- *Base, `t = 0`:* the prefix is empty and so is the stack.
- *Numeric token:* a number is itself a complete subexpression, appended to the right of all
  previous ones, and we push its value on top. The invariant is preserved.
- *Operator token:* the grammar guarantees that the two rightmost complete subexpressions of
  the prefix so far are this operator's left and right operands, in that order. By the
  invariant they are the top two stack entries, with the right operand on top (it was completed
  later). We pop `right`, then `left`, and push `op(left, right)`, which by definition is the
  value of the newly completed subexpression `expr expr operator`. It sits exactly where the
  two it replaced were, so the left-to-right ordering is preserved.

**Termination and the final read.** The loop is a bounded `for` over `n` tokens. After the last
token the whole input is one complete subexpression, so the stack has exactly one entry and
`stack[-1]` is the value of the whole expression.

**The division is exactly right, including for negatives.** `int(x)` on a float truncates toward
zero, which matches the required semantics — but only if the float `left / right` is close
enough to the true rational quotient that truncation lands on the correct integer. It is, and
here is why. Both operands fit in 32 bits, so both convert to `double` exactly (a double holds
53 bits of mantissa, far more than 31). If the true quotient `q = a / b` is not an integer, its
distance to the nearest integer is at least `1 / |b|`. The relative error of one IEEE-754
division is at most `2^-53`, so the absolute error is at most `|q| · 2^-53 = (|a| / |b|) · 2^-53`.
That is smaller than `1 / |b|` exactly when `|a| < 2^53`, which holds comfortably for
`|a| <= 2^31`. So the computed double can never cross an integer boundary, and `int()` truncates
to the same integer the exact rational would. (Outside the 32-bit promise — arbitrary Python
integers beyond `2^53` — this argument fails, and you should use the explicit integer version in
section 16.)

**Negative literals are never misread.** `token in operations` is a dict key test, so only the
four exact one-character strings match. `"-11"` falls through to `int(token)`, which parses the
sign correctly.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Single number, no operator | `["42"]` → `42` | Code that assumes at least one operator, or that pops before returning and underflows | The loop pushes once and `stack[-1]` returns it; the invariant already covers a lone number |
| Negative literal token | `["-11"]` → `-11`; also inside example 3 | `token.isdigit()` is `False`, so `"-11"` is misclassified as an operator and the stack underflows | Classification is exact membership in the operator dict, so `"-11"` reaches `int(token)` |
| Non-commutative operand order | `["4","3","-"]` → `1`, not `-1` | Popping `left` first, giving `right - left` | First pop is bound to `right`; the invariant says the later-completed subexpression is the right operand |
| Division truncating toward zero, negative result | `["7","-3","/"]` → `-2`, not `-3` | Using `//`, which floors | `int(left / right)` truncates; section 12 proves the float step is exact for 32-bit operands |
| Quotient smaller than 1 in magnitude | `["-1","2","/"]` → `0`, not `-1` | `//` gives `-1`; also any "round toward negative" habit | Truncation of `-0.5` is `0` |
| Deep right-leaning expression | 5000 numbers then 4999 `+` | Recursive evaluation hits Python's ~1000-frame limit and raises `RecursionError` | The solution is iterative; the stack list simply grows to 5000 entries |
| Maximum token count | `10^4` tokens | The quadratic reduction does ~`2.5 × 10^7` scan steps plus the same in memmoves | Single pass, `O(1)` per token |
| Largest operand magnitudes | `["-200","-200","*"]` → `40000` | Overflow in a fixed-width language when intermediates compound | Python integers are unbounded; in Java/C++ the 32-bit promise is what makes `int` safe |

---

# 14. Dry Run the Optimal Solution

`tokens = ["5", "1", "2", "+", "4", "*", "+", "3", "-"]`, i.e. `5 + ((1 + 2) * 4) - 3 = 14`.

| step | token | kind | right (1st pop) | left (2nd pop) | computed | stack after (bottom→top) |
| ---: | ----- | ---- | --------------: | -------------: | -------: | ------------------------ |
| 1 | `"5"` | number | — | — | — | `[5]` |
| 2 | `"1"` | number | — | — | — | `[5, 1]` |
| 3 | `"2"` | number | — | — | — | `[5, 1, 2]` |
| 4 | `"+"` | operator | 2 | 1 | `1 + 2 = 3` | `[5, 3]` |
| 5 | `"4"` | number | — | — | — | `[5, 3, 4]` |
| 6 | `"*"` | operator | 4 | 3 | `3 * 4 = 12` | `[5, 12]` |
| 7 | `"+"` | operator | 12 | 5 | `5 + 12 = 17` | `[17]` |
| 8 | `"3"` | number | — | — | — | `[17, 3]` |
| 9 | `"-"` | operator | 3 | 17 | `17 - 3 = 14` | `[14]` |

Return `stack[-1] = 14`. Note step 9: had the pops been bound the other way round the result
would be `3 - 17 = -14`, and note step 7, where the left operand `5` had been sitting untouched
at the bottom of the stack since step 1 — that is the stack "remembering" a pending operand
across an entire subexpression.

The division trap in three lines, `tokens = ["7", "-3", "/"]`:

| step | token | action | stack after |
| ---: | ----- | ------ | ----------- |
| 1 | `"7"` | number (not an operator) | `[7]` |
| 2 | `"-3"` | **number**, despite the minus sign | `[7, -3]` |
| 3 | `"/"` | `right = -3`, `left = 7`, `int(7 / -3) = int(-2.333…) = -2` | `[-2]` |

With `7 // -3` this returns `-3`. That one character is the difference between accepted and
wrong answer.

---

# 15. How I Would Explain This While Coding

> "Postfix means the operator's operands are always the two most recently completed values, so
> this is a stack. I'll walk the tokens once. If the token is one of the four operators I pop
> twice and push the combination; otherwise it's a number and I push it.
>
> I'm keeping the operators in a dict rather than a chain of `elif`s, partly because it's
> shorter and partly because `token in operations` is then an exact key test — that matters,
> because `-11` is a legal operand and any 'is this numeric' style check would misfile it as an
> operator.
>
> The pop order is the thing to be careful about: the first value I pop is the *right*-hand
> operand, because it's the subexpression that finished last. So `a b -` means `left - right`,
> and I name the variables `left` and `right` rather than `a` and `b` so I can't confuse myself.
>
> For division the problem says truncate toward zero, and `//` in Python floors, so `-7 // 2` is
> `-4` when I need `-3`. I'll write `int(a / b)`. That routes through a float, which is exact
> here because everything fits in 32 bits and a double has 53 bits of mantissa — if the values
> could be bigger I'd do the sign-and-magnitude version with `abs()` instead.
>
> Every token does a constant amount of work and `append`/`pop` on a Python list are O(1) at the
> end, so this is O(n) time. Space is the stack, which is O(n) in the worst case — all the
> numbers first, then all the operators."

---

# 16. How I Should Code It in an Interview

1. Write the operator table first, with `/` as `int(a / b)`, and say the word "truncate" as you
   type it. Putting the trap in the first line you write means you cannot forget it later.
2. `stack = []`.
3. `for token in tokens:` and branch on **`if token in operations`** — operator case first.
4. `right = stack.pop()` then `left = stack.pop()`. Write them in that order and name them that
   way. Do not write `a, b = stack.pop(), stack.pop()` on one line; it is correct but it is
   exactly the line you will misread when debugging.
5. `stack.append(operations[token](left, right))`.
6. `else: stack.append(int(token))`.
7. `return stack[-1]`.

Order-of-operations traps that actually bite in this problem:

> **The first pop is the right operand.** `["4","3","-"]` must be `1`. If you pop into `left`
> first you get `-1`, and you will pass `+` and `*` tests while failing `-` and `/`, which makes
> the bug look mysterious until you notice the pattern.

> **Truncate, do not floor.** `int(a / b)`, not `a // b`. The two agree on every non-negative
> case, so a solution with this bug passes all three official examples and fails later.

> **Classify by exact operator membership, before parsing numbers.** `token.isdigit()` is
> `False` for `"-11"`, and `token in "+-*/"` is a substring test that is `True` for `""`.
> `token in {"+","-","*","/"}` (or in the operations dict) is the version that is right for the
> right reason.

If you would rather avoid floats entirely — the correct instinct in a language with big integers
or when operand bounds are not promised — do the truncation explicitly:

```python
def truncate_toward_zero(a: int, b: int) -> int:
    quotient = abs(a) // abs(b)
    if (a < 0) != (b < 0):
        quotient = -quotient
    return quotient
```

Divide the magnitudes, which floor-division does correctly because both are non-negative, then
reapply the sign. This is exact for integers of any size, and it is a better answer if the
interviewer pushes on why `int(a / b)` is safe.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
tokens = ["4","3","-"]
Expected: 1
The operand-order test. If the pops are bound the wrong way round this returns -1.
Cheap, and it fails instantly on the most common bug.
```

```text
tokens = ["7","-3","/"]
Expected: -2
Two bugs at once: it uses a negative literal ("-3" must not be read as the minus operator),
and the quotient is negative and inexact, so `//` returns -3 here instead of -2.
```

```text
tokens = ["-1","2","/"]
Expected: 0
Truncation where the magnitude is below 1. `//` gives -1. Catches any "round down" reasoning
that survived the previous test by accident.
```

```text
tokens = ["42"]
Expected: 42
No operator at all. Catches code that assumes the loop performs at least one pop, or that
returns something like stack.pop() after asserting len(stack) > 1.
```

```text
tokens = ["10","6","9","3","+","-11","*","/","*","17","+","5","+"]
Expected: 22
The official deep-nesting case: it mixes a negative literal, a division with a negative
divisor, and three levels of nesting. If this passes, the core logic is right.
```

```text
tokens = ["1"] * 5000 + ["+"] * 4999
Expected: 5000
Maximum stack depth with 9999 tokens. Catches a recursive implementation blowing Python's
frame limit, and catches an O(n^2) reduction being too slow.
```

---

# 18. Common Interview Mistakes

- **Popping the operands in the wrong order.** The single most common bug. `+` and `*` are
  commutative so they hide it; `-` and `/` expose it. Bind the first pop to `right`.
- **Using `//` for division.** The second most common bug, and the one the problem statement is
  practically shouting about. `-7 // 2 == -4`, but this problem wants `-3`.
- **Using `token.isdigit()` to detect numbers.** `"-11".isdigit()` is `False`, so the token gets
  treated as an operator and the stack underflows — usually surfacing as a confusing
  `IndexError` rather than a wrong answer.
- **Writing `if token in "+-*/"`.** A substring test on a string, not a membership test on a
  set. It happens to work for all real tokens here, but it returns `True` for `""` and it is the
  kind of thing that quietly breaks when the operator set grows to `"**"` or `"//"`.
- **Reaching for `eval()`.** It gives the wrong division semantics anyway (`eval("-7/2")` is a
  float, `//` floors), and proposing it in an interview reads as avoiding the question.
- **Building an explicit expression tree first.** Correct, but two passes and a node class where
  one pass and a list will do. Mention that the stack *is* the tree traversal; do not construct
  the tree.
- **Recursing over the tokens.** Elegant, and it fails at `n = 10^4` with `RecursionError`
  because the depth can reach `n / 2`. See section 21.
- **Validating the input.** The statement guarantees well-formedness. Writing underflow checks
  is not wrong, but spend the time explaining the invariant instead — that is what is being
  assessed.
- **Claiming O(n) while using `pop(0)` or `insert`.** Both are O(n) on a Python list. If you say
  O(n), every list operation in the loop has to be at the *end* of the list.

---

# 19. Pattern Recognition

## Main Pattern

**Stack — postfix (RPN) evaluation; iterative post-order collapse of an expression tree.**

## What clues should make me think of it?

- The input has a **recursive grammar** but is presented as a **flat sequence**. That combination
  almost always means "a stack rebuilds the structure in one pass".
- An item in the sequence needs to be combined with **the most recently produced results**, and
  "most recent" is the only relationship that matters. Whenever you can say "last in, first
  out" about the dependency, a stack is the data structure.
- The brute force involves repeatedly **scanning for the next reducible spot** and splicing.
  That shape — find, reduce, repeat — is the quadratic sibling of a single stack pass, and the
  same conversion applies to bracket matching, string decoding and expression evaluation.
- Operators/closers arrive **after** the things they act on. (If they arrived *before*, you would
  scan right-to-left instead — that is prefix/Polish notation, same stack, opposite direction.)

## When should I NOT use this pattern?

- **Infix expressions** (`"3 + 4 * 2"`). A plain value stack is not enough because precedence and
  parentheses are unresolved. You need the shunting-yard algorithm (two stacks: values and
  operators) or precedence-climbing recursive descent.
- **When operands have variable arity** — e.g. a `sum` operator taking however many values are
  pending. Postfix with fixed arity is what makes "pop exactly two" valid; variable arity needs
  an explicit count token or a different encoding.
- **When you need the tree itself** (to print it, optimise it, or re-emit it in another
  notation). Then build nodes rather than values — same one-pass stack, but push `TreeNode`s.
- **When the sequence has no LIFO structure at all** — if an element must combine with the
  *oldest* pending item, that is a queue, and if it must combine with the *largest*, that is a
  heap.

## Related pattern

The closest neighbour in this list is problem 32, *Valid Parentheses*: same one-pass stack, same
"the thing I just met must pair with the most recent unmatched thing" logic — except it pushes
symbols and checks matches instead of pushing values and computing them. Problem 45, *Asteroid
Collision*, is the same skeleton again with a survival rule instead of an arithmetic one. Once
you see all three as "collapse a flat sequence using the most recent pending items", they stop
being three separate problems.

The generalisation upward is **shunting-yard**, which converts infix to postfix and then feeds
exactly this evaluator — which is why this problem is a standard warm-up for "write a
calculator".

---

# 20. Interview Follow-Ups

**"Do it with O(1) extra space."**
Reuse the input list as the stack. Keep an index `top`; write parsed integers into `tokens[top]`
and read operands from `tokens[top-1]` and `tokens[top-2]`. Since operators consume two slots and
produce one, `top` never exceeds the read position, so nothing is overwritten before it is read.
O(n) time, O(1) auxiliary, at the cost of destroying the caller's array.

**"Now evaluate prefix (Polish) notation, e.g. `["*", "+", "2", "1", "3"]`."**
Same algorithm, scanning **right to left**, and the pop order flips: the first value you pop is
now the *left* operand. That flip is the natural check of whether you understood the stack
argument or memorised "first pop is right".

**"Convert an infix expression to RPN."**
Shunting-yard: one output list and one operator stack. Numbers go straight to the output;
an operator pops higher-or-equal-precedence operators to the output before being pushed;
`(` pushes, `)` pops until the matching `(`. Then run today's evaluator on the result.

**"What if the expression might be invalid?"**
Two checks cover everything: before each operator, require `len(stack) >= 2` (otherwise "not
enough operands"); after the loop, require `len(stack) == 1` (otherwise "leftover operands", as
in `["1","2"]`). Both are O(1) additions.

**"Support unary minus."**
It needs its own token — say `"~"` — because a binary and unary `-` are genuinely
indistinguishable in postfix otherwise. Then pop one value instead of two. This is a good
question to ask *back* if the input format is ever ambiguous.

**"What if values can exceed 64 bits?"**
Python is already fine, but the `int(a / b)` shortcut is not: beyond `2^53` the float conversion
itself becomes lossy, and the argument in section 12 collapses. Switch to the explicit
`abs()`-and-sign truncation from section 16.

**"What if operands are floats?"**
Drop the truncation entirely and push `float(token)`. Everything else is unchanged — which is a
nice demonstration that the stack machinery is independent of the value type.

---

# 21. Alternative Optimal Approach

**Right-to-left recursive descent.**

The last token of an RPN expression is always the root operator. Its right operand is the
subexpression that ends just before it, and its left operand is the subexpression that ends just
before *that*. So you can parse backwards, recursively, without any explicit stack — the call
stack does the work.

```python
class SolutionRecursive:
    def evalRPN(self, tokens: List[str]) -> int:
        position = len(tokens) - 1  # we consume the token list from the right

        def evaluate() -> int:
            nonlocal position
            token = tokens[position]
            position -= 1

            if token not in ("+", "-", "*", "/"):
                return int(token)

            # The subexpression nearer the end is the RIGHT operand, so it must
            # be parsed first even though it is written second.
            right = evaluate()
            left = evaluate()

            if token == "+":
                return left + right
            if token == "-":
                return left - right
            if token == "*":
                return left * right
            return int(left / right)

        return evaluate()
```

- Time: **O(n)** — each token is consumed exactly once by the shared `position` cursor.
- Space: **O(d)** call frames, where `d` is the depth of the expression tree.

Why it is worth knowing: it makes the tree structure explicit, and it is the clearest possible
demonstration of the operand-order rule — `right = evaluate()` comes **first** in the source
because the right operand is nearer the end of the token list. If you can explain that line, you
understand the pop order in the iterative version too.

Why it is *not* the answer to give: `d` can be `n / 2`. On the legal input
`["1"] * 5000 + ["+"] * 4999` the recursion is 5000 frames deep and Python raises
`RecursionError` at its default limit of 1000. You would have to raise the limit manually, which
is a bad look and risks a real stack overflow. The iterative stack version has no such ceiling —
that is not a stylistic preference, it is a correctness difference on the stated constraints.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** Stack — one left-to-right pass over a postfix token list
**Brute Force:** Repeatedly find the leftmost operator, replace it and the two tokens before it
with their value, loop until one token remains
**Brute Time:** O(n²) — `(n−1)/2` reductions, each with an O(n) scan and an O(n) list splice
**Bottleneck:** Every reduction restarts the scan at index 0 and memmoves the tail; values are
round-tripped through strings
**Key Insight:** In postfix, an operator's operands are always the two most recently completed
values — "most recent first" is the definition of a stack, and the token list is the post-order
traversal of the expression tree
**Optimal Algorithm:** Number → push `int(token)`; operator → `right = pop()`, `left = pop()`,
push `op(left, right)`; return `stack[-1]`
**Optimal Time:** O(n) — `n` appends, `2k` pops, all O(1)
**Optimal Space:** O(n) worst case (all numbers first, then all operators); O(1) auxiliary if
you reuse the input array
**Invariant:** After `t` tokens, the stack holds the values of the maximal complete
subexpressions of `tokens[0..t-1]`, bottom to top, left to right
**Main Edge Case:** `["7","-3","/"] → -2` — a negative literal *and* truncation toward zero in
one input
**Main Coding Trap:** First pop is the **right** operand, and `/` is `int(a / b)`, never `a // b`

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository contains only the problem-list CSV files — no source directories, no Python,
Java, C++ or notebook files. Searching by problem title, by the LeetCode slug
`evaluate-reverse-polish-notation`, and by the normalised filename
`150_evaluate_reverse_polish_notation` turned up nothing to audit.

If an implementation appears here later, four checks settle whether it is correct: (a) is the
first `pop()` bound to the **right** operand; (b) is division `int(a / b)` or an explicit
sign-and-magnitude truncation rather than `//`; (c) is token classification exact membership in
the four-operator set rather than `isdigit()` or a substring test, so that `"-11"` parses as a
number; and (d) is it iterative rather than recursive, since a recursive evaluator raises
`RecursionError` on the legal 10⁴-token right-leaning input.
