# 2559. Count Vowel Strings in Ranges: model 7-step loop

[LeetCode 2559](https://leetcode.com/problems/count-vowel-strings-in-ranges/) · Day 6, optional · Tools allowed: Days 1 to 6 (prefix sums and difference arrays, Day 6; hash maps, Day 3)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ len(words), len(queries) ≤ 10^5; words up to 40 letters [Likely].
- Answering each query by scanning is O(n · q) = 10^10: too slow; prefix counts are O(n + q) [Certain].

**Common wrong turn here:** scanning the range for every query.

## 2. Contract
- **Input:** `words` and `queries[i] = [l, r]`.
- **Output:** for each query, how many words in words[l..r] start and end with a vowel [Certain].
- **Edge cases the output must handle:**
  - single-letter words ('a' counts);
  - l == r;
  - no qualifying words.

**Common wrong turn here:** checking only the first letter.

## 3. Brute force
For each query, scan words[l..r]. Time O(n · q), space O(1) [Certain].

**Common wrong turn here:** an off-by-one on the inclusive right end.

## 4. Target complexity
O(n + q) [Certain].

**Common wrong turn here:** a segment tree (works, but the array never changes).

## 5. Redundancy
> Each query recounts overlapping ranges, though a prefix count array answers any range as P[r + 1] − P[l].

**Common wrong turn here:** not naming the prefix array.

## 6. Tool and invariant
> P[i] = number of qualifying words among words[:i]; the answer for [l, r] is P[r + 1] − P[l].

**Common wrong turn here:** using P[r] − P[l − 1] with 0-based P and l = 0.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Mark each word 1 if first and last letters are vowels.
2. Build P with P[0] = 0.
3. Answer each query by subtraction.

| Input | Expected | What it catches |
|---|---|---|
| `words = ["aba", "bcb", "ece", "aa", "e"], queries = [[0, 2], [1, 4], [1, 1]]` | `[2, 3, 0]` | the ordinary case |
| `words = ["a", "e", "i"], queries = [[0, 2], [0, 1], [2, 2]]` | `[3, 2, 1]` | single letters |
| `words = ["xyz"], queries = [[0, 0]]` | `[0]` | none |
| `words = ["ab", "ba", "ae"], queries = [[0, 1], [2, 2], [0, 2]]` | `[0, 1, 1]` | only one end a vowel |

**Common wrong turn here:** no single-letter test.

## If you got stuck
- **At step 3:** a comprehension gap. Mark the qualifying words in the first test.
- **At step 5:** the real algorithmic difficulty. How does a prefix array turn a range into two lookups?
- **At step 7:** an implementation problem. Use P[r + 1] − P[l].
