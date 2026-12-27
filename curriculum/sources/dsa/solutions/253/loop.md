# 253. Meeting Rooms II: model 7-step loop

[LeetCode 253](https://leetcode.com/problems/meeting-rooms-ii/) (Premium) · Day 14, coverage set · Tools allowed: Days 1 to 14 (sorting, two pointers, interval sweeps). The min-heap version in the solutions comes on Day 18.

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 to 10^4 meetings; `0 ≤ start < end ≤ 10^6` [Likely].
- Counting overlaps for every pair is O(n^2) = 10^8; sorting-based sweeps are O(n log n) [Certain].

**Common wrong turn here:** assuming the answer is the number of meetings that overlap the first one.

## 2. Contract
- **Input:** `intervals`, half-open `[start, end)`.
- **Output:** the minimum number of rooms so that no room hosts two overlapping meetings; a room freed at t can host a meeting starting at t [Likely].
- **Edge cases the output must handle:**
  - one meeting;
  - back-to-back meetings (one room);
  - identical meetings (one room each);
  - all disjoint.

**Common wrong turn here:** processing a start before an end at the same time, which counts back-to-back meetings as needing two rooms.

## 3. Brute force
The answer is the maximum number of meetings in progress at one moment, and that maximum occurs at some start time. For each start t, count meetings with `start ≤ t < end`. Time O(n^2), space O(1) [Certain].

**Common wrong turn here:** testing only end times, where half-open meetings have already left.

## 4. Target complexity
O(n log n) [Certain].

**Common wrong turn here:** a 10^6-slot timeline per meeting, O(n·T).

## 5. Redundancy
> The brute force recounts every meeting for every start, though the number in progress changes only at starts and ends, so walking the sorted starts while advancing a pointer over the sorted ends maintains it.

**Common wrong turn here:** "counting is slow" without the events.

## 6. Tool and invariant
> Sort starts and ends separately; for each start in order, first advance the end pointer past every end `≤` this start (those rooms are free again), and the number of starts seen minus ends passed is the number of rooms in use, whose maximum is the answer.

**Common wrong turn here:** advancing ends with `<` instead of `≤`.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `starts`, `ends` sorted; `j = 0`, `best = 0`.
2. For i, s in enumerate(starts): while `ends[j] ≤ s`, `j += 1`; `best = max(best, i + 1 − j)`.
3. Return `best`.

| Input | Expected | What it catches |
|---|---|---|
| `intervals = [[0, 30], [5, 10], [15, 20]]` | `2` | the ordinary case |
| `intervals = [[7, 10], [2, 4]]` | `1` | unsorted, disjoint |
| `intervals = [[1, 5], [5, 10]]` | `1` | back-to-back reuses the room |
| `intervals = [[1, 10], [1, 10], [1, 10]]` | `3` | identical |
| `intervals = [[1, 2]]` | `1` | one meeting |
| `intervals = [[1, 5], [2, 6], [5, 9], [6, 10]]` | `2` | rooms freed and reused at once |

**Common wrong turn here:** not testing back-to-back meetings.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the first example and count how many bars cross each moment.
- **At step 5:** the real algorithmic difficulty. Minimum rooms equals maximum simultaneous meetings; then count it with sorted events.
- **At step 7:** an implementation problem. Release rooms with `ends[j] ≤ s` before counting the new meeting.
