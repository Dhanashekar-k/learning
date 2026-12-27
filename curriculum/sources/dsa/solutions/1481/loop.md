# 1481. Least Number of Unique Integers after K Removals: model 7-step loop

[LeetCode 1481](https://leetcode.com/problems/least-number-of-unique-integers-after-k-removals/) · Day 34 (mixed set) · Tools allowed: Days 1 to 34 (counting, Day 3; greedy, Day 32).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 10^5; 1 ≤ arr[i] ≤ 10^9; 0 ≤ k ≤ n [Likely].
- O(n log n) with sorted counts, or O(n) with counting by frequency [Certain].

**Common wrong turn here:** removing the k smallest values instead of the values with the smallest counts.

## 2. Contract
- **Input:** `arr` and `k`.
- **Output:** the smallest number of distinct values left after removing exactly k elements [Certain].
- **Edge cases the output must handle:**
  - k = 0;
  - k = n (nothing left);
  - k removes part of a value's copies, which does not reduce the count.

**Common wrong turn here:** counting a partly removed value as gone.

## 3. Brute force
Try every set of k positions to remove and count the distinct survivors. Time O(C(n, k) · n), space O(n) [Certain].

**Common wrong turn here:** believing the answer depends on which copies of a value are removed.

## 4. Target complexity
O(n) or O(n log n) [Certain].

**Common wrong turn here:** a heap when a sort of the counts is simpler.

## 5. Redundancy
> Choosing positions ignores that only how many copies of each value are removed matters, and spending removals on the values with the fewest copies eliminates the most distinct values.

**Common wrong turn here:** "subsets are many" without reducing to the count of each value.

## 6. Tool and invariant
> Sort the counts ascending and delete whole values while k covers the next count; every fully deleted value lowers the answer by one, and smallest-first maximises how many are deleted.

**Common wrong turn here:** continuing after k runs out partway through a value.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Count each value; sort the counts.
2. For each count c in order: if c ≤ k, subtract it and drop one distinct value; else stop.
3. Return the remaining number of distinct values.

| Input | Expected | What it catches |
|---|---|---|
| `arr = [5, 5, 4], k = 1` | `1` | the ordinary case |
| `arr = [4, 3, 1, 1, 3, 3, 2], k = 3` | `2` | ties among small counts |
| `arr = [1], k = 1` | `0` | everything removed |
| `arr = [1, 2, 3], k = 0` | `3` | no removals |
| `arr = [1, 1, 2, 2, 3, 3], k = 3` | `2` | a partly removed value stays |

**Common wrong turn here:** no test where k ends inside a value's count.

## If you got stuck
- **At step 3:** a comprehension gap. In the second test, which values would you remove?
- **At step 5:** the real algorithmic difficulty here is small: remove the rarest values first.
- **At step 7:** an implementation problem. Stop at the first count larger than the remaining k.
