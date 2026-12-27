# 1248. Count Number of Nice Subarrays: model 7-step loop

[LeetCode 1248](https://leetcode.com/problems/count-number-of-nice-subarrays/) · Day 9, mixed (unlabelled practice) · Best tool: "at most k minus at most k − 1" sliding windows (Day 5), or prefix counts with a map (Day 6).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n up to 5·10^4; values between 1 and 10^5; 1 ≤ k ≤ n [Likely].
- O(n^2) = 1.25·10^9 is too slow; O(n) fits [Certain].
- Only parity matters, so the array is really a 0/1 array [Certain].

**Common wrong turn here:** keeping the actual values; replace each with `x % 2` and the problem becomes Binary Subarrays With Sum.

## 2. Contract
- **Input:** a list `nums` and an integer `k`.
- **Output:** the number of contiguous subarrays containing exactly k odd numbers [Certain].
- **Edge cases the output must handle:**
  - fewer than k odd numbers in total: 0;
  - even numbers around the odd block (each extends the count);
  - k = 1 with isolated odd numbers;
  - a single element.

**Common wrong turn here:** counting subarrays with at least k odd numbers.

## 3. Brute force
For each start, extend with a running count of odd numbers and count matches. Time O(n^2), space O(1) [Certain].

**Common wrong turn here:** stopping when the count reaches k, which misses extensions by even numbers.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** believing even numbers force a quadratic count; count them, do not list them.

## 5. Redundancy
> The brute force recounts odd numbers for every subarray, though the number of subarrays ending at r with exactly k odds is the number of earlier prefixes whose odd count is k less than the current one.

**Common wrong turn here:** saying a running count removes the waste; it still visits every start.

## 6. Tool and invariant
> A count of prefixes by their number of odd elements, starting with `{0: 1}`; at each position the subarrays ending there with exactly k odds number `count[odds − k]`, looked up before the current prefix is added.

**Common wrong turn here:** forgetting `{0: 1}`, which misses subarrays starting at index 0.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `count = {0: 1}`, `odds = 0`, `total = 0`.
2. For each `x`: `odds += x % 2`; `total += count.get(odds − k, 0)`; `count[odds] += 1`.
3. Return `total`.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 1, 2, 1, 1], k = 3` | `2` | the ordinary case |
| `nums = [2, 4, 6], k = 1` | `0` | no odd numbers |
| `nums = [2, 2, 2, 1, 2, 2, 1, 2, 2, 2], k = 2` | `16` | evens on both sides multiply the count |
| `nums = [1], k = 1` | `1` | a single element |
| `nums = [1, 1, 1], k = 1` | `3` | isolated single odds |

**Common wrong turn here:** testing only arrays without even numbers.

## If you got stuck
- **At step 3:** a comprehension gap. List the subarrays of `[1, 1, 2, 1, 1]` with exactly three odd numbers.
- **At step 5:** the real algorithmic difficulty. Map odd to 1 and even to 0; it is now "subarrays with sum exactly k", solved on Day 6.
- **At step 7:** an implementation problem. `{0: 1}` and look up before inserting.
