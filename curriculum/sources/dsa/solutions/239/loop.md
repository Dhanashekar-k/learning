# 239. Sliding Window Maximum: model 7-step loop

[LeetCode 239](https://leetcode.com/problems/sliding-window-maximum/) · Day 14, coverage set · Tools allowed: Days 1 to 14 (monotonic deque from Day 9).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n up to 10^5; 1 ≤ k ≤ n; values within ±10^4 [Likely].
- Scanning every window costs O(n·k), up to about 2.5·10^9 when k = n/2: too slow. O(n) or O(n log n) is needed [Certain].

**Common wrong turn here:** keeping a running maximum and assuming the leaving element is never the maximum.

## 2. Contract
- **Input:** `nums` and window size `k`.
- **Output:** a list of n − k + 1 maxima, one per window from left to right [Certain].
- **Edge cases the output must handle:**
  - k = 1 (the array itself);
  - k = n (one value);
  - strictly decreasing input (each maximum expires);
  - repeated maxima.

**Common wrong turn here:** producing n maxima instead of n − k + 1.

## 3. Brute force
For each window start, take `max` of the k elements. Time O(n·k), space O(1) beyond the output [Certain].

**Common wrong turn here:** re-slicing the list each time, which adds an O(k) copy (same order, more memory traffic).

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** settling for a heap (O(n log n)) without noticing the stronger structure.

## 5. Redundancy
> Each window recomputes its maximum from scratch, though an element with a larger element to its right inside the window can never be a maximum again, so only a decreasing chain of candidates needs to be kept.

**Common wrong turn here:** "windows overlap" without saying which elements become useless.

## 6. Tool and invariant
> A deque of indices whose values strictly decrease from front to back, all inside the current window: push i after popping smaller-or-equal values from the back, pop the front once it falls out of the window, and the front is the window's maximum.

**Common wrong turn here:** storing values instead of indices, which makes expiry from the front impossible to detect.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. For each i: pop from the back while `nums[back] ≤ nums[i]`; push i.
2. If the front index is `≤ i − k`, pop it.
3. Once `i ≥ k − 1`, append `nums[front]` to the output.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 3, -1, -3, 5, 3, 6, 7], k = 3` | `[3, 3, 5, 5, 6, 7]` | the ordinary case |
| `nums = [1], k = 1` | `[1]` | one element |
| `nums = [9, 8, 7, 6], k = 2` | `[9, 8, 7]` | each maximum expires |
| `nums = [1, 2, 3, 4], k = 4` | `[4]` | k = n |
| `nums = [4, 4, 4, 1], k = 2` | `[4, 4, 4]` | repeated maxima |
| `nums = [-7, -8, 7, 5, 7, 1, 6, 0], k = 4` | `[7, 7, 7, 7, 7]` | negatives and repeats |

**Common wrong turn here:** emitting output before the first full window.

## If you got stuck
- **At step 3:** a comprehension gap. Slide a window of 3 over the first example by hand.
- **At step 5:** the real algorithmic difficulty. Ask which elements can never be a future maximum; the survivors are decreasing, so a deque holds them.
- **At step 7:** an implementation problem. Indices in the deque, expiry check `front ≤ i − k`, output from `i = k − 1`.
