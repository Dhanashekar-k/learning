# Largest Odd Number in a String: model 7-step loop

[Largest Odd Number in a String (LeetCode 1903, Striver A2Z item)](https://leetcode.com/problems/largest-odd-number-in-string/) · Day 3, optional · Tools allowed: Days 1 to 3 (hash maps, sets and counting, Day 3)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ len(num) ≤ 10^5; digits only, no leading zeros [Likely].
- One backward scan [Certain].

**Common wrong turn here:** converting the string to an integer and trying substrings numerically.

## 2. Contract
- **Input:** `num`, a decimal string.
- **Output:** the largest-valued odd substring (as a string), or "" [Certain].
- **Edge cases the output must handle:**
  - no odd digit ("");
  - last digit odd (the whole string);
  - the only odd digit is the first.

**Common wrong turn here:** returning the largest odd digit rather than the longest prefix.

## 3. Brute force
Try every substring, keep the odd ones, and compare by (length, value). Time O(n^3) with string comparisons, space O(n) [Certain].

**Common wrong turn here:** comparing numeric strings lexicographically without length first.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> Trying all substrings ignores that, with no leading zeros, a longer number is larger, so the best odd substring is the longest prefix ending at the last odd digit.

**Common wrong turn here:** missing the 'longest prefix' argument.

## 6. Tool and invariant
> Scan from the right; the first odd digit at index i gives the answer num[:i + 1].

**Common wrong turn here:** scanning from the left and stopping at the first odd digit.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. For i from n − 1 down to 0:
2. if num[i] is odd, return num[:i + 1].
3. Return "".

| Input | Expected | What it catches |
|---|---|---|
| `num = "52"` | `"5"` | the ordinary case |
| `num = "4206"` | `""` | no odd digit |
| `num = "35427"` | `"35427"` | whole string |
| `num = "1000"` | `"1"` | only the first digit is odd |

**Common wrong turn here:** no all-even test.

## If you got stuck
- **At step 3:** a comprehension gap. Which substrings of '52' are odd?
- **At step 5:** the real algorithmic difficulty. Why is a prefix always best?
- **At step 7:** an implementation problem. Scan from the right.
