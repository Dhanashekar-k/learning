# 459. Repeated Substring Pattern: model 7-step loop

[LeetCode 459](https://leetcode.com/problems/repeated-substring-pattern/) · Day 37 · Tools allowed: Days 1 to 37 (prefix function, Day 37).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ len(s) ≤ 10^4, lowercase [Likely].
- Trying every divisor length d is O(n · d(n)), fine; the prefix function gives O(n) [Certain].

**Common wrong turn here:** testing only the first character's next occurrence as the period.

## 2. Contract
- **Input:** `s`.
- **Output:** `True` if s equals some proper substring repeated two or more times [Certain].
- **Edge cases the output must handle:**
  - one character (False);
  - all equal characters (True when length ≥ 2);
  - a border that does not divide the length.

**Common wrong turn here:** returning True for any string with a non-empty border, such as "abcab".

## 3. Brute force
For each length L dividing n with L < n, check whether `s[:L] · (n // L) == s`. Time O(n · d(n)), space O(n) [Certain].

**Common wrong turn here:** trying lengths that do not divide n.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** sorting characters or counting frequencies.

## 5. Redundancy
> Testing each divisor rebuilds and compares the whole string, though the prefix function gives the smallest period p = n − π[n − 1] in one pass, and s is a repetition exactly when p is a proper divisor of n.

**Common wrong turn here:** "checks repeat" without the period formula.

## 6. Tool and invariant
> With b = π[n − 1] the longest proper border, p = n − b is the smallest period of s; s is a repetition of a shorter block exactly when b > 0 and n % p == 0.

**Common wrong turn here:** forgetting the b > 0 condition (then p = n divides n trivially).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Compute π.
2. `b = π[n − 1]`, `p = n − b`.
3. Return `b > 0 and n % p == 0`.

| Input | Expected | What it catches |
|---|---|---|
| `s = "abab"` | `True` | the ordinary case |
| `s = "aba"` | `False` | border but not a repetition |
| `s = "abcabcabcabc"` | `True` | several repeats |
| `s = "a"` | `False` | one character |
| `s = "aaaa"` | `True` | all equal |
| `s = "abcab"` | `False` | border length not dividing |

**Common wrong turn here:** no test with a border whose period does not divide n.

## If you got stuck
- **At step 3:** a comprehension gap. Which block lengths could "abcabcabcabc" be built from?
- **At step 5:** the real algorithmic difficulty. Relate the longest border to the smallest period.
- **At step 7:** an implementation problem. Check both b > 0 and divisibility.
