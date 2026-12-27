# 10. Regular Expression Matching: model 7-step loop

[LeetCode 10](https://leetcode.com/problems/regular-expression-matching/) · Day 35, coverage set · Tools allowed: Days 1 to 35 (two-string DP, Day 30; memoised search, Day 33).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ len(s) ≤ 20; 1 ≤ len(p) ≤ 20; s is lowercase; p has lowercase, "." and "*", and every "*" follows a valid character [Likely].
- Plain backtracking is exponential on patterns like "a*a*a*…c"; the DP has at most 21 × 21 states [Certain].

**Common wrong turn here:** treating "*" as a wildcard on its own (it modifies the character before it).

## 2. Contract
- **Input:** `s` and `p`.
- **Output:** `True` if p matches all of s, where "." matches any character and "x*" matches zero or more x [Certain].
- **Edge cases the output must handle:**
  - "x*" matching zero characters;
  - ".*" matching anything;
  - a pattern longer than the string that still matches.

**Common wrong turn here:** partial matches (the whole string must match).

## 3. Brute force
`match(i, j)`: if p[j + 1] is "*", either skip "x*" or, if s[i] matches x, consume s[i] and stay on j; otherwise both characters must match and advance. Plain recursion. Time exponential, space O(m + n) [Certain].

**Common wrong turn here:** consuming at least one character for "x*".

## 4. Target complexity
O(m·n) time and space [Certain].

**Common wrong turn here:** converting to Python's `re` module, which is not the point.

## 5. Redundancy
> Backtracking tries the same (position in s, position in p) pair through many different ways of expanding the stars, though whether the rest matches depends only on that pair, so one boolean per pair suffices.

**Common wrong turn here:** "backtracking repeats" without naming the index pair as the state.

## 6. Tool and invariant
> `dp[i][j]` = s[i:] matches p[j:]; if p[j + 1] == "*": `dp[i][j] = dp[i][j + 2] or (first and dp[i + 1][j])`, else `first and dp[i + 1][j + 1]`, where `first` means i < m and p[j] matches s[i].

**Common wrong turn here:** filling the table in the wrong order (needs i and j decreasing).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `dp[m][n] = True`; fill i from m down to 0 and j from n − 1 down to 0.
2. Apply the two cases above.
3. Return `dp[0][0]`.

| Input | Expected | What it catches |
|---|---|---|
| `s = "aa", p = "a"` | `False` | whole-string match |
| `s = "aa", p = "a*"` | `True` | star repeats |
| `s = "ab", p = ".*"` | `True` | dot-star |
| `s = "aab", p = "c*a*b"` | `True` | star matching zero |
| `s = "mississippi", p = "mis*is*p*."` | `False` | the ordinary case |
| `s = "aaaaaaaaab", p = "a*a*a*a*a*c"` | `False` | exponential backtracking |

**Common wrong turn here:** no test where a star must match zero characters.

## If you got stuck
- **At step 3:** a comprehension gap. Match "aab" with "c*a*b" by hand.
- **At step 5:** the real algorithmic difficulty. The state is the pair of positions; a star either is skipped or eats one character.
- **At step 7:** an implementation problem. The base row i = m still needs filling (stars can match empty).
