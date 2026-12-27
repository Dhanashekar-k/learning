# 134. Gas Station: model 7-step loop

[LeetCode 134](https://leetcode.com/problems/gas-station/) · Day 32 · Tools allowed: Days 1 to 32 (greedy with a running sum, Day 32).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 10^5; 0 ≤ gas[i], cost[i] ≤ 10^4; if a solution exists it is unique [Likely].
- Simulating from every start is O(n^2) = 10^10: too slow. O(n) [Certain].

**Common wrong turn here:** starting at the station with the most gas.

## 2. Contract
- **Input:** `gas` and `cost`; from station i you gain gas[i] and spend cost[i] to reach i + 1 (circularly).
- **Output:** the start index from which a full loop is possible with an empty tank at the start, or −1 [Certain].
- **Edge cases the output must handle:**
  - total gas less than total cost (−1);
  - one station;
  - the answer is the last station.

**Common wrong turn here:** forgetting the wrap-around leg from n − 1 back to 0.

## 3. Brute force
Simulate the loop from every start, stopping when the tank goes negative. Time O(n^2), space O(1) [Certain].

**Common wrong turn here:** checking the tank only at the end of the loop.

## 4. Target complexity
O(n) time, O(1) space [Certain].

**Common wrong turn here:** a doubled array with a sliding window, correct but heavier.

## 5. Redundancy
> Restarting the simulation at each station repeats the same deficits, though if the tank runs dry going from s to j, no station between s and j can work either, so the next candidate is j + 1.

**Common wrong turn here:** "simulations repeat" without the skip argument.

## 6. Tool and invariant
> One pass with `tank` from the current candidate start: when it drops below 0 at station j, move the start to j + 1 and reset the tank; if total gas ≥ total cost, the final candidate is the answer.

**Common wrong turn here:** returning the candidate without checking the total, which can be negative.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. If `sum(gas) < sum(cost)`, return −1.
2. `start = tank = 0`; for each i: `tank += gas[i] − cost[i]`; if `tank < 0`: `start = i + 1`, `tank = 0`.
3. Return `start`.

| Input | Expected | What it catches |
|---|---|---|
| `gas = [1, 2, 3, 4, 5], cost = [3, 4, 5, 1, 2]` | `3` | the ordinary case |
| `gas = [2, 3, 4], cost = [3, 4, 3]` | `-1` | not enough total gas |
| `gas = [5], cost = [4]` | `0` | one station |
| `gas = [1, 2], cost = [2, 1]` | `1` | answer is the last station |
| `gas = [4], cost = [5]` | `-1` | one station, too little gas |

**Common wrong turn here:** no test where the answer is the last index.

## If you got stuck
- **At step 3:** a comprehension gap. Simulate the first test from station 3.
- **At step 5:** the real algorithmic difficulty. Prove that a failed run from s rules out every station up to the failure point.
- **At step 7:** an implementation problem. Check the totals first; reset the tank to 0.
