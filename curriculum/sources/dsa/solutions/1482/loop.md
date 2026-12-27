# 1482. Minimum Number of Days to Make m Bouquets: model 7-step loop

[LeetCode 1482](https://leetcode.com/problems/minimum-number-of-days-to-make-m-bouquets/) · Day 13, mixed (unlabelled practice) · Best tool: binary search on the answer (the day), taught on Day 11.

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n up to 10^5 flowers; bloom days up to 10^9; m up to 10^6; 1 ≤ k ≤ n [Likely].
- Days go up to 10^9, so trying each day is impossible; ~30 checks of O(n) fit. m·k can reach 10^11, more than n [Certain].

**Common wrong turn here:** missing the impossible case `m·k > n`, which must return −1 before any search.

## 2. Contract
- **Input:** `bloomDay`, `m` (bouquets) and `k` (adjacent flowers per bouquet).
- **Output:** the smallest day by which m bouquets of k adjacent bloomed flowers can be made (each flower used once), or −1 [Certain].
- **Edge cases the output must handle:**
  - `m·k > n` (−1);
  - k = 1 (any bloomed flowers);
  - all flowers needed (`m·k = n`, answer = max day);
  - large bloom days.

**Common wrong turn here:** counting any k bloomed flowers instead of k adjacent ones.

## 3. Brute force
Try each distinct bloom day in increasing order; return the first on which enough bouquets can be made. Time O(n^2) (n candidates × O(n) check), space O(n) [Certain].

**Common wrong turn here:** trying days 1, 2, 3, ... up to 10^9.

## 4. Target complexity
O(n log(max day)) [Certain].

**Common wrong turn here:** a sliding window over flowers, which answers a different question (fixed day).

## 5. Redundancy
> The brute force tests every candidate day, though "m bouquets possible by day d" only becomes true and stays true as d grows, so one check at a middle day discards half the range.

**Common wrong turn here:** "the check is slow"; it is O(n), the number of checks is the waste.

## 6. Tool and invariant
> Binary search the first day in `[min(bloomDay), max(bloomDay)]` for which a left-to-right scan that cuts a bouquet after every k consecutive bloomed flowers yields at least m bouquets; the predicate is monotone in the day.

**Common wrong turn here:** not resetting the run of consecutive flowers when an unbloomed flower interrupts it.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. If `m·k > n`, return −1.
2. `can(d)`: walk flowers; `run += 1` if bloomed by d else `run = 0`; when `run == k`, count a bouquet and reset `run`.
3. Binary search the first d in `[min, max]` with `can(d)`; return it.

| Input | Expected | What it catches |
|---|---|---|
| `bloomDay = [1, 10, 3, 10, 2], m = 3, k = 1` | `3` | k = 1 |
| `bloomDay = [1, 10, 3, 10, 2], m = 3, k = 2` | `-1` | not enough flowers |
| `bloomDay = [7, 7, 7, 7, 12, 7, 7], m = 2, k = 3` | `12` | adjacency forces the late flower |
| `bloomDay = [1000000000, 1000000000], m = 1, k = 1` | `1000000000` | large days |
| `bloomDay = [1, 10, 2, 9, 3, 8, 4, 7, 5, 6], m = 4, k = 2` | `9` | interleaved bloom days |

**Common wrong turn here:** testing only feasible inputs.

## If you got stuck
- **At step 3:** a comprehension gap. For the third example, mark which flowers have bloomed on day 7 and on day 12.
- **At step 5:** the real algorithmic difficulty. Same shape as Koko and ship capacity: monotone yes/no over days, checked greedily.
- **At step 7:** an implementation problem. The −1 guard first, and reset the run on an unbloomed flower.
