# Next Permutation: model 7-step loop

[Next Permutation (LeetCode 31, Striver A2Z item)](https://leetcode.com/problems/next-permutation/) · Day 4, optional · Tools allowed: Days 1 to 4 (two pointers, Day 4; hash maps, Day 3)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 100; values 0 to 100 [Likely].
- Generating all permutations is n!; the in-place scan is O(n) [Certain].

**Common wrong turn here:** generating permutations in order.

## 2. Contract
- **Input:** `nums`, modified in place.
- **Output:** nothing; nums becomes the next lexicographically larger arrangement, or the smallest one if nums is the largest [Certain].
- **Edge cases the output must handle:**
  - fully decreasing (wrap to ascending);
  - duplicates;
  - n = 1.

**Common wrong turn here:** returning a new list.

## 3. Brute force
Generate all distinct permutations in sorted order and pick the one after nums (wrapping). Time O(n! · n), space O(n! · n) [Certain].

**Common wrong turn here:** ignoring duplicates when stepping to the next arrangement.

## 4. Target complexity
O(n) time, O(1) space [Certain].

**Common wrong turn here:** sorting the whole array each time.

## 5. Redundancy
> Listing all permutations ignores that only the longest decreasing suffix and the element just before it change: swap that element with the smallest larger element in the suffix and reverse the suffix.

**Common wrong turn here:** not naming the pivot and the suffix.

## 6. Tool and invariant
> Find the rightmost i with nums[i] < nums[i + 1]; swap nums[i] with the rightmost nums[j] > nums[i]; reverse nums[i + 1:]; if no such i, reverse everything.

**Common wrong turn here:** sorting the suffix instead of reversing it (correct but O(n log n)), or swapping with the leftmost larger element when duplicates exist.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Scan from the right for the pivot i.
2. Scan from the right for j > i with nums[j] > nums[i]; swap.
3. Reverse the suffix after i.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 2, 3]` | `[1, 3, 2]` | the ordinary case |
| `nums = [3, 2, 1]` | `[1, 2, 3]` | wrap around |
| `nums = [1, 1, 5]` | `[1, 5, 1]` | duplicates |
| `nums = [1, 3, 2]` | `[2, 1, 3]` | suffix reversal |
| `nums = [7]` | `[7]` | one element |

**Common wrong turn here:** no wrap-around test.

## If you got stuck
- **At step 3:** a comprehension gap. List the permutations of [1, 2, 3] in order.
- **At step 5:** the real algorithmic difficulty. Which part of the array must change for the next permutation?
- **At step 7:** an implementation problem. Reverse the suffix; do not sort it.
