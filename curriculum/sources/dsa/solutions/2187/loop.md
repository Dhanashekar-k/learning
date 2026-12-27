# 2187. Minimum Time to Complete Trips: model 7-step loop

[LeetCode 2187](https://leetcode.com/problems/minimum-time-to-complete-trips/) · Day 11, core · Tools allowed: Days 1 to 11 (binary search on the answer space).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 10^5 buses; each trip time up to 10^7; totalTrips up to 10^7 [Likely].
- The answer can reach min(time) · totalTrips = 10^14, so stepping through times is impossible; about 47 checks of O(n) fit [Certain].

**Common wrong turn here:** simulating trip by trip with a heap; that is O(totalTrips log n) = about 2·10^8 operations, too slow.

## 2. Contract
- **Input:** `time` (one entry per bus, the duration of each of its trips) and `totalTrips`.
- **Output:** the least integer time t at which the buses, running independently and back to back, have completed at least `totalTrips` trips in total [Certain].
- **Edge cases the output must handle:**
  - one bus;
  - totalTrips = 1 (the fastest bus's trip);
  - all buses equal;
  - a very large totalTrips.

**Common wrong turn here:** counting a trip that is only partly done.

## 3. Brute force
Try t = 1, 2, ... and count `sum(t // x for x in time)`. Time O(answer · n), space O(1) [Certain].

**Common wrong turn here:** an upper bound such as `max(time) · totalTrips`, correct but needlessly large; `min(time) · totalTrips` suffices.

## 4. Target complexity
O(n log(min(time) · totalTrips)) [Certain].

**Common wrong turn here:** sorting first; the count sums over all buses anyway.

## 5. Redundancy
> The brute force tests every time value, though the trip count `sum(t // x)` never decreases as t grows, so one test at a middle time rules out half the range.

**Common wrong turn here:** "the counting is slow"; O(n) per test is needed.

## 6. Tool and invariant
> Binary search the first t in `[1, min(time) · totalTrips]` with `trips(t) >= totalTrips`, where `trips(t) = sum(t // x)` is non-decreasing in t; the fastest bus alone finishes in `min(time) · totalTrips`, so the upper end always qualifies.

**Common wrong turn here:** using `<=` and `>` the wrong way round in the predicate, which searches for the last failing time.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `lo, hi = 1, min(time) · totalTrips`.
2. While `lo < hi`: `mid`; if `sum(mid // x for x in time) >= totalTrips`, `hi = mid`; else `lo = mid + 1`.
3. Return `lo`.

| Input | Expected | What it catches |
|---|---|---|
| `time = [1, 2, 3], totalTrips = 5` | `3` | the ordinary case |
| `time = [2], totalTrips = 1` | `2` | one bus, one trip |
| `time = [5, 10, 10], totalTrips = 9` | `25` | buses with equal times |
| `time = [1], totalTrips = 10000000` | `10000000` | a huge trip count |
| `time = [3, 3, 3], totalTrips = 3` | `3` | all buses finish together |

**Common wrong turn here:** using `min(time)` alone as the upper bound (forgetting to multiply by totalTrips), which is too small whenever more than one trip is needed.

## If you got stuck
- **At step 3:** a comprehension gap. Count trips at t = 1, 2, 3 for the first example.
- **At step 5:** the real algorithmic difficulty. More time never means fewer trips: monotone, so binary-search the time.
- **At step 7:** an implementation problem. A safe upper bound and `>=` in the predicate.
