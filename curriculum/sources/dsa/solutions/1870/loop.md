# 1870. Minimum Speed to Arrive on Time: model 7-step loop

[LeetCode 1870](https://leetcode.com/problems/minimum-speed-to-arrive-on-time/) · Test 7, cold · Best tool: binary search on the answer (Day 11).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 10^5 rides; distances 1 to 10^5; hour is a decimal with at most two digits after the point, up to 10^9; the answer, if any, is at most 10^7 [Likely].
- Trying every speed up to 10^7 with an O(n) check is 10^12; binary search needs about 24 checks [Certain].

**Common wrong turn here:** comparing floats directly, where 2.7 may be stored as 2.69999….

## 2. Contract
- **Input:** `dist`, `hour`.
- **Output:** the minimum positive integer speed that arrives within `hour`, where every ride but the last waits until the next whole hour; −1 if impossible [Certain].
- **Edge cases the output must handle:**
  - hour ≤ n − 1 (impossible: −1);
  - the last ride is fractional;
  - very small hour fraction such as n − 1 + 0.01.

**Common wrong turn here:** rounding up the last ride too.

## 3. Brute force
Try speeds 1, 2, 3, … up to a bound and return the first that fits. Time O(V · n), space O(1) [Certain].

**Common wrong turn here:** a bound that is too small (it can reach 10^7).

## 4. Target complexity
O(n log V) [Certain].

**Common wrong turn here:** a closed form, which does not exist because of the ceilings.

## 5. Redundancy
> Testing every speed repeats the same check, though total time is non-increasing in speed, so feasibility is monotone and binary search finds the first feasible speed.

**Common wrong turn here:** "speeds are many" without monotonicity.

## 6. Tool and invariant
> Search the smallest v in [1, 10^7] with time(v) = Σ ceil(d_i / v) over i < n − 1 plus d_last / v ≤ hour; compare in integers by scaling hour by 100: 100 · Σ ceil · v + 100 · d_last ≤ round(hour · 100) · v.

**Common wrong turn here:** losing precision in the comparison.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. H = round(hour · 100); if H ≤ 100 · (n − 1) return −1.
2. Binary search with the integer feasibility test.
3. Return the first feasible speed.

| Input | Expected | What it catches |
|---|---|---|
| `dist = [1, 3, 2], hour = 6` | `1` | the ordinary case |
| `dist = [1, 3, 2], hour = 2.7` | `3` | fractional hour |
| `dist = [1, 3, 2], hour = 1.9` | `-1` | impossible |
| `dist = [1, 1, 1000], hour = 2.01` | `100000` | a very large speed |
| `dist = [5], hour = 2.5` | `2` | one ride, fractional |

**Common wrong turn here:** no test that needs a very large speed.

## If you got stuck
- **At step 3:** a comprehension gap. Compute the trip time at speed 3 for hour 2.7.
- **At step 5:** the real algorithmic difficulty here is small: time decreases as speed increases.
- **At step 7:** an implementation problem. Compare in integers; do not round up the last ride.
