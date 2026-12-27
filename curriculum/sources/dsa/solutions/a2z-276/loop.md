# Different Ways to Evaluate a Boolean Expression: model 7-step loop

[Different Ways to Evaluate a Boolean Expression](https://takeuforward.org/practice/dsa/different-ways-to-evaluate-a-boolean-expression?category=mcm-dp&source=strivers-a2z-dsa-sheet) (takeUforward, Striver A2Z item) · Day 49 (coverage) · Tools allowed: Days 1 to 49 (interval DP, Day 43).

The input format here is from memory of the classic version [Unclear]: a string alternating operands 'T'/'F' and operators '&', '|', '^'; the output is the number of ways to fully parenthesise it so it evaluates to true, modulo 10^9 + 7. The method name `evaluateExp(exp)` is chosen here [Unclear].

## 1. Constraints
- Length up to about 200 characters [Unclear].
- Parenthesisations are Catalan-many; interval DP over operands with (true, false) counts is O(m^3) for m operands [Certain].

**Common wrong turn here:** counting only the ways to make each side true, which loses the cases where false sides combine into true (for '|', '^').

## 2. Contract
- **Input:** `exp`.
- **Output:** the number of parenthesisations evaluating to true, mod 10^9 + 7 [Certain].
- **Edge cases the output must handle:**
  - one operand ("T" → 1, "F" → 0);
  - all operators the same;
  - expressions where no parenthesisation works.

**Common wrong turn here:** treating operators as having precedence.

## 3. Brute force
Split at every operator, recursively count (true, false) ways for both sides, and combine, without memoisation. Time exponential, space O(m) [Certain].

**Common wrong turn here:** splitting at operand positions.

## 4. Target complexity
O(m^3) [Certain].

**Common wrong turn here:** evaluating every full parenthesisation separately.

## 5. Redundancy
> The recursion recounts the same sub-expressions many times, though the (true, false) counts of operands i..j depend only on (i, j), so an interval table fills each once.

**Common wrong turn here:** storing only the true count.

## 6. Tool and invariant
> For operands i..j, T[i][j] and F[i][j] count parenthesisations giving true and false; splitting at operator k combines (lt, lf) and (rt, rf) by the operator's truth table: '&' true = lt·rt; '|' true = total − lf·rf; '^' true = lt·rf + lf·rt; false is total − true.

**Common wrong turn here:** forgetting that total = (lt + lf)(rt + rf) for each split.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Operands at even indices, operators at odd.
2. Fill T and F by increasing interval length, summing over splits, modulo 10^9 + 7.
3. Return T over the whole range.

| Input | Expected | What it catches |
|---|---|---|
| `exp = "T\|T&F^T"` | `4` | the ordinary case |
| `exp = "T^F\|F"` | `2` | false sides making true |
| `exp = "T"` | `1` | one true operand |
| `exp = "F"` | `0` | one false operand |
| `exp = "F&T&F"` | `0` | no way to be true |

**Common wrong turn here:** no single-operand test.

## If you got stuck
- **At step 3:** a comprehension gap. List the parenthesisations of "T^F|F".
- **At step 5:** the real algorithmic difficulty. Why do you need false counts too?
- **At step 7:** an implementation problem. Combine with each operator's truth table; take the modulus.
