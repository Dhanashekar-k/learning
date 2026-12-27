# 1415. The k-th Lexicographical String of All Happy Strings of Length n: model 7-step loop

[LeetCode 1415](https://leetcode.com/problems/the-k-th-lexicographical-string-of-all-happy-strings-of-length-n/) · Day 22, mixed (unlabelled practice) · Best tool: backtracking in lexicographic order, taught on Day 19 (a counting shortcut is in the solutions).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- `1 ≤ n ≤ 10`; `1 ≤ k ≤ 100` [Likely].
- There are 3·2^(n−1) happy strings (1536 at n = 10): generating them all is fine; counting lets you jump straight to the k-th [Certain].

**Common wrong turn here:** assuming the count is 3^n; adjacent letters must differ, so it is 3·2^(n−1).

## 2. Contract
- **Input:** n and k.
- **Output:** the k-th happy string of length n in lexicographic order (strings over `a`, `b`, `c` with no two equal adjacent letters), or `""` if fewer than k exist [Certain].
- **Edge cases the output must handle:**
  - k larger than the count (`""`);
  - n = 1;
  - k = 1 and k = the count.

**Common wrong turn here:** returning `None` or raising instead of `""`.

## 3. Brute force
Generate all 3^n strings over `abc` in lexicographic order, keep the happy ones, and index k − 1. Time O(n·3^n), space O(n·2^n) [Certain].

**Common wrong turn here:** generating in a non-lexicographic order and forgetting to sort.

## 4. Target complexity
O(n) with counting; O(n·k) by stopping the generation at the k-th string [Certain].

**Common wrong turn here:** storing all strings when only the k-th is needed.

## 5. Redundancy
> Generating every string wastes work on strings before and after the k-th, though after the first letter each position has exactly 2 choices, so each choice covers a block of known size and k picks the block directly.

**Common wrong turn here:** "too many strings" without the block sizes.

## 6. Tool and invariant
> Backtracking in alphabetical order produces happy strings in lexicographic order; counting completed strings and stopping at the k-th gives the answer without storing the rest.

**Common wrong turn here:** trying letters out of alphabetical order, which breaks the ordering.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. If `k > 3·2^(n−1)`, return `""`.
2. Backtrack over `abc`, skipping the previous letter; count each completed string.
3. Return the k-th completed string.

| Input | Expected | What it catches |
|---|---|---|
| `n = 1, k = 3` | `"c"` | n = 1 |
| `n = 1, k = 4` | `""` | k too large |
| `n = 3, k = 9` | `"cab"` | the ordinary case |
| `n = 2, k = 7` | `""` | k just past the count |
| `n = 10, k = 100` | `"abacbabacb"` | the largest n |
| `n = 4, k = 24` | `"cbcb"` | the last string |

**Common wrong turn here:** no test with k just past the count.

## If you got stuck
- **At step 3:** a comprehension gap. List the 12 happy strings of length 3 in order.
- **At step 5:** the real algorithmic difficulty. Each later position has 2 choices, so blocks of size 2^(remaining) give the k-th directly.
- **At step 7:** an implementation problem. Check the count first; letters in alphabetical order.
