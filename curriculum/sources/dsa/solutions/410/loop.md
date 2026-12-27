# 410. Split Array Largest Sum: model 7-step loop

[LeetCode 410](https://leetcode.com/problems/split-array-largest-sum/) · Day 11, optional · Tools allowed: Days 1 to 11 (binary search on the answer, Day 11)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 1000; values 0 to 10^6; 1 ≤ k ≤ min(50, n) [Likely].
- Binary search on the answer with a greedy check is O(n log Σ) [Certain].

**Common wrong turn here:** splitting at the largest elements.

## 2. Contract
- **Input:** `nums`, k.
- **Output:** the minimum possible largest subarray sum when nums is split into k non-empty contiguous parts [Certain].
- **Edge cases the output must handle:**
  - k = 1 (the total);
  - k = n (the maximum element);
  - zeros.

**Common wrong turn here:** allowing empty parts.

## 3. Brute force
Try every way to place k − 1 cuts. Time O(C(n − 1, k − 1) · n), space O(k) [Certain].

**Common wrong turn here:** cuts that create empty parts.

## 4. Target complexity
O(n log Σ) [Certain].

**Common wrong turn here:** DP over (index, parts), O(k · n^2): correct but slower.

## 5. Redundancy
> Enumerating cuts ignores that 'can we split into at most k parts with every part ≤ L' is monotone in L and checkable greedily in O(n).

**Common wrong turn here:** not naming the greedy feasibility check.

## 6. Tool and invariant
> feasible(L): scan, starting a new part when adding the next value would exceed L; L is feasible when the parts needed ≤ k; binary search L in [max(nums), sum(nums)].

**Common wrong turn here:** lo = 0, which lets L be smaller than a single element.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. lo, hi = max(nums), sum(nums).
2. Binary search the smallest feasible L.
3. Return lo.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [7, 2, 5, 10, 8], k = 2` | `18` | the ordinary case |
| `nums = [1, 2, 3, 4, 5], k = 2` | `9` | another |
| `nums = [1, 4, 4], k = 3` | `4` | k = n |
| `nums = [5, 0, 0], k = 1` | `5` | k = 1 with zeros |

**Common wrong turn here:** no k = n test.

## If you got stuck
- **At step 3:** a comprehension gap. Split the first test into two parts by hand.
- **At step 5:** the real algorithmic difficulty. Given a cap L, how do you check it greedily?
- **At step 7:** an implementation problem. Search between max and sum.
