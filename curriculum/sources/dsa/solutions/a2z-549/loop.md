# N meetings in one room: model 7-step loop

[N meetings in one room (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/maximum-meetings-in-one-room/1) · Day 13, optional · Tools allowed: Days 1 to 13 (sorting, intervals and sweeping, Day 13)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: a meeting can start only strictly after the previous one ends; return the maximum number of meetings; signature `maxMeetings(self, start, end)` [Unclear].

## 1. Constraints
- 1 ≤ n ≤ 10^5; times up to 10^5 [Unclear].
- Sorting by end time, O(n log n) [Certain].

**Common wrong turn here:** sorting by start time.

## 2. Contract
- **Input:** `start`, `end` (parallel lists).
- **Output:** the maximum number of non-overlapping meetings under the strict rule [Certain].
- **Edge cases the output must handle:**
  - a meeting starting exactly when another ends (not allowed here);
  - nested meetings;
  - one meeting.

**Common wrong turn here:** allowing back-to-back meetings with equal times.

## 3. Brute force
Try every subset and keep the largest valid one. Time O(2^n · n log n), space O(n) [Certain].

**Common wrong turn here:** checking only adjacent pairs without sorting the subset.

## 4. Target complexity
O(n log n) [Certain].

**Common wrong turn here:** DP over sorted meetings (correct, slower).

## 5. Redundancy
> Searching subsets ignores the exchange argument: the meeting that ends first can always be part of an optimal schedule.

**Common wrong turn here:** not naming the earliest-end rule.

## 6. Tool and invariant
> Sort by end time; keep last_end; take a meeting when its start > last_end.

**Common wrong turn here:** using ≥ (this version needs strictly greater).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Sort meetings by end.
2. Greedily take each meeting that starts after last_end.
3. Return the count.

| Input | Expected | What it catches |
|---|---|---|
| `start = [1, 3, 0, 5, 8, 5], end = [2, 4, 6, 7, 9, 9]` | `4` | the ordinary case |
| `start = [10, 12, 20], end = [20, 25, 30]` | `1` | touching ends not allowed |
| `start = [1, 2], end = [10, 3]` | `1` | nested |
| `start = [5], end = [6]` | `1` | one meeting |

**Common wrong turn here:** no touching-ends test.

## If you got stuck
- **At step 3:** a comprehension gap. Pick meetings in the first test by hand.
- **At step 5:** the real algorithmic difficulty. Why is the earliest-ending meeting safe to take?
- **At step 7:** an implementation problem. Strict comparison.
