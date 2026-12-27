# 2401. Longest Nice Subarray: model 7-step loop

[LeetCode 2401](https://leetcode.com/problems/longest-nice-subarray/) · Day 43 (review) · Tools allowed: Days 1 to 43 (sliding window, Day 5; bitmasks, Day 36).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 10^5; 1 ≤ nums[i] ≤ 10^9 [Likely].
- Values fit in 30 bits, so a nice subarray has at most 30 elements; a sliding window is O(n) [Certain].

**Common wrong turn here:** checking only adjacent pairs.

## 2. Contract
- **Input:** `nums`.
- **Output:** the length of the longest subarray in which every pair of elements has bitwise AND 0 [Certain].
- **Edge cases the output must handle:**
  - one element (1);
  - equal elements (they AND to themselves, so length 1);
  - powers of two.

**Common wrong turn here:** returning 0 when no pair works (a single element is nice).

## 3. Brute force
For each start, extend while the new element shares no bit with the OR of the window. Time O(n · 30), space O(1) [Certain].

**Common wrong turn here:** checking all pairs inside each window, O(n^3).

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** binary search on the length.

## 5. Redundancy
> Restarting from each start repeats the same window checks, though "pairwise AND 0" means the elements' bits are disjoint, so the window's OR records all used bits, and removing the leftmost element is an XOR.

**Common wrong turn here:** "pairs repeat" without the disjoint-bits OR mask.

## 6. Tool and invariant
> Keep `used` = OR (equivalently XOR) of the window; before adding x, shrink from the left with `used ^= nums[lo]` until `used & x == 0`; the window is always nice.

**Common wrong turn here:** removing with OR or AND instead of XOR.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `used = lo = best = 0`.
2. For each hi: shrink while `used & nums[hi]`; add with `used |= nums[hi]`; update best.
3. Return best.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 3, 8, 48, 10]` | `3` | the ordinary case |
| `nums = [3, 1, 5, 11, 13]` | `1` | no pair works |
| `nums = [1]` | `1` | one element |
| `nums = [1, 2, 4, 8]` | `4` | powers of two |
| `nums = [5, 5]` | `1` | equal elements |

**Common wrong turn here:** no equal-elements test.

## If you got stuck
- **At step 3:** a comprehension gap. Write [3, 8, 48] in binary.
- **At step 5:** the real algorithmic difficulty here is small: disjoint bits make the OR invertible by XOR.
- **At step 7:** an implementation problem. Shrink before adding.
