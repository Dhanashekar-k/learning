# Minimum insertions or deletions to convert string A to B: model 7-step loop

[Delete Operation for Two Strings (LeetCode 583, Striver A2Z item)](https://leetcode.com/problems/delete-operation-for-two-strings/) · Day 30, optional · Tools allowed: Days 1 to 30 (sequence DP on one or two strings, Day 30)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ |word1|, |word2| ≤ 500 [Likely].
- O(n · m) with LCS [Certain].

**Common wrong turn here:** edit distance with substitutions (only deletions are allowed here).

## 2. Contract
- **Input:** `word1`, `word2`.
- **Output:** the least deletions (in both strings) that make them equal [Certain].
- **Edge cases the output must handle:**
  - equal strings (0);
  - no common letter (n + m);
  - one inside the other.

**Common wrong turn here:** deleting only from one string.

## 3. Brute force
Recursion: equal first letters → drop both; else 1 + min(drop from word1, drop from word2). Time O(2^(n+m)), space O(n + m) [Certain].

**Common wrong turn here:** dropping both on a mismatch.

## 4. Target complexity
O(n · m) [Certain].

**Common wrong turn here:** nothing much faster in general.

## 5. Redundancy
> The recursion revisits the same suffix pairs, though the answer depends only on (i, j), and the kept letters form a common subsequence, so the answer is n + m − 2 · LCS.

**Common wrong turn here:** not naming the LCS link.

## 6. Tool and invariant
> cur[j] = LCS of word1[:i] and word2[:j]; the answer is n + m − 2 · LCS(n, m).

**Common wrong turn here:** subtracting LCS once.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Compute LCS with a rolling row.
2. Answer = n + m − 2 · LCS.
3. Return it.

| Input | Expected | What it catches |
|---|---|---|
| `word1 = "sea", word2 = "eat"` | `2` | the ordinary case |
| `word1 = "leetcode", word2 = "etco"` | `4` | one nearly inside the other |
| `word1 = "a", word2 = "a"` | `0` | equal |
| `word1 = "a", word2 = "b"` | `2` | nothing common |

**Common wrong turn here:** no equal-strings test.

## If you got stuck
- **At step 3:** a comprehension gap. Which letters survive in 'sea' and 'eat'?
- **At step 5:** the real algorithmic difficulty. What do the surviving letters form?
- **At step 7:** an implementation problem. Subtract twice the LCS.
