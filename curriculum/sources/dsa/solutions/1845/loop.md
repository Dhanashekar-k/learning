# 1845. Seat Reservation Manager: model 7-step loop

[LeetCode 1845](https://leetcode.com/problems/seat-reservation-manager/) · Day 46 (repair) · Tools allowed: Days 1 to 46 (min-heaps, Day 18).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 10^5 seats; up to 10^5 calls; reserve is only called when a seat is free; unreserve only on a reserved seat [Likely].
- Scanning for the smallest free seat is O(n) per reserve: up to 10^10. A heap is O(log n) [Certain].

**Common wrong turn here:** a boolean array scanned from 1 on every reserve.

## 2. Contract
- **Input:** `SeatManager(n)`, then `reserve()` and `unreserve(seatNumber)`.
- **Output:** `reserve` returns the smallest-numbered free seat and reserves it [Certain].
- **Edge cases the output must handle:**
  - unreserving a low seat after higher ones were taken;
  - n = 1;
  - reserving every seat.

**Common wrong turn here:** returning seats in reservation order instead of the smallest.

## 3. Brute force
A boolean array; reserve scans from seat 1. Time O(n) per reserve, O(1) per unreserve, space O(n) [Certain].

**Common wrong turn here:** zero-based seat numbers.

## 4. Target complexity
O(log n) per call [Certain].

**Common wrong turn here:** a sorted list with insort, O(n) per insert.

## 5. Redundancy
> Scanning from seat 1 re-checks reserved seats every time, though only unreserved seats below the next never-used seat can beat it, so a heap of returned seats plus a counter for the next fresh seat gives the minimum directly.

**Common wrong turn here:** "scans repeat" without separating fresh seats from returned ones.

## 6. Tool and invariant
> Free seats are exactly the heap's contents plus every seat ≥ `next_fresh`; the smallest free seat is min(heap top, next_fresh), and every heap entry is below next_fresh.

**Common wrong turn here:** pushing all n seats up front (fine, O(n), but the counter is lighter).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `heap = []`, `next_fresh = 1`.
2. reserve: pop the heap if non-empty, else return next_fresh and increment.
3. unreserve: push the seat.

| Input | Expected | What it catches |
|---|---|---|
| `ops = ["SeatManager", "reserve", "reserve", "unreserve", "reserve", "reserve", "reserve", "reserve", "unreserve"], args = [[5], [], [], [2], [], [], [], [], [5]]` | `[None, 1, 2, None, 2, 3, 4, 5, None]` | the ordinary case |
| `ops = ["SeatManager", "reserve", "unreserve", "reserve"], args = [[1], [], [1], []]` | `[None, 1, None, 1]` | n = 1 |
| `ops = ["SeatManager", "reserve", "reserve", "reserve", "unreserve", "unreserve", "reserve"], args = [[3], [], [], [], [3], [1], []]` | `[None, 1, 2, 3, None, None, 1]` | smallest returned seat wins |
| `ops = ["SeatManager", "reserve", "reserve", "unreserve", "reserve"], args = [[4], [], [], [1], []]` | `[None, 1, 2, None, 1]` | returned seat below next fresh |
| `ops = ["SeatManager", "reserve", "reserve", "unreserve", "unreserve", "reserve", "reserve"], args = [[2], [], [], [2], [1], [], []]` | `[None, 1, 2, None, None, 1, 2]` | all returned |

**Common wrong turn here:** no test that returns a seat below the fresh counter.

## If you got stuck
- **At step 3:** a comprehension gap. Trace the first test.
- **At step 5:** the real algorithmic difficulty here is small: a heap of returned seats.
- **At step 7:** an implementation problem. Check the heap before the fresh counter.
