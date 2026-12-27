# 43. Multiply Strings: model 7-step loop

[LeetCode 43](https://leetcode.com/problems/multiply-strings/) · Day 42, coverage set · Tools allowed: Days 1 to 42 (digit arithmetic, Day 36 coverage).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ len(num1), len(num2) ≤ 200; digits only, no leading zeros except "0"; converting to integers is not allowed [Likely].
- Schoolbook multiplication is O(m·n) = 4·10^4 digit products [Certain].

**Common wrong turn here:** `str(int(num1) * int(num2))`, which the problem forbids.

## 2. Contract
- **Input:** `num1`, `num2` as decimal strings.
- **Output:** their product as a decimal string without leading zeros [Certain].
- **Edge cases the output must handle:**
  - a zero operand ("0", not "000");
  - carries that create a new leading digit;
  - single digits.

**Common wrong turn here:** leaving leading zeros in the result.

## 3. Brute force
For each digit d of num2 (from the right), add num1 to a running total d times, shifted by the digit's position, using string addition. Time O(m · n · 9), space O(m + n) [Certain].

**Common wrong turn here:** adding num1 num2 times (up to 10^200 additions).

## 4. Target complexity
O(m·n) [Certain].

**Common wrong turn here:** Karatsuba, asymptotically faster but unnecessary for 200 digits.

## 5. Redundancy
> Repeated additions rebuild partial sums digit by digit, though the product of num1[i] and num2[j] always lands in positions i + j and i + j + 1 of an (m + n)-digit result, so one array of position totals with a final carry pass suffices.

**Common wrong turn here:** "additions repeat" without the position rule.

## 6. Tool and invariant
> `res[i + j + 1] += a_i · b_j` for all pairs (0-indexed from the left), then one right-to-left carry pass; the result has at most m + n digits.

**Common wrong turn here:** carrying during accumulation with the wrong position, which double-counts carries.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. If either is "0", return "0".
2. `res = [0] · (m + n)`; accumulate products at i + j + 1.
3. Carry from the right; strip leading zeros; join.

| Input | Expected | What it catches |
|---|---|---|
| `num1 = "2", num2 = "3"` | `"6"` | single digits |
| `num1 = "123", num2 = "456"` | `"56088"` | the ordinary case |
| `num1 = "0", num2 = "52"` | `"0"` | zero operand |
| `num1 = "9", num2 = "99"` | `"891"` | carries |
| `num1 = "999", num2 = "999"` | `"998001"` | full-length result |
| `num1 = "1", num2 = "1"` | `"1"` | identity |

**Common wrong turn here:** no zero test.

## If you got stuck
- **At step 3:** a comprehension gap. Multiply 123 by 456 on paper and note where each digit product lands.
- **At step 5:** the real algorithmic difficulty here is small: digit products land at fixed positions.
- **At step 7:** an implementation problem. Handle "0"; strip leading zeros.
