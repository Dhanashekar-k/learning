# 72. Edit Distance: model 7-step loop

[LeetCode 72](https://leetcode.com/problems/edit-distance/) · Day 35, coverage set · Tools allowed: Days 1 to 35 (two-string DP, Day 30).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 0 ≤ len(word1), len(word2) ≤ 500, lowercase [Likely].
- O(m·n) = 2.5·10^5 cells [Certain].

**Common wrong turn here:** counting differing positions, which ignores insertions and deletions.

## 2. Contract
- **Input:** `word1`, `word2`.
- **Output:** the fewest single-character inserts, deletes and replacements turning word1 into word2 [Certain].
- **Edge cases the output must handle:**
  - an empty word (the other's length);
  - both empty (0);
  - identical words (0).

**Common wrong turn here:** forgetting the empty-string base row and column.

## 3. Brute force
`ed(i, j)` on suffixes: if the first characters match, `ed(i + 1, j + 1)`; else `1 + min(insert, delete, replace)`. Plain recursion. Time O(3^(m+n)), space O(m + n) [Certain].

**Common wrong turn here:** trying the three operations even when the characters match (correct, but slower).

## 4. Target complexity
O(m·n) time, O(n) space [Certain].

**Common wrong turn here:** keeping the full table when only the distance is needed.

## 5. Redundancy
> The recursion reaches the same pair of suffixes through many different operation orders, though the distance between them depends only on the pair, so one table cell per pair suffices.

**Common wrong turn here:** "branching repeats" without the pair of indices.

## 6. Tool and invariant
> `dp[i][j]` = edit distance between `word1[:i]` and `word2[:j]`: equal last characters give `dp[i−1][j−1]`, otherwise `1 + min(dp[i−1][j], dp[i][j−1], dp[i−1][j−1])` (delete, insert, replace); `dp[i][0] = i`, `dp[0][j] = j`.

**Common wrong turn here:** in the rolling row, losing the diagonal value before using it.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `prev = list(range(n + 1))`.
2. For each i: `cur[0] = i`; fill j left to right from prev[j − 1], prev[j], cur[j − 1].
3. Return `prev[n]`.

| Input | Expected | What it catches |
|---|---|---|
| `word1 = "horse", word2 = "ros"` | `3` | the ordinary case |
| `word1 = "intention", word2 = "execution"` | `5` | longer words |
| `word1 = "", word2 = "a"` | `1` | empty first word |
| `word1 = "", word2 = ""` | `0` | both empty |
| `word1 = "abc", word2 = "abc"` | `0` | identical |
| `word1 = "kitten", word2 = "sitting"` | `3` | mixed operations |

**Common wrong turn here:** no empty-word test.

## If you got stuck
- **At step 3:** a comprehension gap. Find three edits for horse → ros.
- **At step 5:** the real algorithmic difficulty. Look at the last characters of the two prefixes.
- **At step 7:** an implementation problem. Initialise row 0 and column 0 with their lengths.
