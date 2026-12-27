# Minimum insertions to make string palindrome: model 7-step loop

[Minimum Insertion Steps to Make a String Palindrome (LeetCode 1312, Striver A2Z item)](https://leetcode.com/problems/minimum-insertion-steps-to-make-a-string-palindrome/) · Day 30, optional · Tools allowed: Days 1 to 30 (sequence DP on one or two strings, Day 30)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ |s| ≤ 500, lowercase [Likely].
- O(n²) = 2.5 · 10^5 states [Certain].

**Common wrong turn here:** counting mismatched pairs from the two ends (the cheapest fix may skip characters).

## 2. Contract
- **Input:** `s`.
- **Output:** the least insertions that make s a palindrome [Certain].
- **Edge cases the output must handle:**
  - already a palindrome (0);
  - all distinct (n − 1);
  - one character.

**Common wrong turn here:** counting deletions as different from insertions (the numbers are equal).

## 3. Brute force
f(i, j) = 0 if i ≥ j; f(i + 1, j − 1) if s[i] = s[j]; else 1 + min(f(i + 1, j), f(i, j − 1)); plain recursion. Time O(2^n), space O(n) [Certain].

**Common wrong turn here:** using i > j as the only base case (i = j is a palindrome too).

## 4. Target complexity
O(n²) [Certain].

**Common wrong turn here:** nothing much faster for general strings.

## 5. Redundancy
> The recursion visits each (i, j) interval along many branches, though the answer for an interval depends only on its two inner intervals, so an n × n table (or n − LPS) computes each once.

**Common wrong turn here:** not naming the interval state.

## 6. Tool and invariant
> dp[i][j] = least insertions for s[i..j]; filled by increasing length; equal ends cost nothing, otherwise pay 1 and drop one end.

**Common wrong turn here:** filling rows top to bottom (dp[i + 1] must be ready first).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. dp over intervals, i from n − 1 down to 0, j from i + 1 up.
2. Apply the recurrence.
3. Return dp[0][n − 1].

| Input | Expected | What it catches |
|---|---|---|
| `s = "zzazz"` | `0` | already a palindrome |
| `s = "mbadm"` | `2` | the ordinary case |
| `s = "leetcode"` | `5` | longer |
| `s = "a"` | `0` | one character |

**Common wrong turn here:** no palindrome test.

## If you got stuck
- **At step 3:** a comprehension gap. Find the longest palindromic subsequence of 'mbadm'.
- **At step 5:** the real algorithmic difficulty. What does an interval's answer depend on?
- **At step 7:** an implementation problem. Fill i downward.
