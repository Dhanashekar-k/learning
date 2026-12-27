# 912. Sort an Array: model 7-step loop

[LeetCode 912](https://leetcode.com/problems/sort-an-array/) · Day 13, core · Tools allowed: Days 1 to 13 (merging sorted runs from Day 12, counting from Day 3, sorting ideas of Day 13). Recursive merge sort and quicksort come with the Day 15 sorting lesson, so the model loop uses the bottom-up merge sort.

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n up to 5·10^4; values within ±5·10^4; no built-in sort; O(n log n) time with as little extra space as possible [Likely].
- n^2 = 2.5·10^9: quadratic sorts are out. The value range (10^5 + 1 values) also allows counting sort in O(n + range) [Certain].

**Common wrong turn here:** calling `sorted` or `list.sort`, which the statement forbids.

## 2. Contract
- **Input:** a list `nums`.
- **Output:** the values in non-decreasing order [Certain].
- **Edge cases the output must handle:**
  - one element;
  - many duplicates (all equal);
  - negative values;
  - already sorted or reverse sorted input.

**Common wrong turn here:** a quicksort with a fixed pivot, which is quadratic on sorted or all-equal input.

## 3. Brute force
Insertion sort: insert each element into the sorted prefix by shifting larger elements right. Time O(n^2), space O(1) [Certain].

**Common wrong turn here:** shifting elements before saving the one being inserted, which overwrites it.

## 4. Target complexity
O(n log n) (or O(n + range) with counting) [Certain].

**Common wrong turn here:** believing O(n log n) needs recursion; merging runs of doubling width does it with loops.

## 5. Redundancy
> Insertion sort shifts each element past every larger element one comparison at a time, though merging two already-sorted runs places every element of both runs in one linear pass.

**Common wrong turn here:** "too many swaps" without saying what replaces them.

## 6. Tool and invariant
> Bottom-up merge sort: before the pass with run width w, every aligned block of w elements is sorted; merging neighbouring blocks makes every block of 2w sorted, so after about log2 n passes the whole array is one sorted block.

**Common wrong turn here:** merging in place without a buffer, which overwrites values not yet merged.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `a = nums[:]`, `buf = [0] * n`, `w = 1`.
2. While `w < n`: for each `lo` in steps of 2w, merge `a[lo:lo+w]` and `a[lo+w:lo+2w]` into `buf`; then swap the roles of `a` and `buf`; `w *= 2`.
3. Return `a`.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [5, 2, 3, 1]` | `[1, 2, 3, 5]` | the ordinary case |
| `nums = [5, 1, 1, 2, 0, 0]` | `[0, 0, 1, 1, 2, 5]` | duplicates |
| `nums = [1]` | `[1]` | one element |
| `nums = [-50000, 50000, 0]` | `[-50000, 0, 50000]` | extremes |
| `nums = [2, 2, 2]` | `[2, 2, 2]` | all equal |
| `nums = [3, -1, 2, -1]` | `[-1, -1, 2, 3]` | negatives with duplicates |

**Common wrong turn here:** testing only random inputs, which hide the quadratic cases of naive quicksort.

## If you got stuck
- **At step 3:** a comprehension gap. Note the two rules: no library sort, and O(n log n).
- **At step 5:** the real algorithmic difficulty. Merging two sorted lists is linear (Day 12); sorting is merging sorted pieces of doubling size.
- **At step 7:** an implementation problem. Clamp the run ends at n, and copy the leftover of whichever run remains.
