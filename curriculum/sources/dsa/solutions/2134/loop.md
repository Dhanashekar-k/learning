# 2134. Minimum Swaps to Group All 1's Together II: model 7-step loop

[LeetCode 2134](https://leetcode.com/problems/minimum-swaps-to-group-all-1s-together-ii/) · Day 46 (repair) · Tools allowed: Days 1 to 46 (fixed-size sliding window on a circular array, Day 5).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 10^5; values are 0 or 1; the array is circular [Likely].
- Counting zeros in every window from scratch is O(n · k); a sliding count is O(n) [Certain].

**Common wrong turn here:** ignoring the wrap-around.

## 2. Contract
- **Input:** `nums` (0s and 1s, circular).
- **Output:** the minimum number of swaps (of any two positions) to make all 1s contiguous somewhere on the circle [Certain].
- **Edge cases the output must handle:**
  - no 1s or all 1s (0);
  - the best block wraps around the end;
  - a single 1.

**Common wrong turn here:** counting adjacent swaps instead of arbitrary swaps.

## 3. Brute force
Let k = number of 1s; for every start position, count the 0s in the circular window of length k. Time O(n · k), space O(1) [Certain].

**Common wrong turn here:** windows of a length other than k.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** sorting.

## 5. Redundancy
> Recounting each window repeats k − 1 positions, though consecutive windows differ by one element entering and one leaving, so the zero count updates in O(1).

**Common wrong turn here:** "windows overlap" without saying why the answer is the zero count of a window.

## 6. Tool and invariant
> The swaps needed for a target block equal the 0s inside it (each swaps with a 1 outside); slide a window of length k over the doubled index range i mod n, keeping its count of 1s, and answer k − max ones.

**Common wrong turn here:** physically doubling a large array when modulo indexing is enough (fine, but wasteful).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. k = sum(nums); return 0 if k is 0 or n.
2. Count ones in the first window; slide over starts 1..n − 1 with modulo indexing.
3. Return k − best.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [0, 1, 0, 1, 1, 0, 0]` | `1` | the ordinary case |
| `nums = [0, 1, 1, 1, 0, 0, 1, 1, 0]` | `2` | longer array |
| `nums = [1, 1, 0, 0, 1]` | `0` | already grouped across the wrap |
| `nums = [0, 0, 0]` | `0` | no 1s |
| `nums = [1, 0, 1, 0, 1, 0]` | `1` | alternating |

**Common wrong turn here:** no wrap-around test.

## If you got stuck
- **At step 3:** a comprehension gap. Why do 0s inside the chosen block equal the swaps?
- **At step 5:** the real algorithmic difficulty here is small: the block has length k.
- **At step 7:** an implementation problem. Use i % n for the circular window.
