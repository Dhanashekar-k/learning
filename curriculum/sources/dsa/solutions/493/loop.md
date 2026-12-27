# 493. Reverse Pairs: model 7-step loop

[LeetCode 493](https://leetcode.com/problems/reverse-pairs/) · Day 41 · Tools allowed: Days 1 to 41 (merge-sort counting, Day 13; Fenwick tree with compression, Day 41).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 5·10^4; values are 32-bit signed integers [Likely].
- O(n^2) is 1.25·10^9: too slow. Merge sort or a Fenwick tree is O(n log n) [Certain].
- 2 · nums[j] can exceed 32 bits, which matters in other languages; Python is unaffected [Certain].

**Common wrong turn here:** counting during the merge with the same comparison used for sorting (`nums[i] > nums[j]`), which counts inversions, not reverse pairs.

## 2. Contract
- **Input:** `nums`.
- **Output:** the number of pairs i < j with nums[i] > 2 · nums[j] [Certain].
- **Edge cases the output must handle:**
  - negative values (−5 > −10 counts);
  - equal large values;
  - one element.

**Common wrong turn here:** forgetting that negative numbers flip intuition about doubling.

## 3. Brute force
Check every pair. Time O(n^2), space O(1) [Certain].

**Common wrong turn here:** i ≤ j.

## 4. Target complexity
O(n log n) [Certain].

**Common wrong turn here:** a Fenwick tree without compressing values (they range over 2^32).

## 5. Redundancy
> Checking every pair repeats comparisons, though in merge sort the two halves are sorted when they meet, so for each left element a pointer moving monotonically through the right half counts the right elements with 2·x < left value in linear time per merge.

**Common wrong turn here:** "pairs are many" without the sorted halves.

## 6. Tool and invariant
> Before merging two sorted halves, for each left element in increasing order advance j while `left > 2 · right[j]`; the count of passed right elements is the number of reverse pairs for that left element across the halves.

**Common wrong turn here:** resetting j for every left element, which makes the merge quadratic.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Recursive sort returning (sorted list, count).
2. Count cross pairs with the monotone pointer, then merge normally.
3. Return the total.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 3, 2, 3, 1]` | `2` | the ordinary case |
| `nums = [2, 4, 3, 5, 1]` | `3` | several pairs with one element |
| `nums = [1]` | `0` | one element |
| `nums = [-5, -5]` | `1` | negatives |
| `nums = [2147483647, 2147483647, 2147483647, 2147483647, 2147483647, 2147483647]` | `0` | large equal values |

**Common wrong turn here:** no negative test.

## If you got stuck
- **At step 3:** a comprehension gap. List the two pairs in the first test.
- **At step 5:** the real algorithmic difficulty. Count cross pairs while both halves are sorted.
- **At step 7:** an implementation problem. Count before merging; one pointer per merge.
