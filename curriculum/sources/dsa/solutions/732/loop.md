# 732. My Calendar III: model 7-step loop

[LeetCode 732](https://leetcode.com/problems/my-calendar-iii/) · Day 38, optional · Tools allowed: Days 1 to 38 (sweep lines and ordered structures, Day 38); Approach 2 uses a segment tree (Day 41)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 400 book calls, times 0 to 10^9 [Likely].
- A sorted boundary map is O(n) per call, O(n²) total = 1.6 · 10^5 [Certain].

**Common wrong turn here:** treating intervals as closed (they are half-open).

## 2. Contract
- **Input:** book(start, end) for half-open [start, end).
- **Output:** after each call, the maximum number of overlapping bookings so far [Certain].
- **Edge cases the output must handle:**
  - touching intervals (no overlap);
  - nested intervals;
  - identical intervals.

**Common wrong turn here:** returning the overlap of the latest booking only.

## 3. Brute force
Keep all events and sweep them sorted on every call. Time O(n log n) per call, space O(n) [Certain].

**Common wrong turn here:** sorting starts before ends at equal times.

## 4. Target complexity
O(n) per call (O(log C) with a segment tree) [Certain].

**Common wrong turn here:** nothing needed beyond O(n) at 400 calls.

## 5. Redundancy
> Re-sorting every event on each call repeats work, though keeping the boundary times in sorted order with +1 / −1 deltas lets each sweep run without sorting.

**Common wrong turn here:** not naming the boundary map.

## 6. Tool and invariant
> delta[t] = (starts at t) − (ends at t); a prefix sum over sorted boundaries gives the active count on each segment, and its maximum is the answer.

**Common wrong turn here:** adding +1 at end instead of −1.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Insert start (+1) and end (−1) into a sorted boundary list with deltas.
2. Sweep the prefix sums, track the max.
3. Return the max.

| Input | Expected | What it catches |
|---|---|---|
| `ops = ["MyCalendarThree", "book", "book", "book", "book", "book", "book"], args = [[], [10, 20], [50, 60], [10, 40], [5, 15], [5, 10], [25, 55]]` | `[None, 1, 1, 2, 3, 3, 3]` | the ordinary case |
| `ops = ["MyCalendarThree", "book", "book"], args = [[], [1, 2], [2, 3]]` | `[None, 1, 1]` | touching |
| `ops = ["MyCalendarThree", "book", "book", "book"], args = [[], [0, 10], [0, 10], [0, 10]]` | `[None, 1, 2, 3]` | identical |
| `ops = ["MyCalendarThree", "book", "book"], args = [[], [0, 100], [40, 50]]` | `[None, 1, 2]` | nested |

**Common wrong turn here:** no touching test.

## If you got stuck
- **At step 3:** a comprehension gap. Sweep the first test's events by hand.
- **At step 5:** the real algorithmic difficulty. What changes at each boundary?
- **At step 7:** an implementation problem. Ends come before starts at equal times.
