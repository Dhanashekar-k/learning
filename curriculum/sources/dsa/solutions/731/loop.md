# 731. My Calendar II: model 7-step loop

[LeetCode 731](https://leetcode.com/problems/my-calendar-ii/) · Day 38 · Tools allowed: Days 1 to 38 (sweep line and difference counts, Days 6 and 38).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 1000 calls; 0 ≤ start < end ≤ 10^9; half-open intervals [Likely].
- An O(n) check per call is 10^6 total [Certain].

**Common wrong turn here:** rejecting any overlap (that is My Calendar I).

## 2. Contract
- **Input:** `MyCalendarTwo()` then `book(start, end)` calls.
- **Output:** each `book` returns `True` and stores the event if no point would be covered three times, else `False` and stores nothing [Certain].
- **Edge cases the output must handle:**
  - double bookings are allowed;
  - touching intervals do not overlap;
  - a rejected event must leave the state unchanged.

**Common wrong turn here:** recording the new event's overlaps before deciding to accept it.

## 3. Brute force
Keep all events; for a new [s, e), test each start point inside [s, e) (and s itself): if two stored events cover it, reject. Time O(n^2) per call, space O(n) [Certain].

**Common wrong turn here:** testing only s and e, missing triple overlaps strictly inside.

## 4. Target complexity
O(n) per call [Certain].

**Common wrong turn here:** a full sweep over all events on every call when the double-booked regions can be kept directly.

## 5. Redundancy
> Recounting coverage at every point repeats work, though a triple booking happens exactly when the new event overlaps a region that is already double-booked, so keeping the list of double-booked regions answers each call in one pass.

**Common wrong turn here:** "counting repeats" without keeping the overlaps.

## 6. Tool and invariant
> Keep `single` (all accepted events) and `double` (pairwise overlaps of accepted events); reject if the new event overlaps any region in double; otherwise add its overlaps with each event in single to double, then add it to single.

**Common wrong turn here:** adding overlaps with events in double (that would be triple regions, which never exist).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. For each [a, b) in double: if it overlaps [s, e), return False.
2. For each [a, b) in single that overlaps, append [max(a, s), min(b, e)) to double.
3. Append [s, e) to single; return True.

| Input | Expected | What it catches |
|---|---|---|
| `ops = ["MyCalendarTwo", "book", "book", "book", "book", "book", "book"], args = [[], [10, 20], [50, 60], [10, 40], [5, 15], [5, 10], [25, 55]]` | `[None, True, True, True, False, True, True]` | the ordinary case |
| `ops = ["MyCalendarTwo", "book", "book", "book"], args = [[], [1, 5], [1, 5], [1, 5]]` | `[None, True, True, False]` | identical events |
| `ops = ["MyCalendarTwo", "book", "book", "book"], args = [[], [1, 5], [5, 10], [3, 7]]` | `[None, True, True, True]` | touching, not overlapping |
| `ops = ["MyCalendarTwo", "book", "book", "book", "book"], args = [[], [1, 10], [2, 3], [5, 6], [2, 6]]` | `[None, True, True, True, False]` | triple inside a long event |
| `ops = ["MyCalendarTwo", "book", "book", "book", "book"], args = [[], [0, 10], [0, 5], [3, 8], [6, 7]]` | `[None, True, True, False, True]` | a rejected event must leave no trace |

**Common wrong turn here:** no test where a rejected booking would wrongly block a later one.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the first test and mark where coverage is 2.
- **At step 5:** the real algorithmic difficulty. A triple booking is an overlap with a double-booked region.
- **At step 7:** an implementation problem. Check double first; only then update.
