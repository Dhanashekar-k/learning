# 2542. Maximum Subsequence Score: model 7-step loop

[LeetCode 2542](https://leetcode.com/problems/maximum-subsequence-score/) · Day 48 (live mock) · Tools allowed: Days 1 to 48 (sort plus a size-k min-heap, Days 13 and 18).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ k ≤ n ≤ 10^5; values 0 to 10^5 [Likely].
- C(n, k) subsets is astronomically large; sorting plus a heap is O(n log n) [Certain].

**Common wrong turn here:** greedily picking the k largest nums1, which can force a tiny minimum of nums2.

## 2. Contract
- **Input:** `nums1`, `nums2`, k.
- **Output:** the maximum over index sets S of size k of (Σ nums1 over S) × (min nums2 over S) [Certain].
- **Edge cases the output must handle:**
  - k = 1 (max of nums1[i] · nums2[i]);
  - k = n (one set);
  - zeros in nums2.

**Common wrong turn here:** treating "subsequence" as contiguous.

## 3. Brute force
Try every combination of k indices. Time O(C(n, k) · k), space O(k) [Certain].

**Common wrong turn here:** combinations of values instead of indices.

## 4. Target complexity
O(n log n) [Certain].

**Common wrong turn here:** DP over (index, count), O(n · k).

## 5. Redundancy
> Enumerating subsets ignores that once the index holding the minimum nums2 is fixed, the best choice for the other k − 1 indices is simply the largest nums1 among indices with nums2 at least that large.

**Common wrong turn here:** "subsets are many" without fixing the minimum.

## 6. Tool and invariant
> Sort indices by nums2 descending; scanning them, a min-heap keeps the k largest nums1 seen so far with their sum; when the heap has k items, the current nums2 is a lower bound for all of them, so sum × current nums2 is a candidate, and the best candidate is the answer.

**Common wrong turn here:** computing the candidate before the current element is in the heap.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Pairs sorted by nums2 descending.
2. Push nums1, add to the sum, pop the smallest when over k.
3. At size k, update the answer with sum × nums2 of the current pair.

| Input | Expected | What it catches |
|---|---|---|
| `nums1 = [1, 3, 3, 2], nums2 = [2, 1, 3, 4], k = 3` | `12` | the ordinary case |
| `nums1 = [4, 2, 3, 1, 1], nums2 = [7, 5, 10, 9, 6], k = 1` | `30` | k = 1 |
| `nums1 = [2, 1], nums2 = [3, 5], k = 2` | `9` | k = n |
| `nums1 = [5, 5], nums2 = [0, 3], k = 1` | `15` | a zero in nums2 |
| `nums1 = [10, 1, 1], nums2 = [1, 10, 10], k = 2` | `20` | the largest nums1 loses |

**Common wrong turn here:** no test where the largest nums1 is the wrong pick.

## If you got stuck
- **At step 3:** a comprehension gap. Score every 3-subset of the first test.
- **At step 5:** the real algorithmic difficulty. Fix which index holds the minimum nums2.
- **At step 7:** an implementation problem. Push first, trim to k, then score.
