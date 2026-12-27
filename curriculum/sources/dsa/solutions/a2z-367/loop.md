# Count all Digits of a Number: model 7-step loop

[Count all Digits of a Number (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/count-total-digits-in-a-number/1) · Day 2, optional · Tools allowed: Days 1 to 2 (loops, arithmetic, lists and strings from the Python fluency course)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `countDigits(self, n)` for an integer n ≥ 0, where 0 has one digit [Unclear].

## 1. Constraints
- 0 ≤ n ≤ 10^18 or so [Unclear].
- Repeated division takes one step per digit, at most about 19 [Certain].

**Common wrong turn here:** using floating-point log10, which is wrong for 0 and can misround near powers of ten.

## 2. Contract
- **Input:** an integer n ≥ 0.
- **Output:** the number of decimal digits of n [Certain].
- **Edge cases the output must handle:**
  - n = 0 (one digit);
  - powers of ten such as 1000 (four digits);
  - n = 9 and n = 10 (the boundary).

**Common wrong turn here:** returning 0 for n = 0.

## 3. Brute force
Convert to a string and take its length. Time O(d), space O(d) for d digits [Certain].

**Common wrong turn here:** counting a minus sign as a digit if negatives were allowed (they are not here).

## 4. Target complexity
O(d) time, O(1) space [Certain].

**Common wrong turn here:** expecting O(1): the number has d digits to look at.

## 5. Redundancy
> Building the whole decimal string allocates memory just to count it, though dividing by 10 removes one digit per step and needs only a counter.

**Common wrong turn here:** claiming the string method is wrong (it is fine; the point is the arithmetic pattern used by the next problems).

## 6. Tool and invariant
> While n > 0, `n //= 10` and count one digit; start the count at 1 when n is 0.

**Common wrong turn here:** a loop that runs zero times for n = 0.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Handle n = 0.
2. Divide by 10 until n is 0, counting steps.
3. Return the count.

| Input | Expected | What it catches |
|---|---|---|
| `n = 12345` | `5` | the ordinary case |
| `n = 0` | `1` | zero |
| `n = 9` | `1` | one digit |
| `n = 10` | `2` | boundary |
| `n = 1000` | `4` | power of ten |

**Common wrong turn here:** no n = 0 test.

## If you got stuck
- **At step 3:** a comprehension gap. How many digits does 1000 have, and why?
- **At step 5:** the real algorithmic difficulty. What does n // 10 do to the digits?
- **At step 7:** an implementation problem. Special-case 0 before the loop.
