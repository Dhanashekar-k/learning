# 1353. Maximum Number of Events That Can Be Attended: model 7-step loop

[LeetCode 1353](https://leetcode.com/problems/maximum-number-of-events-that-can-be-attended/) · Day 48 (live mock) · Tools allowed: Days 1 to 48 (greedy with a min-heap of deadlines, Days 32 and 38).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 10^5 events; 1 ≤ start ≤ end ≤ 10^5 [Likely].
- Matching days to events by brute force is exponential; a day sweep with a heap is O((n + D) log n) [Certain].

**Common wrong turn here:** sorting by end and taking the earliest free day without a heap, which is O(n · D) in the worst case.

## 2. Contract
- **Input:** `events[i] = [start, end]`.
- **Output:** the most events attended, attending at most one event per day, on any day within its range [Certain].
- **Edge cases the output must handle:**
  - identical events;
  - nested ranges;
  - one-day events competing for the same day.

**Common wrong turn here:** requiring attendance for the whole range.

## 3. Brute force
Backtracking: for each event, either skip it or assign it a free day in its range. Time exponential, space O(n + D) [Certain].

**Common wrong turn here:** assigning the first free day greedily inside the brute force (then it is not exhaustive).

## 4. Target complexity
O((n + D) log n) with D the largest day [Certain].

**Common wrong turn here:** interval scheduling by end time (that maximises non-overlapping intervals, a different problem).

## 5. Redundancy
> Searching day assignments explores choices that an exchange argument settles: on each day, attending the available event that ends soonest is never worse.

**Common wrong turn here:** "choices are many" without the earliest-deadline rule.

## 6. Tool and invariant
> Sweep days in order; push the ends of events starting today into a min-heap, pop expired ends, then attend the event with the smallest end (pop it).

**Common wrong turn here:** forgetting to discard events whose end has passed.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Sort events by start.
2. For each day from the first start to the last end, push new events, drop expired ones, attend one.
3. Skip empty stretches by jumping to the next start when the heap is empty.

| Input | Expected | What it catches |
|---|---|---|
| `events = [[1, 2], [2, 3], [3, 4]]` | `3` | the ordinary case |
| `events = [[1, 2], [2, 3], [3, 4], [1, 2]]` | `4` | duplicates |
| `events = [[1, 1], [1, 1], [1, 1]]` | `1` | same single day |
| `events = [[1, 5], [1, 1], [2, 2]]` | `3` | long event yields |
| `events = [[1, 2], [1, 2], [1, 2]]` | `2` | more events than days |

**Common wrong turn here:** no test where a long event must yield to short ones.

## If you got stuck
- **At step 3:** a comprehension gap. Assign days in the fourth test by hand.
- **At step 5:** the real algorithmic difficulty. Why is the soonest-ending event the right choice today?
- **At step 7:** an implementation problem. Drop expired ends before attending.
