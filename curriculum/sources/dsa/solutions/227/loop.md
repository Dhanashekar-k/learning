# 227. Basic Calculator II: model 7-step loop

[LeetCode 227](https://leetcode.com/problems/basic-calculator-ii/) · Day 8, optional · Tools allowed: Days 1 to 8 (stacks, Day 8)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ len(s) ≤ 3·10^5; non-negative integers, + − * / and spaces; no parentheses; valid expression; division truncates toward zero [Likely].
- One pass with a stack is O(n) [Certain].

**Common wrong turn here:** using eval, which is not allowed and uses floor division semantics for negatives in Python.

## 2. Contract
- **Input:** `s`.
- **Output:** the integer value, with * and / before + and −, integer division truncating toward zero [Certain].
- **Edge cases the output must handle:**
  - spaces everywhere;
  - multi-digit numbers;
  - a division whose partial result is negative (truncate toward zero).

**Common wrong turn here:** evaluating left to right without precedence.

## 3. Brute force
Tokenise, then repeatedly find the first * or /, replace its three tokens with the result, then do the same for + and −. Time O(n^2), space O(n) [Certain].

**Common wrong turn here:** Python's // for negative operands (it floors).

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** building a full expression tree.

## 5. Redundancy
> Rescanning the token list after every reduction repeats work, though additive terms can be pushed as signed numbers on a stack while * and / are applied immediately to the top, leaving a sum at the end.

**Common wrong turn here:** not naming the signed-term stack.

## 6. Tool and invariant
> The stack holds signed terms whose sum is the value of the processed prefix; on reading number num with the pending operator op: + pushes num, − pushes −num, * replaces top with top · num, / replaces top with int(top / num) truncated toward zero.

**Common wrong turn here:** truncating with // on a negative top.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Scan characters, building num; op starts as '+'.
2. At an operator or the end, apply the pending op to the stack and store the new op.
3. Return sum(stack).

| Input | Expected | What it catches |
|---|---|---|
| `s = "3+2*2"` | `7` | precedence |
| `s = " 3/2 "` | `1` | spaces and division |
| `s = " 3+5 / 2 "` | `5` | the ordinary case |
| `s = "14-3/2"` | `13` | subtraction |
| `s = "1-5/2"` | `-1` | negative term truncates toward zero |

**Common wrong turn here:** no truncate-toward-zero test.

## If you got stuck
- **At step 3:** a comprehension gap. Evaluate '1-5/2' with the stack.
- **At step 5:** the real algorithmic difficulty. Why can + and − wait until the end?
- **At step 7:** an implementation problem. Use int(a / b) or sign handling, not //.
