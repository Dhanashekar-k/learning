# 26. Remove Duplicates from Sorted Array: model 7-step loop

[LeetCode 26](https://leetcode.com/problems/remove-duplicates-from-sorted-array/) · Day 4, optional · Tools allowed: Days 1 to 4 (two pointers, Day 4; hash maps, Day 3)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 3·10^4; sorted non-decreasing; values within ±100 [Likely].
- One pass with a write pointer is O(n) [Certain].

**Common wrong turn here:** using a set, which loses the in-place requirement and the order.

## 2. Contract
- **Input:** `nums`, sorted, modified in place.
- **Output:** k, the number of distinct values; nums[:k] holds them in order (the rest is ignored) [Certain].
- **Edge cases the output must handle:**
  - all equal (k = 1);
  - all distinct (k = n);
  - one element.

**Common wrong turn here:** returning the list instead of k.

## 3. Brute force
Build the list of distinct values with a set-free scan, write it into the front, return its length. Time O(n), space O(n) [Certain].

**Common wrong turn here:** deleting elements with pop inside the loop (O(n^2)).

## 4. Target complexity
O(n) time, O(1) extra space [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> The extra list stores values that can be written straight into nums, since the write position never passes the read position.

**Common wrong turn here:** no time redundancy; the gain is memory.

## 6. Tool and invariant
> nums[:k] holds the distinct values of nums[:i] in order; nums[i] is new exactly when it differs from nums[k − 1].

**Common wrong turn here:** incrementing k for every element, which copies the duplicates too.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. k = 1.
2. For i from 1: if nums[i] != nums[k − 1], write it at k and k += 1.
3. Return k.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 1, 2]` | `2` | the ordinary case |
| `nums = [0, 0, 1, 1, 1, 2, 2, 3, 3, 4]` | `5` | longer |
| `nums = [7]` | `1` | one element |
| `nums = [2, 2, 2]` | `1` | all equal |

**Common wrong turn here:** no all-equal test.

## If you got stuck
- **At step 3:** a comprehension gap. Write nums after processing the first test.
- **At step 5:** the real algorithmic difficulty. Why can the write pointer never overtake the read pointer?
- **At step 7:** an implementation problem. Compare with the last written value.
