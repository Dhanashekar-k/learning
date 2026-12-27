# 2780. Minimum Index of a Valid Split: model 7-step loop

[LeetCode 2780](https://leetcode.com/problems/minimum-index-of-a-valid-split/) · Day 45 (review) · Tools allowed: Days 1 to 45 (counting and prefix counts, Days 3 and 6).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 10^5; values up to 10^9; nums has exactly one dominant element (its frequency times 2 exceeds n) [Likely].
- Recounting both halves per split is O(n^2); one pass with a running count is O(n) [Certain].

**Common wrong turn here:** looking for a different dominant element in each half.

## 2. Contract
- **Input:** `nums`.
- **Output:** the smallest i such that nums[0..i] and nums[i+1..n−1] both have the same dominant element, or −1 [Certain].
- **Edge cases the output must handle:**
  - no valid split (−1);
  - the split right at the start (i = 0);
  - n = 1 (no split possible).

**Common wrong turn here:** allowing an empty right part.

## 3. Brute force
For each i, count both halves and find each half's dominant element. Time O(n^2), space O(n) [Certain].

**Common wrong turn here:** using "most frequent" instead of "more than half".

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** sorting, which destroys the split positions.

## 5. Redundancy
> Recounting each split repeats almost all the counting, though if both halves share a dominant element it must be the dominant element of the whole array, so only that element's running count matters.

**Common wrong turn here:** "counts repeat" without proving that the shared dominant equals the global one.

## 6. Tool and invariant
> Let d be the global dominant with total count T; scanning i left to right with left = count of d in nums[0..i], split i is valid exactly when 2·left > i + 1 and 2·(T − left) > n − i − 1.

**Common wrong turn here:** strict versus non-strict inequality ("more than half").

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Find d and T with a Counter.
2. Scan i from 0 to n − 2, updating left; return the first valid i.
3. Return −1.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 2, 2, 2]` | `2` | the ordinary case |
| `nums = [2, 1, 3, 1, 1, 1, 7, 1, 2, 1]` | `4` | longer array |
| `nums = [3, 3, 3, 3, 7, 2, 2]` | `-1` | no valid split |
| `nums = [1, 1]` | `0` | split at the start |
| `nums = [1, 1, 2]` | `-1` | dominant overall but not in one half |

**Common wrong turn here:** no test where the answer is −1.

## If you got stuck
- **At step 3:** a comprehension gap. Check every split of [1, 2, 2, 2].
- **At step 5:** the real algorithmic difficulty. Why must a shared dominant element be the global one?
- **At step 7:** an implementation problem. Strict inequalities; stop at n − 2.
