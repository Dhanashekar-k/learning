# 2958. Length of Longest Subarray With at Most K Frequency: model 7-step loop

[LeetCode 2958](https://leetcode.com/problems/length-of-longest-subarray-with-at-most-k-frequency/) · Day 36 (window review) · Tools allowed: Days 1 to 36 (sliding window, Day 5).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 10^5; 1 ≤ nums[i] ≤ 10^9; 1 ≤ k ≤ n [Likely].
- O(n^2) subarrays is 5·10^9: too slow. A sliding window is O(n) [Certain].

**Common wrong turn here:** restarting the window after a violation, which skips valid windows.

## 2. Contract
- **Input:** `nums`, k.
- **Output:** the length of the longest contiguous subarray in which every value occurs at most k times [Certain].
- **Edge cases the output must handle:**
  - k ≥ every frequency (whole array);
  - all values equal (answer k);
  - k = 1 (longest run of distinct values).

**Common wrong turn here:** reading "at most k" as "exactly k".

## 3. Brute force
For every start, extend the end with a counter until some value exceeds k. Time O(n^2), space O(n) [Certain].

**Common wrong turn here:** rebuilding the counter for every pair.

## 4. Target complexity
O(n) time and space [Certain].

**Common wrong turn here:** binary search on the length, O(n log n).

## 5. Redundancy
> For each start the brute force re-counts the same elements, though when the end moves right the best valid start never moves left, so one window with two pointers covers every end.

**Common wrong turn here:** "counts repeat" without the monotone left pointer.

## 6. Tool and invariant
> Grow the window to the right; when the new element's count exceeds k, move the left edge right until that count is k again; the window is then the longest valid one ending here.

**Common wrong turn here:** shrinking by just one step instead of until the count is back to k.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `count`, `lo = 0`, `best = 0`.
2. For each hi: increment; while `count[nums[hi]] > k`, decrement `nums[lo]` and `lo += 1`; update best.
3. Return `best`.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 2, 3, 1, 2, 3, 1, 2], k = 2` | `6` | the ordinary case |
| `nums = [1, 2, 1, 2, 1, 2, 1, 2], k = 1` | `2` | k = 1 |
| `nums = [5, 5, 5, 5, 5, 5, 5], k = 4` | `4` | all equal |
| `nums = [1], k = 1` | `1` | one element |
| `nums = [1, 1, 2, 2, 3], k = 2` | `5` | whole array |

**Common wrong turn here:** no whole-array test.

## If you got stuck
- **At step 3:** a comprehension gap. Which length-6 window works in the first test?
- **At step 5:** the real algorithmic difficulty here is small: the left edge only moves right.
- **At step 7:** an implementation problem. Shrink with a while loop.
