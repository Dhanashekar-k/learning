# Return the Largest Digit in a Number: model 7-step loop

[Return the Largest Digit in a Number (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/return-the-largest-digit-in-a-number?category=basic-maths&source=strivers-a2z-dsa-sheet) · Day 2, optional · Tools allowed: Days 1 to 2 (loops, arithmetic, lists and strings from the Python fluency course)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `largestDigit(self, n)` for n ≥ 0 [Unclear].

## 1. Constraints
- 0 ≤ n ≤ about 10^9 [Unclear].
- One step per digit [Certain].

**Common wrong turn here:** returning the largest number formed instead of the largest digit.

## 2. Contract
- **Input:** an integer n ≥ 0.
- **Output:** the largest decimal digit of n [Certain].
- **Edge cases the output must handle:**
  - n = 0 (answer 0);
  - a 9 anywhere (can stop early);
  - repeated digits.

**Common wrong turn here:** starting the running maximum at 1, which breaks n = 0.

## 3. Brute force
`max(str(n))` converted back to int. Time O(d), space O(d) [Certain].

**Common wrong turn here:** comparing characters as strings and returning a string.

## 4. Target complexity
O(d) time, O(1) space [Certain].

**Common wrong turn here:** expecting to beat one look per digit.

## 5. Redundancy
> The string version builds every character just to take a maximum, though the digit loop can keep a running maximum (and stop at 9).

**Common wrong turn here:** not naming the running maximum.

## 6. Tool and invariant
> `best` = largest digit seen so far, starting from n % 10; read and drop digits with % 10 and // 10.

**Common wrong turn here:** a loop that never runs for n = 0 and leaves best undefined.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. best = 0.
2. Loop over digits, best = max(best, n % 10), n //= 10.
3. Return best.

| Input | Expected | What it catches |
|---|---|---|
| `n = 25843` | `8` | the ordinary case |
| `n = 0` | `0` | zero |
| `n = 1111` | `1` | repeated |
| `n = 9` | `9` | one digit |
| `n = 100` | `1` | zeros |

**Common wrong turn here:** no n = 0 test.

## If you got stuck
- **At step 3:** a comprehension gap. Find the largest digit of 25843 by hand.
- **At step 5:** the real algorithmic difficulty. What do you keep while reading digits?
- **At step 7:** an implementation problem. Initialise best to 0, which also handles n = 0.
