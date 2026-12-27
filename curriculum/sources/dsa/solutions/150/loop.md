# 150. Evaluate Reverse Polish Notation: model 7-step loop

[LeetCode 150](https://leetcode.com/problems/evaluate-reverse-polish-notation/) · Day 8, core · Tools allowed: Days 1 to 8 (stacks).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 10^4 tokens: integers in [-200, 200] or one of `+ - * /`; the expression is valid; every intermediate result fits in 32 bits; division truncates toward zero; no division by zero [Likely].
- Re-scanning after each operator is O(n^2) = 10^8: too slow in Python; O(n) fits [Certain].

**Common wrong turn here:** using Python's `//`, which floors toward negative infinity: `-7 // 2` is −4, but the answer must be −3.

## 2. Contract
- **Input:** a list of string tokens in postfix order.
- **Output:** the integer value of the expression [Certain].
- **Edge cases the output must handle:**
  - negative number tokens such as `"-11"` (not an operator);
  - division of a negative by a positive (truncation);
  - non-commutative operators (`-` and `/` take the earlier operand first);
  - a single number.

**Common wrong turn here:** treating every token that starts with `-` as the minus operator.

## 3. Brute force
Find the first operator, replace it and the two numbers before it with the result, and repeat. Time O(n^2), space O(n) [Certain].

**Common wrong turn here:** applying the operator to the operands in the wrong order (`b - a` instead of `a - b`).

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** building an expression tree first; it works but is two passes and more code.

## 5. Redundancy
> The brute force rescans the token list from the start after every operation, though each operator applies to the two most recent values not yet consumed.

**Common wrong turn here:** "list splicing is slow"; the rescans are the waste.

## 6. Tool and invariant
> A stack of values computed so far: after processing a prefix of the tokens, the stack holds exactly the values of its pending sub-expressions in order, so an operator pops the right operand, then the left one, and pushes the result.

**Common wrong turn here:** popping the left operand first.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. For each token: if it is one of the four operators, pop `b`, pop `a`, push `a op b` (division truncated toward zero); else push `int(token)`.
2. Return the single remaining value.

| Input | Expected | What it catches |
|---|---|---|
| `tokens = ["2", "1", "+", "3", "*"]` | `9` | the ordinary case |
| `tokens = ["4", "13", "5", "/", "+"]` | `6` | integer division |
| `tokens = ["10", "6", "9", "3", "+", "-11", "*", "/", "*", "17", "+", "5", "+"]` | `22` | a negative token and nested division |
| `tokens = ["-7", "2", "/"]` | `-3` | truncation toward zero |
| `tokens = ["3", "-4", "-"]` | `7` | operand order for `-` |
| `tokens = ["5"]` | `5` | a single number |

**Common wrong turn here:** truncating with `int(a / b)` without saying why it is safe: it goes through floating point, which is exact here because the values are small 32-bit integers.

## If you got stuck
- **At step 3:** a comprehension gap. Evaluate the first example by hand, writing down the numbers waiting for an operator.
- **At step 5:** the real algorithmic difficulty. The numbers waiting for an operator are exactly a stack.
- **At step 7:** an implementation problem. Operand order and truncation toward zero; test `["-7", "2", "/"]`.
