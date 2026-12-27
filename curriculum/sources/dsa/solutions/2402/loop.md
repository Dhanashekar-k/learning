# 2402. Meeting Rooms III: model 7-step loop

[LeetCode 2402](https://leetcode.com/problems/meeting-rooms-iii/) · Day 38 · Tools allowed: Days 1 to 38 (two heaps in an event sweep, Day 38).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 100 rooms; up to 10^5 meetings with unique start times; times up to 5·10^5, but delayed meetings can end much later [Likely].
- Scanning all rooms per meeting is O(m·n) = 10^7, borderline in Python; two heaps make it O(m log n) [Certain].

**Common wrong turn here:** keeping only end times and losing which room is which.

## 2. Contract
- **Input:** n rooms and `meetings[i] = [start, end)`.
- **Output:** the room that hosted the most meetings (smallest number on ties), where each meeting, in start order, takes the lowest-numbered free room, or else waits for the earliest-freed room (lowest number on ties) and keeps its duration [Certain].
- **Edge cases the output must handle:**
  - a room freed exactly at a meeting's start counts as free;
  - delayed meetings shift later ones;
  - ties in the final counts.

**Common wrong turn here:** shortening a delayed meeting to its original end.

## 3. Brute force
Process meetings by start; scan rooms for free ones (end ≤ start), choose the lowest; else choose the room with the smallest end (then lowest number) and delay. Time O(m log m + m·n), space O(n) [Certain].

**Common wrong turn here:** freeing rooms only when they end strictly before the start.

## 4. Target complexity
O(m log m + m log n) [Certain].

**Common wrong turn here:** a single heap of (end, room), which picks a busy-but-ended room by end time instead of by room number.

## 5. Redundancy
> Scanning every room per meeting repeats comparisons, though free rooms are only ever chosen by number and busy rooms only by (end, number), so a min-heap for each keeps both choices O(log n).

**Common wrong turn here:** one structure for both orders.

## 6. Tool and invariant
> Before each meeting, move every busy room with end ≤ start into the free heap; take the smallest free room, or else pop the busy room with the smallest (end, room) and run the meeting from that end for the same duration.

**Common wrong turn here:** moving only one finished room per meeting.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Sort meetings; `free = [0..n−1]` heap, `busy = []`, counts.
2. For each [s, e): release finished rooms; use a free room (end e) or the earliest busy one (end + e − s); count it.
3. Return the room with the largest count (smallest index on ties).

| Input | Expected | What it catches |
|---|---|---|
| `n = 2, meetings = [[0, 10], [1, 5], [2, 7], [3, 4]]` | `0` | the ordinary case |
| `n = 3, meetings = [[1, 20], [2, 10], [3, 5], [4, 9], [6, 8]]` | `1` | three rooms |
| `n = 1, meetings = [[0, 1]]` | `0` | one room |
| `n = 2, meetings = [[0, 1], [1, 2]]` | `0` | freed exactly at start |
| `n = 2, meetings = [[0, 5], [1, 2], [2, 3]]` | `1` | room 1 reused |

**Common wrong turn here:** no test where a room frees exactly at a start time.

## If you got stuck
- **At step 3:** a comprehension gap. Simulate the first test room by room.
- **At step 5:** the real algorithmic difficulty here is small: free rooms and busy rooms are ordered differently.
- **At step 7:** an implementation problem. Release with `end ≤ start`; delayed meetings keep their duration.
