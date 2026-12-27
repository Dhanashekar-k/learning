# 729. My Calendar I: model 7-step loop

[LeetCode 729](https://leetcode.com/problems/my-calendar-i/) · Day 38 · Tools allowed: Days 1 to 38 (sorted intervals with binary search, Days 10 and 13; sweep line, Day 38).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 1000 calls to `book`; 0 ≤ start < end ≤ 10^9; intervals are half-open [start, end) [Likely].
- Scanning all bookings per call is O(n) each, 10^6 total: fine. Binary search finds the neighbours in O(log n) [Certain].

**Common wrong turn here:** treating intervals as closed, so [10, 20) and [20, 30) wrongly conflict.

## 2. Contract
- **Input:** `MyCalendar()` then `book(start, end)` calls.
- **Output:** each `book` returns `True` and stores the event if it overlaps no stored event, else `False` and stores nothing [Certain].
- **Edge cases the output must handle:**
  - touching intervals (allowed);
  - an event containing an existing one;
  - a rejected event must not be stored.

**Common wrong turn here:** storing the event before checking.

## 3. Brute force
Keep a list; for a new [s, e) check every stored [a, b) with `s < b and a < e`. Time O(n) per call, space O(n) [Certain].

**Common wrong turn here:** an overlap test that misses containment (checking only whether an endpoint falls inside).

## 4. Target complexity
O(log n) search per call (plus O(n) list insertion, which is a memmove) [Certain].

**Common wrong turn here:** a segment tree over 10^9 coordinates.

## 5. Redundancy
> Checking every stored event is unnecessary, though the stored events never overlap, so sorted by start only the two neighbours of the new start (the one before and the one after) can conflict.

**Common wrong turn here:** "scans repeat" without using that stored events are disjoint.

## 6. Tool and invariant
> Keep disjoint events sorted by start; for [s, e) find i = the first stored start ≥ s; it fits exactly when the previous event ends ≤ s and event i starts ≥ e.

**Common wrong turn here:** comparing only with the next event.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `starts`, `ends` lists kept sorted together.
2. `i = bisect_right(starts, s)`; check the previous end and the next start.
3. Insert at i and return True, or return False.

| Input | Expected | What it catches |
|---|---|---|
| `ops = ["MyCalendar", "book", "book", "book"], args = [[], [10, 20], [15, 25], [20, 30]]` | `[None, True, False, True]` | the ordinary case, touching allowed |
| `ops = ["MyCalendar", "book", "book"], args = [[], [10, 20], [5, 30]]` | `[None, True, False]` | containment |
| `ops = ["MyCalendar", "book", "book", "book"], args = [[], [10, 20], [5, 10], [5, 15]]` | `[None, True, True, False]` | touching on the left |
| `ops = ["MyCalendar", "book", "book", "book"], args = [[], [5, 10], [5, 10], [6, 7]]` | `[None, True, False, False]` | rejected events are not stored |
| `ops = ["MyCalendar", "book"], args = [[], [0, 1000000000]]` | `[None, True]` | widest event |

**Common wrong turn here:** no containment test.

## If you got stuck
- **At step 3:** a comprehension gap. Draw [10, 20) and [15, 25) on a line.
- **At step 5:** the real algorithmic difficulty here is small: stored events are disjoint, so only neighbours matter.
- **At step 7:** an implementation problem. Half-open comparisons: `prev_end ≤ s` and `e ≤ next_start`.
