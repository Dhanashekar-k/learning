# Count number of odd digits in a number: model 7-step loop

[Count number of odd digits in a number (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/count-number-of-odd-digits-in-a-number?category=basic-maths&source=strivers-a2z-dsa-sheet) · Day 2, optional · Tools allowed: Days 1 to 2 (loops, arithmetic, lists and strings from the Python fluency course)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `countOddDigit(self, n)` for n ≥ 0 [Unclear].

## 1. Constraints
- 0 ≤ n ≤ about 10^9 [Unclear].
- One step per digit [Certain].

**Common wrong turn here:** treating n itself as odd or even instead of its digits.

## 2. Contract
- **Input:** an integer n ≥ 0.
- **Output:** how many decimal digits of n are odd [Certain].
- **Edge cases the output must handle:**
  - n = 0 (0 is even: answer 0);
  - all digits odd;
  - all digits even.

**Common wrong turn here:** counting odd positions instead of odd digits.

## 3. Brute force
Convert to a string and count characters in '13579'. Time O(d), space O(d) [Certain].

**Common wrong turn here:** testing the character '1' == 1 (a string never equals an int).

## 4. Target complexity
O(d) time, O(1) space [Certain].

**Common wrong turn here:** expecting better than one look per digit.

## 5. Redundancy
> The string version allocates the whole decimal form, though n % 10 exposes the last digit and n // 10 drops it, so a counter is enough.

**Common wrong turn here:** not naming the % 10 / // 10 pair.

## 6. Tool and invariant
> While n > 0, test `n % 10` for oddness and then `n //= 10`; for n = 0 the loop does not run and the answer is 0, which is correct because 0 is even.

**Common wrong turn here:** returning 1 for n = 0 by copying the digit-count special case.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. count = 0.
2. Loop: if n % 10 is odd, count += 1; n //= 10.
3. Return count.

| Input | Expected | What it catches |
|---|---|---|
| `n = 135` | `3` | all odd |
| `n = 2468` | `0` | all even |
| `n = 0` | `0` | zero is even |
| `n = 1020304` | `2` | zeros inside |
| `n = 7` | `1` | one digit |

**Common wrong turn here:** no n = 0 test.

## If you got stuck
- **At step 3:** a comprehension gap. Which digits of 1020304 are odd?
- **At step 5:** the real algorithmic difficulty. How do you read and drop the last digit?
- **At step 7:** an implementation problem. Do not special-case 0 here.
