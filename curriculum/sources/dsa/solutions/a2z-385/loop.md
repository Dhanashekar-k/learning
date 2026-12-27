# Sum of Digits in a Given Number: model 7-step loop

[Sum of Digits (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/sum-of-digits1742/1) · Day 15, optional · Tools allowed: Days 1 to 15 (recursion, Day 15; sorting, Day 13)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `sumOfDigits(self, n)` for n ≥ 0, practised recursively [Unclear].

## 1. Constraints
- 0 ≤ n ≤ 10^9 [Unclear].
- One step per digit [Certain].

**Common wrong turn here:** summing the characters of str(n) as characters (they must be converted).

## 2. Contract
- **Input:** n.
- **Output:** the sum of the decimal digits of n [Certain].
- **Edge cases the output must handle:**
  - n = 0;
  - a single digit;
  - zeros inside the number.

**Common wrong turn here:** returning the digital root (repeated digit sum).

## 3. Brute force
Recursion: n % 10 + sumOfDigits(n // 10) with base case 0. Time O(d), space O(d) stack [Certain].

**Common wrong turn here:** base case at n < 10 returning 0.

## 4. Target complexity
O(d) time, O(1) space [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> The recursion keeps a frame per digit only to add on the way back, though a loop can add as it strips digits.

**Common wrong turn here:** not naming the running total.

## 6. Tool and invariant
> total + digit sum of n is invariant while moving n % 10 into total and dividing n by 10.

**Common wrong turn here:** forgetting the last digit when the loop stops at n < 10.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. total = 0.
2. While n: total += n % 10; n //= 10.
3. Return total.

| Input | Expected | What it catches |
|---|---|---|
| `n = 687` | `21` | the ordinary case |
| `n = 0` | `0` | zero |
| `n = 9` | `9` | one digit |
| `n = 1001` | `2` | zeros inside |

**Common wrong turn here:** no zero test.

## If you got stuck
- **At step 3:** a comprehension gap. Add the digits of 687.
- **At step 5:** the real algorithmic difficulty. What does each frame of the recursion hold?
- **At step 7:** an implementation problem. Loop while n > 0.
