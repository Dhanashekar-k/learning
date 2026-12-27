# 704. Binary Search: model 7-step loop

[LeetCode 704](https://leetcode.com/problems/binary-search/) · Day 10, core · Tools allowed: Days 1 to 10 (binary search on boundaries).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n up to 10^4; values distinct and sorted ascending; values and target within ±10^4; the statement asks for O(log n) [Likely].
- A linear scan would pass on time, so the requirement, not the size, sets the target [Certain].

**Common wrong turn here:** writing a linear scan "because n is small"; the problem is the exercise.

## 2. Contract
- **Input:** a sorted list `nums` and `target`.
- **Output:** the index of `target`, or −1 [Certain].
- **Edge cases the output must handle:**
  - target at index 0 or n − 1;
  - target smaller than everything or larger than everything;
  - n = 1;
  - target between two values.

**Common wrong turn here:** returning the insertion position instead of −1 when absent.

## 3. Brute force
Scan left to right. Time O(n), space O(1) [Certain].

**Common wrong turn here:** none worth noting; the brute force is trivially right, which makes it the oracle.

## 4. Target complexity
O(log n) [Certain].

**Common wrong turn here:** thinking recursion is needed for O(log n); a loop does it with O(1) space.

## 5. Redundancy
> The linear scan looks at every element, though one comparison with the middle of a sorted range rules out a whole half of it.

**Common wrong turn here:** "it does not stop early"; even stopping at the target leaves O(n) in the worst case.

## 6. Tool and invariant
> Keep a closed range `[lo, hi]` such that if the target is present its index lies inside; comparing `nums[mid]` with the target discards the half that cannot contain it, and an empty range (`lo > hi`) proves absence.

**Common wrong turn here:** setting `hi = mid` with a closed range and `while lo <= hi`, which can loop forever.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `lo, hi = 0, n − 1`.
2. While `lo <= hi`: `mid = (lo + hi) // 2`; if equal, return `mid`; if `nums[mid] < target`, `lo = mid + 1`; else `hi = mid − 1`.
3. Return −1.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [-1, 0, 3, 5, 9, 12], target = 9` | `4` | the ordinary case |
| `nums = [-1, 0, 3, 5, 9, 12], target = 2` | `-1` | absent, between two values |
| `nums = [5], target = 5` | `0` | n = 1, present |
| `nums = [5], target = -5` | `-1` | n = 1, absent |
| `nums = [1, 3], target = 3` | `1` | the last index |
| `nums = [-10000, 10000], target = -10000` | `0` | the first index, extremes |

**Common wrong turn here:** `while lo < hi` with a closed range, which never checks the last remaining element.

## If you got stuck
- **At step 3:** a comprehension gap. Re-read "sorted" and "O(log n)".
- **At step 5:** the real algorithmic difficulty here is small: sortedness lets one comparison discard half.
- **At step 7:** an implementation problem. Pick one range convention (closed `[lo, hi]` here) and make every update keep it: `mid ± 1`, `lo <= hi`.
