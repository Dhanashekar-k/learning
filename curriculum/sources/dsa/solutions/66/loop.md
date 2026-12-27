# 66. Plus One: model 7-step loop

[LeetCode 66](https://leetcode.com/problems/plus-one/) · Day 7, coverage set · Tools allowed: Days 1 to 7 (array simulation from the matrices and simulation coverage lesson).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Between 1 and 100 digits, each 0 to 9, most significant first, no leading zeros [Likely].
- 100 digits exceed any fixed-width integer in most languages; Python's integers would cope, but the point is digit arithmetic [Certain].

**Common wrong turn here:** relying on converting to an integer; it works in Python but would overflow in an interview in Java or C++, and interviewers ask for the digit method.

## 2. Contract
- **Input:** a list `digits` representing a non-negative integer.
- **Output:** the digits of that integer plus one, in the same format [Certain].
- **Edge cases the output must handle:**
  - a trailing 9 that carries (`[1, 9]` gives `[2, 0]`);
  - all 9s, which grows by one digit (`[9, 9]` gives `[1, 0, 0]`);
  - a single digit;
  - the number 0 (`[0]` gives `[1]`).

**Common wrong turn here:** returning the digits reversed or with a leading zero.

## 3. Brute force
Join the digits into an integer, add one, split it back into digits. Time O(n), space O(n); relies on unbounded integers [Certain].

**Common wrong turn here:** converting through floating point, which loses precision beyond 15 or so digits.

## 4. Target complexity
O(n) time in the worst case (all 9s); O(1) amortised when the last digit is not 9 [Certain].

**Common wrong turn here:** thinking a better worst case is possible; all 9s must all change.

## 5. Redundancy
> The brute force converts every digit to a number and back, though adding one changes only the trailing run of 9s and the digit just before it.

**Common wrong turn here:** "the conversion is slow"; it is O(n), the issue is that it relies on big integers.

## 6. Tool and invariant
> Walk from the last digit leftwards carrying one: every digit to the right of the current position is already final (a 9 turned into 0), so the first digit below 9 absorbs the carry and the walk stops; if none does, a new leading 1 is needed.

**Common wrong turn here:** continuing the loop after the carry is absorbed, which adds one to more than one digit.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. For i from n − 1 down to 0: if `digits[i] < 9`, increment it and return the list.
2. Otherwise set `digits[i] = 0` and continue left.
3. After the loop (all were 9s), return `[1] + digits`.

| Input | Expected | What it catches |
|---|---|---|
| `digits = [1, 2, 3]` | `[1, 2, 4]` | no carry |
| `digits = [4, 3, 2, 1]` | `[4, 3, 2, 2]` | the ordinary case |
| `digits = [9]` | `[1, 0]` | a single 9 grows |
| `digits = [9, 9, 9]` | `[1, 0, 0, 0]` | all 9s |
| `digits = [0]` | `[1]` | zero |
| `digits = [1, 9, 9]` | `[2, 0, 0]` | a carry through several 9s that stops |

**Common wrong turn here:** forgetting the all-9s case, which returns `[0, 0, 0]`.

## If you got stuck
- **At step 3:** a comprehension gap. Add one by hand to 199 and to 999 and watch which digits change.
- **At step 5:** the real algorithmic difficulty here is small: only the trailing 9s and one more digit change.
- **At step 7:** an implementation problem. Return as soon as a digit below 9 is incremented, and handle the all-9s case after the loop.
