# 35. Search Insert Position: model 7-step loop

[LeetCode 35](https://leetcode.com/problems/search-insert-position/) · Day 10, core · Tools allowed: Days 1 to 10 (binary search on boundaries).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n up to 10^4; distinct values sorted ascending; values and target within ±10^4; O(log n) is required [Likely].
- The requirement sets the target, not the size [Certain].

**Common wrong turn here:** treating "found" and "not found" as two different searches; both are one boundary.

## 2. Contract
- **Input:** a sorted list `nums` and `target`.
- **Output:** the index of `target` if present, else the index where it would be inserted to keep the order [Certain].
- **Edge cases the output must handle:**
  - target smaller than everything (0);
  - target larger than everything (n);
  - target equal to an element;
  - n = 1.

**Common wrong turn here:** returning n − 1 when the target is larger than every element.

## 3. Brute force
Return the first index whose value is ≥ target, or n. Time O(n), space O(1) [Certain].

**Common wrong turn here:** scanning for the last value smaller than the target and forgetting to add one.

## 4. Target complexity
O(log n) [Certain].

**Common wrong turn here:** a closed-range exact search that returns `lo` after the loop without being sure what `lo` means.

## 5. Redundancy
> The scan tests every element against the target, though the answer is a single boundary between "smaller" and "at least" that halving can find.

**Common wrong turn here:** "the scan does not stop early"; the boundary view is the improvement.

## 6. Tool and invariant
> On the half-open range `[lo, hi)` keep every index before `lo` smaller than the target and every index from `hi` on at least the target; when `lo == hi` it is the first index with value ≥ target, which is both the position if present and the insertion point if not.

**Common wrong turn here:** starting with `hi = n − 1`, which makes "insert at the end" unreachable.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `lo, hi = 0, n`.
2. While `lo < hi`: `mid = (lo + hi) // 2`; if `nums[mid] < target`, `lo = mid + 1`; else `hi = mid`.
3. Return `lo`.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 3, 5, 6], target = 5` | `2` | present |
| `nums = [1, 3, 5, 6], target = 2` | `1` | between values |
| `nums = [1, 3, 5, 6], target = 7` | `4` | after everything (n) |
| `nums = [1, 3, 5, 6], target = 0` | `0` | before everything |
| `nums = [1], target = 1` | `0` | n = 1 |

**Common wrong turn here:** testing only targets inside the range.

## If you got stuck
- **At step 3:** a comprehension gap. Say the answer as one rule: "the first index whose value is at least the target".
- **At step 5:** the real algorithmic difficulty. Sorted data split by a yes/no question has one boundary; binary search finds boundaries.
- **At step 7:** an implementation problem. Half-open range, `hi = n`, `hi = mid` (not `mid − 1`).
