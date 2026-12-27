# 1071. Greatest Common Divisor of Strings: model 7-step loop

[LeetCode 1071](https://leetcode.com/problems/greatest-common-divisor-of-strings/) · Day 36, optional · Tools allowed: Days 1 to 36 (bits and number theory, Day 36)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ lengths ≤ 1000, uppercase letters [Likely].
- O(n + m) with the gcd of lengths [Certain].

**Common wrong turn here:** taking the common prefix (it need not divide either string).

## 2. Contract
- **Input:** `str1`, `str2`.
- **Output:** the longest x with both strings equal to x repeated, or "" [Certain].
- **Edge cases the output must handle:**
  - no divisor ("");
  - one string divides the other;
  - equal strings.

**Common wrong turn here:** returning the shortest divisor.

## 3. Brute force
Try every prefix length of the shorter string from longest down; test whether repeating it rebuilds both. Time O(min · (n + m)), space O(n + m) [Certain].

**Common wrong turn here:** checking only one of the strings.

## 4. Target complexity
O(n + m) [Certain].

**Common wrong turn here:** nothing faster: both strings are read.

## 5. Redundancy
> Trying every length ignores that a common divisor exists only if str1 + str2 = str2 + str1, and then the longest has length gcd(n, m).

**Common wrong turn here:** not naming the concatenation test.

## 6. Tool and invariant
> If str1 + str2 = str2 + str1, both are powers of a common primitive word w, so the longest common divisor is w repeated gcd(n, m) / |w| times, which is the prefix of length gcd(n, m).

**Common wrong turn here:** skipping the concatenation check.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. If str1 + str2 != str2 + str1, return "".
2. g = gcd(len1, len2).
3. Return str1[:g].

| Input | Expected | What it catches |
|---|---|---|
| `str1 = "ABCABC", str2 = "ABC"` | `"ABC"` | one divides the other |
| `str1 = "ABABAB", str2 = "ABAB"` | `"AB"` | gcd of lengths |
| `str1 = "LEET", str2 = "CODE"` | `""` | none |
| `str1 = "A", str2 = "A"` | `"A"` | equal |

**Common wrong turn here:** no 'none' test.

## If you got stuck
- **At step 3:** a comprehension gap. Check 'ABABAB' + 'ABAB' against the other order.
- **At step 5:** the real algorithmic difficulty. What does commuting concatenation tell you?
- **At step 7:** an implementation problem. Use the gcd of the lengths.
