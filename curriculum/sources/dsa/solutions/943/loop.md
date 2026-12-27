# 943. Find the Shortest Superstring: model 7-step loop

[LeetCode 943](https://leetcode.com/problems/find-the-shortest-superstring/) · Day 43, optional · Tools allowed: Days 1 to 43 (interval and bitmask DP, Day 43)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 12 words, each up to 20 letters, no word inside another [Likely].
- Held-Karp over subsets: O(2^n · n²) ≈ 6 · 10^5 [Certain].

**Common wrong turn here:** greedily merging the pair with the largest overlap (not always optimal).

## 2. Contract
- **Input:** `words`.
- **Output:** any shortest string containing every word [Certain].
- **Edge cases the output must handle:**
  - one word;
  - no overlaps (concatenation);
  - chains of overlaps.

**Common wrong turn here:** allowing words to be substrings of each other (excluded by the constraints).

## 3. Brute force
Try every order, merging neighbours by their largest overlap. Time O(n! · n · L), space O(n · L) [Certain].

**Common wrong turn here:** merging with any overlap instead of the largest.

## 4. Target complexity
O(2^n · n²) [Certain].

**Common wrong turn here:** nothing polynomial (shortest superstring is NP-hard).

## 5. Redundancy
> Orders that cover the same set of words and end with the same word have the same future, so a table over (set, last word) holding the best total overlap replaces the n! orders.

**Common wrong turn here:** not naming the (set, last) state.

## 6. Tool and invariant
> best[mask][last] = maximum total overlap of an order of mask ending in last; minimising length is maximising total overlap because length = Σ lengths − Σ overlaps.

**Common wrong turn here:** minimising overlap.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Pairwise overlaps ov[i][j].
2. Held-Karp over (mask, last) with parents.
3. Rebuild the order and the string.

| Input | Expected | What it catches |
|---|---|---|
| `words = ["alex", "loves", "leetcode"]` | `"alexlovesleetcode"` | no overlaps (any order) |
| `words = ["catg", "ctaagt", "gcta", "ttca", "atgcatc"]` | `"gctaagttcatgcatc"` | overlap chain |
| `words = ["a"]` | `"a"` | one word |
| `words = ["ab", "ba"]` | `"aba"` | one overlap |

**Common wrong turn here:** no overlap-chain test.

## If you got stuck
- **At step 3:** a comprehension gap. Compute pairwise overlaps for the second test.
- **At step 5:** the real algorithmic difficulty. Why is minimising length the same as maximising overlap?
- **At step 7:** an implementation problem. Use (set, last word) as the state.
