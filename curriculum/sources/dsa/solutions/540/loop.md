# 540. Single Element in a Sorted Array: model 7-step loop

[LeetCode 540](https://leetcode.com/problems/single-element-in-a-sorted-array/) · Test 2, cold · Best tool: binary search on a parity property, taught on Day 10.

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n up to 10^5 and odd; sorted; every value appears exactly twice except one; values up to 10^5; the statement asks for O(log n) time and O(1) space [Likely].
- A linear scan or XOR passes on time but misses the stated target [Certain].

**Common wrong turn here:** answering with XOR and calling it done; it is O(n).

## 2. Contract
- **Input:** a sorted list `nums`.
- **Output:** the value that appears once [Certain].
- **Edge cases the output must handle:**
  - n = 1;
  - the single element first;
  - the single element last.

**Common wrong turn here:** reading `nums[mid + 1]` when mid is the last index.

## 3. Brute force
Walk pairs `(0, 1), (2, 3), ...`; the first pair whose two values differ (or a lone last element) holds the answer at its even index. Time O(n), space O(1) [Certain].

**Common wrong turn here:** counting with a dictionary, which ignores sortedness and uses O(n) space.

## 4. Target complexity
O(log n) [Certain].

**Common wrong turn here:** binary-searching for a value; the target is a position property.

## 5. Redundancy
> The scan checks every pair, though left of the single element each pair starts at an even index and right of it at an odd one, so one comparison at an even index tells which side the single element is on.

**Common wrong turn here:** "sorted means binary search" without naming the property that is searched.

## 6. Tool and invariant
> Binary search over even indices: if `nums[mid] == nums[mid + 1]` (mid even), the single element is to the right of mid + 1, otherwise it is at mid or to its left; the invariant is that the answer index stays within `[lo, hi]`, both even.

**Common wrong turn here:** letting mid be odd and comparing with the wrong neighbour.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `lo, hi = 0, n − 1` (both even since n is odd).
2. While `lo < hi`: `mid = (lo + hi) // 2`, minus 1 if odd; if `nums[mid] == nums[mid + 1]`, `lo = mid + 2`, else `hi = mid`.
3. Return `nums[lo]`.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 1, 2, 3, 3, 4, 4, 8, 8]` | `2` | the ordinary case |
| `nums = [3, 3, 7, 7, 10, 11, 11]` | `10` | answer at an even index right of mid |
| `nums = [1]` | `1` | n = 1 |
| `nums = [1, 1, 2]` | `2` | answer last |
| `nums = [0, 1, 1]` | `0` | answer first |
| `nums = [1, 1, 2, 2, 3, 3, 4, 4, 5]` | `5` | long run of pairs |

**Common wrong turn here:** testing only answers in the middle.

## If you got stuck
- **At step 3:** a comprehension gap. Write the indices under the first example and look at where each pair starts.
- **At step 5:** the real algorithmic difficulty. Find a yes/no property of an index that flips once at the answer: "the pair starting here is intact".
- **At step 7:** an implementation problem. Force mid to be even, move `lo` by 2, and stop when `lo == hi`.
