# 1396. Design Underground System: model 7-step loop

[LeetCode 1396](https://leetcode.com/problems/design-underground-system/) · Day 48 (live mock) · Tools allowed: Days 1 to 48 (hash maps of aggregates, Days 3 and 45).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 2·10^4 calls; station names 1 to 10 characters; times up to 10^6; calls are consistent (a customer checks out only after checking in) [Likely].
- Storing every trip and averaging on demand is O(trips) per query; running sums are O(1) [Certain].

**Common wrong turn here:** averaging over trips in both directions (A→B and B→A are different).

## 2. Contract
- **Input:** `UndergroundSystem()`, then `checkIn(id, station, t)`, `checkOut(id, station, t)`, `getAverageTime(start, end)`.
- **Output:** the average duration of completed trips from start to end (at least one exists when asked) [Certain].
- **Edge cases the output must handle:**
  - the same customer making several trips;
  - direction matters;
  - many customers in transit at once.

**Common wrong turn here:** keying the open trip by station instead of customer id.

## 3. Brute force
Keep open check-ins per id and a list of all completed trips; average by scanning the list. Time O(trips) per query, space O(trips) [Certain].

**Common wrong turn here:** integer division for the average.

## 4. Target complexity
O(1) per call [Certain].

**Common wrong turn here:** sorting trips.

## 5. Redundancy
> Scanning all trips per query repeats additions, though an average needs only a running (total, count) per (start, end) pair.

**Common wrong turn here:** "scans repeat" without the aggregate.

## 6. Tool and invariant
> `open[id] = (station, t)` for customers in transit; `stats[(start, end)] = [total time, trips]` over completed trips; checkout moves one trip from open into stats.

**Common wrong turn here:** leaving the open entry after checkout (harmless here, but a re-check-in overwrites it; delete it to keep the invariant).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Two dicts.
2. checkIn stores; checkOut pops and updates the pair's totals.
3. getAverageTime divides.

| Input | Expected | What it catches |
|---|---|---|
| `ops = ["UndergroundSystem", "checkIn", "checkIn", "checkOut", "checkOut", "getAverageTime"], args = [[], [1, "A", 3], [2, "A", 8], [1, "B", 15], [2, "B", 20], ["A", "B"]]` | `[None, None, None, None, None, 12.0]` | the ordinary case |
| `ops = ["UndergroundSystem", "checkIn", "checkOut", "checkIn", "checkOut", "getAverageTime"], args = [[], [1, "A", 0], [1, "B", 10], [1, "B", 20], [1, "A", 25], ["B", "A"]]` | `[None, None, None, None, None, 5.0]` | direction matters |
| `ops = ["UndergroundSystem", "checkIn", "checkOut", "getAverageTime"], args = [[], [7, "X", 1], [7, "Y", 4], ["X", "Y"]]` | `[None, None, None, 3.0]` | one trip |
| `ops = ["UndergroundSystem", "checkIn", "checkOut", "checkIn", "checkOut", "getAverageTime"], args = [[], [1, "A", 0], [1, "B", 1], [1, "A", 10], [1, "B", 12], ["A", "B"]]` | `[None, None, None, None, None, 1.5]` | same customer twice |
| `ops = ["UndergroundSystem", "checkIn", "checkIn", "checkOut", "getAverageTime"], args = [[], [1, "A", 0], [2, "C", 0], [2, "B", 9], ["C", "B"]]` | `[None, None, None, None, 9.0]` | other trips in transit |

**Common wrong turn here:** no reverse-direction test.

## If you got stuck
- **At step 3:** a comprehension gap. Trace the first test.
- **At step 5:** the real algorithmic difficulty here is small: running total and count.
- **At step 7:** an implementation problem. Key stats by the ordered pair; use float division.
