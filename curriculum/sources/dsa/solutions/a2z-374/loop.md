# Palindrome Number: model 7-step loop

[Palindrome Number (LeetCode 9, Striver A2Z item)](https://leetcode.com/problems/palindrome-number/) · Day 2, optional · Tools allowed: Days 1 to 2 (loops, arithmetic, lists and strings from the Python fluency course)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- −2^31 ≤ x ≤ 2^31 − 1 [Likely].
- Reversing digits takes one step per digit [Certain].

**Common wrong turn here:** forgetting that negative numbers are never palindromes (the minus sign has no mirror).

## 2. Contract
- **Input:** an integer x.
- **Output:** `True` if x reads the same forwards and backwards in decimal [Certain].
- **Edge cases the output must handle:**
  - negative x (False);
  - x = 0 (True);
  - numbers ending in 0 such as 10 (False).

**Common wrong turn here:** treating 10 as a palindrome because its reverse 01 is 1.

## 3. Brute force
Compare `str(x)` with its reverse. Time O(d), space O(d) [Certain].

**Common wrong turn here:** stripping the minus sign before comparing.

## 4. Target complexity
O(d) time, O(1) space [Certain].

**Common wrong turn here:** assuming string reversal is not allowed (LeetCode's follow-up asks for it without strings).

## 5. Redundancy
> Reversing the whole number does twice the needed work, though comparing the left half with the reversed right half answers the question once half the digits are reversed.

**Common wrong turn here:** missing that only half needs reversing.

## 6. Tool and invariant
> Pop digits from x into `rev` while x > rev; then x is a palindrome when x == rev (even length) or x == rev // 10 (odd length).

**Common wrong turn here:** running the loop while x > 0, which reverses everything (fine but not the half trick).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Reject x < 0 and nonzero x ending in 0.
2. Move digits into rev while x > rev.
3. Compare x with rev or rev // 10.

| Input | Expected | What it catches |
|---|---|---|
| `x = 121` | `True` | odd length |
| `x = -121` | `False` | negative |
| `x = 10` | `False` | trailing zero |
| `x = 0` | `True` | zero |
| `x = 1221` | `True` | even length |

**Common wrong turn here:** no trailing-zero test.

## If you got stuck
- **At step 3:** a comprehension gap. Why is −121 not a palindrome?
- **At step 5:** the real algorithmic difficulty. When do you know you have reversed half the digits?
- **At step 7:** an implementation problem. Reject trailing zeros first, or 10 passes.
