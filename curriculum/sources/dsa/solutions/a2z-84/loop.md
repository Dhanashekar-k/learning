# Find out how many times the array is rotated: model 7-step loop

[Find out how many times the array is rotated (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/find-out-how-many-times-the-array-is-rotated?category=logic-building&source=strivers-a2z-dsa-sheet) · Day 10, optional · Tools allowed: Days 1 to 10 (binary search on boundaries, Day 10)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: nums is a sorted array of distinct values rotated right k times (0 ≤ k < n); return k, which is the index of the minimum; signature `findKRotation(self, nums)` [Unclear].

## 1. Constraints
- 1 ≤ n ≤ 10^5; distinct values [Unclear].
- O(log n) [Certain].

**Common wrong turn here:** returning the minimum value instead of its index.

## 2. Contract
- **Input:** `nums`.
- **Output:** the index of the minimum element [Certain].
- **Edge cases the output must handle:**
  - no rotation (0);
  - rotated by n − 1;
  - n = 1.

**Common wrong turn here:** returning n − index.

## 3. Brute force
Index of the minimum by a scan. Time O(n), space O(1) [Certain].

**Common wrong turn here:** assuming the minimum is at index 0.

## 4. Target complexity
O(log n) [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> A scan looks at every element, though comparing nums[mid] with nums[hi] tells which side of mid holds the drop, halving the range.

**Common wrong turn here:** not naming the comparison with the right end.

## 6. Tool and invariant
> The minimum's index stays in [lo, hi]: if nums[mid] > nums[hi] the drop is right of mid (lo = mid + 1), else the minimum is at mid or to its left (hi = mid).

**Common wrong turn here:** comparing with nums[lo], which fails when there is no rotation.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. lo, hi = 0, n − 1.
2. Halve by comparing nums[mid] with nums[hi].
3. Return lo.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [4, 5, 6, 7, 0, 1, 2, 3]` | `4` | the ordinary case |
| `nums = [1, 2, 3]` | `0` | no rotation |
| `nums = [2, 3, 1]` | `2` | rotated by n − 1 |
| `nums = [9]` | `0` | one element |

**Common wrong turn here:** no 'no rotation' test.

## If you got stuck
- **At step 3:** a comprehension gap. Where is the minimum in the first test?
- **At step 5:** the real algorithmic difficulty. Which comparison says where the drop is?
- **At step 7:** an implementation problem. Compare with the right end.
