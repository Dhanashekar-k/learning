# 75. Sort Colors: model 7-step loop

[LeetCode 75](https://leetcode.com/problems/sort-colors/) · Day 4, core · Tools allowed: Days 1 to 4 (two pointers; here three of them: a three-way partition).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n between 1 and 300; every value is 0, 1 or 2; sort in place without the library sort; the follow-up asks for one pass with constant extra space [Likely].
- At n ≤ 300 any method is fast enough; the follow-up, not the size, sets the target [Certain].

**Common wrong turn here:** calling `nums.sort()`, which the statement forbids.

## 2. Contract
- **Input:** a list `nums` of 0s, 1s and 2s, modified in place; nothing returned.
- **Output (the list afterwards):** all 0s, then all 1s, then all 2s [Certain].
- **Edge cases the output must handle:**
  - a single element;
  - only one colour present;
  - already sorted, or sorted in reverse;
  - a 2 at the end that the scan reaches after swaps.

**Common wrong turn here:** returning a new list instead of changing `nums`.

## 3. Brute force
Any simple comparison sort written by hand, for example bubble sort. Time O(n^2), space O(1) [Certain].

**Common wrong turn here:** reaching for merge sort "because it is O(n log n)", which needs O(n) extra space and ignores that there are only three values.

## 4. Target complexity
O(n), one pass, as the follow-up asks [Certain].

**Common wrong turn here:** stopping at counting sort (two passes); it is O(n) and fine, but the follow-up asks for one pass.

## 5. Redundancy
> A comparison sort keeps comparing elements whose order is already fixed by their colour, though there are only three classes and each element's region is known the moment it is read.

**Common wrong turn here:** saying the waste is "too many swaps"; the issue is comparisons between elements of known classes.

## 6. Tool and invariant
> Three pointers split the list into four regions: `nums[:lo]` are 0s, `nums[lo:mid]` are 1s, `nums[mid:hi + 1]` are unread, `nums[hi + 1:]` are 2s; each step reads `nums[mid]` and moves it to its region, shrinking the unread part by one.

**Common wrong turn here:** advancing `mid` after swapping a 2 to the back, which leaves the element swapped in from the back unread.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `lo = mid = 0`, `hi = n − 1`.
2. While `mid <= hi`: if `nums[mid] == 0`, swap with `lo`, advance both; if 1, advance `mid`; if 2, swap with `hi` and decrement `hi` only.
3. Stop when the unread region is empty.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [2, 0, 2, 1, 1, 0]` | `[0, 0, 1, 1, 2, 2]` | the ordinary case |
| `nums = [2, 0, 1]` | `[0, 1, 2]` | reverse-ish order |
| `nums = [0]` | `[0]` | a single element |
| `nums = [2, 2, 2]` | `[2, 2, 2]` | one colour only |
| `nums = [1, 2, 0]` | `[0, 1, 2]` | a 0 read after a 2 was swapped back |
| `nums = [2, 1, 2]` | `[1, 2, 2]` | the element swapped in from the back is itself a 2 |

**Common wrong turn here:** looping with `mid < hi`, which leaves the last unread element unexamined.

## If you got stuck
- **At step 3:** a comprehension gap. Note the three constraints together: in place, no library sort, values only 0 to 2.
- **At step 5:** the real algorithmic difficulty. With three classes, you never need to compare two elements; you only need to know where each class's region ends.
- **At step 7:** an implementation problem. The asymmetry: after a swap with `lo`, `mid` advances (the element from `lo` is a 1 already read); after a swap with `hi`, it does not.
