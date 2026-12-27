# 2462. Total Cost to Hire K Workers: model 7-step loop

[LeetCode 2462](https://leetcode.com/problems/total-cost-to-hire-k-workers/) · Test 5, cold · Best tool: two heaps over the two ends (Day 18).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 10^5; 1 ≤ costs[i] ≤ 10^5; 1 ≤ k, candidates ≤ n [Likely].
- Scanning both candidate windows each round is O(k · candidates) = 10^10 worst case: too slow. Heaps make it O((k + candidates) log candidates) [Certain].

**Common wrong turn here:** sorting all costs and taking the k smallest, which ignores that only the ends are visible.

## 2. Contract
- **Input:** `costs`, k rounds, `candidates`.
- **Output:** the total cost after k hiring rounds, where each round hires the cheapest worker among the first `candidates` and the last `candidates` remaining workers, breaking ties by smaller index [Certain].
- **Edge cases the output must handle:**
  - the two windows overlap (when 2 · candidates ≥ remaining workers);
  - ties between the two windows;
  - cheap workers hidden in the middle.

**Common wrong turn here:** putting a worker in both windows when they overlap.

## 3. Brute force
Simulate on a list: each round, look at the first and last `candidates` remaining workers, hire the minimum (smallest index on ties), and remove it. Time O(k · n), space O(n) [Certain].

**Common wrong turn here:** breaking ties by the back window first.

## 4. Target complexity
O((k + candidates) log candidates) time, O(candidates) space [Certain].

**Common wrong turn here:** one heap over all workers.

## 5. Redundancy
> Rescanning both windows every round repeats almost all comparisons, though each round changes each window by at most one worker, so two heaps keep the minimum of each window up to date.

**Common wrong turn here:** "windows are rescanned" without noting that only one worker enters per round.

## 6. Tool and invariant
> Keep a heap for the front window and one for the back, with pointers `lo` and `hi` to the next unseen workers; pop the cheaper top (front wins ties, since its indices are smaller) and refill that side from its pointer while `lo ≤ hi`.

**Common wrong turn here:** refilling after the pointers cross, which adds a worker twice.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Fill the front heap with up to `candidates` workers from the left and the back heap from the right without overlap.
2. Repeat k times: pop the cheaper top (front on ties), add its cost, refill that side if `lo ≤ hi`.
3. Return the total.

| Input | Expected | What it catches |
|---|---|---|
| `costs = [17, 12, 10, 2, 7, 2, 11, 20, 8], k = 3, candidates = 4` | `11` | the ordinary case |
| `costs = [1, 2, 4, 1], k = 3, candidates = 3` | `4` | overlapping windows |
| `costs = [5], k = 1, candidates = 1` | `5` | one worker |
| `costs = [3, 1, 3], k = 2, candidates = 1` | `4` | tie between the windows |
| `costs = [10, 1, 1, 10], k = 2, candidates = 1` | `11` | cheap workers hidden in the middle |

**Common wrong turn here:** no test where the cheapest workers are not visible at first.

## If you got stuck
- **At step 3:** a comprehension gap. Simulate the last test round by round.
- **At step 5:** the real algorithmic difficulty here is small: two windows, each changes by one worker per round.
- **At step 7:** an implementation problem. Refill only while lo ≤ hi; front wins ties.
