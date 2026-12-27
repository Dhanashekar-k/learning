# Factorial of a given number: model 7-step loop

[Factorial of a given number (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/factorial-of-a-given-number-i?category=basic-maths&source=strivers-a2z-dsa-sheet) · Day 2, optional · Tools allowed: Days 1 to 2 (loops, arithmetic, lists and strings from the Python fluency course)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `factorial(self, n)` returning n! exactly (Python integers do not overflow) [Unclear]. The site may cap n or ask for a modulus.

## 1. Constraints
- 0 ≤ n ≤ about 20 for 64-bit languages; Python handles larger n exactly [Unclear].
- n multiplications [Certain].

**Common wrong turn here:** returning 0 for 0! (it is 1).

## 2. Contract
- **Input:** an integer n ≥ 0.
- **Output:** n! = 1 · 2 · … · n, with 0! = 1 [Certain].
- **Edge cases the output must handle:**
  - n = 0 (1);
  - n = 1 (1);
  - n = 20 (exceeds 32-bit; fits 64-bit).

**Common wrong turn here:** starting the product at 0.

## 3. Brute force
Recursion n · (n − 1)!. Time O(n) multiplications, space O(n) stack [Certain].

**Common wrong turn here:** no base case for 0.

## 4. Target complexity
O(n) multiplications, O(1) extra space [Certain].

**Common wrong turn here:** expecting O(1): there is no closed form for n! as an exact integer.

## 5. Redundancy
> The recursion keeps n stack frames alive only to multiply on the way back, though the product can be accumulated left to right in one variable.

**Common wrong turn here:** treating recursion depth as harmless for large n.

## 6. Tool and invariant
> `prod` = k! after processing k; multiply by k + 1 for the next step, starting from prod = 1.

**Common wrong turn here:** looping from 0, which multiplies by zero.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. prod = 1.
2. For k from 2 to n, prod *= k.
3. Return prod.

| Input | Expected | What it catches |
|---|---|---|
| `n = 5` | `120` | the ordinary case |
| `n = 0` | `1` | zero |
| `n = 1` | `1` | one |
| `n = 10` | `3628800` | larger |
| `n = 20` | `2432902008176640000` | 64-bit boundary |

**Common wrong turn here:** no 0! test.

## If you got stuck
- **At step 3:** a comprehension gap. Why is 0! defined as 1?
- **At step 5:** the real algorithmic difficulty. What does the recursion keep that a loop does not need?
- **At step 7:** an implementation problem. Start at 1 and loop from 2.
