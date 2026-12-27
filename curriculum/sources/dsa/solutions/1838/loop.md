# 1838. Frequency of the Most Frequent Element: model 7-step loop

[LeetCode 1838](https://leetcode.com/problems/frequency-of-the-most-frequent-element/) · Day 27, mixed (unlabelled practice) · Best tool: sort plus a sliding window, taught on Days 5 and 13.

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n up to 10^5; values and k up to 10^5 [Likely].
- Trying each element as the target and greedily raising its nearest smaller neighbours is O(n^2) = 10^10: too slow. Sorting plus a window is O(n log n) [Certain].

**Common wrong turn here:** raising elements to a value that is not in the array; the best target is always an existing element.

## 2. Contract
- **Input:** `nums` and k.
- **Output:** the largest count of equal elements achievable with at most k increments in total (each increment adds 1 to one element) [Certain].
- **Edge cases the output must handle:**
  - k = 0 (the existing maximum frequency);
  - one element;
  - k large enough to equalise everything.

**Common wrong turn here:** allowing decrements.

## 3. Brute force
Sort; for each index r as the target value, extend leftwards while the cost of raising `nums[l..r]` to `nums[r]` stays within k. Time O(n^2), space O(1) beyond the sort [Certain].

**Common wrong turn here:** choosing non-adjacent elements in sorted order, which costs more for the same count.

## 4. Target complexity
O(n log n) [Certain].

**Common wrong turn here:** a binary search per index without prefix sums (O(n^2 log n)).

## 5. Redundancy
> For each new target the brute force rebuilds its window from scratch, though when the target moves right the best window's left end never moves left, so one window can slide across the sorted array.

**Common wrong turn here:** "windows repeat" without the monotone left end.

## 6. Tool and invariant
> Sort; keep a window `[l, r]` and its sum; the cost to raise it to `nums[r]` is `nums[r]·(r − l + 1) − sum`; when it exceeds k, advance l; the largest window size seen is the answer.

**Common wrong turn here:** computing the cost with the window's first value instead of its last.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Sort; `l = 0`, `total = 0`, `best = 0`.
2. For each r: `total += nums[r]`; while `nums[r]·(r − l + 1) − total > k`: `total −= nums[l]`, `l += 1`.
3. `best = max(best, r − l + 1)`; return `best`.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 2, 4], k = 5` | `3` | everything raised |
| `nums = [1, 4, 8, 13], k = 5` | `2` | the ordinary case |
| `nums = [3, 9, 6], k = 2` | `1` | budget too small |
| `nums = [5], k = 0` | `1` | one element |
| `nums = [1, 1, 1], k = 0` | `3` | no increments needed |

**Common wrong turn here:** no k = 0 test.

## If you got stuck
- **At step 3:** a comprehension gap. For the second test, try each element as the target by hand.
- **At step 5:** the real algorithmic difficulty. Sorted order plus a target at the right end makes the window's left end monotone.
- **At step 7:** an implementation problem. Cost uses the right end's value; shrink with `while`.
