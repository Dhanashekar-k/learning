# 1048. Longest String Chain: model 7-step loop

[LeetCode 1048](https://leetcode.com/problems/longest-string-chain/) · Day 44 · Tools allowed: Days 1 to 44 (DP over sorted items with a hash map, Days 3 and 30).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ len(words) ≤ 1000; each word 1 to 16 lowercase letters [Likely].
- Comparing all pairs is O(n^2 · L) = 1.6·10^7; generating each word's L predecessors is O(n · L^2) = 2.6·10^5 [Certain].

**Common wrong turn here:** requiring the inserted letter to be at the end.

## 2. Contract
- **Input:** `words`.
- **Output:** the length of the longest chain w1, w2, … where each word is the previous with exactly one letter inserted anywhere [Certain].
- **Edge cases the output must handle:**
  - no chains (answer 1);
  - several predecessors of one word;
  - duplicate-length words that do not link.

**Common wrong turn here:** allowing letter reordering.

## 3. Brute force
Sort by length; for each pair (shorter, longer) with lengths differing by 1, test the predecessor relation with two pointers; LIS-style DP. Time O(n^2 · L), space O(n) [Certain].

**Common wrong turn here:** comparing words of equal length.

## 4. Target complexity
O(n log n + n · L^2) [Certain].

**Common wrong turn here:** a graph and DFS without memoisation.

## 5. Redundancy
> Testing every shorter word as a predecessor is wasteful, though a word of length L has at most L predecessors (delete one letter), so generating them and looking them up in a dictionary of chain lengths finds the best one directly.

**Common wrong turn here:** "pairs are many" without generating predecessors by deletion.

## 6. Tool and invariant
> Process words by increasing length; `best[w] = 1 + max(best.get(w with letter i removed, 0))` over i; every predecessor is shorter, so its value is final.

**Common wrong turn here:** processing in input order.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Sort words by length.
2. For each, try every one-letter deletion in the dictionary.
3. Return the maximum chain length.

| Input | Expected | What it catches |
|---|---|---|
| `words = ["a", "b", "ba", "bca", "bda", "bdca"]` | `4` | the ordinary case |
| `words = ["xbc", "pcxbcf", "xb", "cxbc", "pcxbc"]` | `5` | insertion at the front |
| `words = ["abcd", "dbqca"]` | `1` | no link |
| `words = ["a"]` | `1` | one word |
| `words = ["a", "ab", "ac", "abc"]` | `3` | two predecessors |

**Common wrong turn here:** no front-insertion test.

## If you got stuck
- **At step 3:** a comprehension gap. Build the chain of length 4 in the first test.
- **At step 5:** the real algorithmic difficulty. Generate predecessors instead of searching for them.
- **At step 7:** an implementation problem. Sort by length first.
