# 97. Interleaving String: model 7-step loop

[LeetCode 97](https://leetcode.com/problems/interleaving-string/) · Day 33 · Tools allowed: Days 1 to 33 (two-string DP, Day 30; memoised search, Day 33).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 0 ≤ len(s1), len(s2) ≤ 100; 0 ≤ len(s3) ≤ 200; lowercase [Likely].
- Plain recursion branches whenever both strings offer the next character: exponential. The DP has 101 × 101 states [Certain].

**Common wrong turn here:** greedily taking from s1 whenever it matches, which fails when s2 should have been used.

## 2. Contract
- **Input:** `s1`, `s2`, `s3`.
- **Output:** `True` if s3 can be formed by merging s1 and s2 while keeping each one's character order [Certain].
- **Edge cases the output must handle:**
  - lengths that do not add up (False immediately);
  - empty strings;
  - both strings offering the same next character.

**Common wrong turn here:** skipping the length check, which makes the DP index past s3.

## 3. Brute force
`go(i, j)`: s3[i + j] must come from s1[i] or s2[j]; recurse on whichever matches. Time O(2^(m+n)) worst case, space O(m + n) [Certain].

**Common wrong turn here:** tracking k = i + j separately as if it were independent.

## 4. Target complexity
O(m·n) time, O(n) space [Certain].

**Common wrong turn here:** a 3-D table over (i, j, k) when k = i + j.

## 5. Redundancy
> The recursion reaches the same (i, j) through many different orders of taking characters, though whether the rest can be completed depends only on (i, j), so one boolean per pair suffices.

**Common wrong turn here:** "branching repeats" without naming (i, j) as the state.

## 6. Tool and invariant
> `dp[i][j]` is true when s1[:i] and s2[:j] interleave to s3[:i + j]: it is `(dp[i−1][j] and s1[i−1] == s3[i+j−1]) or (dp[i][j−1] and s2[j−1] == s3[i+j−1])`.

**Common wrong turn here:** indexing s3 with i or j alone instead of i + j − 1.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. If `len(s1) + len(s2) != len(s3)`, return False.
2. One row `dp` over j; fill row 0, then each row i from the row above and the cell to the left.
3. Return `dp[n]`.

| Input | Expected | What it catches |
|---|---|---|
| `s1 = "aabcc", s2 = "dbbca", s3 = "aadbbcbcac"` | `True` | the ordinary case |
| `s1 = "aabcc", s2 = "dbbca", s3 = "aadbbbaccc"` | `False` | same letters, wrong order |
| `s1 = "", s2 = "", s3 = ""` | `True` | all empty |
| `s1 = "a", s2 = "", s3 = "a"` | `True` | one side empty |
| `s1 = "a", s2 = "b", s3 = "aab"` | `False` | lengths do not add up |
| `s1 = "aab", s2 = "aac", s3 = "aacaab"` | `True` | greedy from s1 fails |

**Common wrong turn here:** no test where the greedy choice is wrong.

## If you got stuck
- **At step 3:** a comprehension gap. Mark which characters of s3 come from s1 in the first test.
- **At step 5:** the real algorithmic difficulty. How many of each string have you used? That pair is the state.
- **At step 7:** an implementation problem. Length check first; s3 index is i + j − 1.
