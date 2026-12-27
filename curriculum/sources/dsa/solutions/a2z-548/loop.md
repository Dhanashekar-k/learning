# Minimum number of platforms required for a railway: model 7-step loop

[Minimum number of platforms required for a railway (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/minimum-number-of-platforms-required-for-a-railway?category=scheduling-algorithms&source=strivers-a2z-dsa-sheet) · Day 13, optional · Tools allowed: Days 1 to 13 (sorting, intervals and sweeping, Day 13)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: a train occupies a platform from arrival to departure inclusive, so a train arriving at the same time another departs needs another platform; signature `findPlatform(self, Arrival, Departure)` [Unclear].

## 1. Constraints
- 1 ≤ n ≤ 10^5; times as integers like 900 for 9:00 [Unclear].
- Sorting arrivals and departures, O(n log n) [Certain].

**Common wrong turn here:** pairing each arrival only with its own departure.

## 2. Contract
- **Input:** `Arrival`, `Departure` (parallel lists).
- **Output:** the minimum number of platforms so no train waits [Certain].
- **Edge cases the output must handle:**
  - arrival equal to another departure (counts as overlap);
  - all trains disjoint (1);
  - all trains overlapping (n).

**Common wrong turn here:** treating touching intervals as free.

## 3. Brute force
For every train, count trains whose intervals overlap its arrival time; take the maximum. Time O(n^2), space O(1) [Certain].

**Common wrong turn here:** checking overlap with only the next train.

## 4. Target complexity
O(n log n) [Certain].

**Common wrong turn here:** a heap of departures (also O(n log n), more code).

## 5. Redundancy
> Counting overlaps per train repeats comparisons, though sweeping sorted arrivals and departures with two pointers tracks how many trains are present at every event.

**Common wrong turn here:** not naming the sweep.

## 6. Tool and invariant
> Sort both lists; at each step, if the next arrival ≤ the next departure a train arrives (count + 1), else one leaves (count − 1); the maximum count is the answer.

**Common wrong turn here:** using < for the arrival test, which frees a platform at the same instant a train arrives.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Sort arrivals and departures.
2. Two-pointer sweep, arrivals first on ties.
3. Return the maximum count.

| Input | Expected | What it catches |
|---|---|---|
| `Arrival = [900, 940, 950, 1100, 1500, 1800], Departure = [910, 1200, 1120, 1130, 1900, 2000]` | `3` | the ordinary case |
| `Arrival = [900, 1100, 1235], Departure = [1000, 1200, 1240]` | `1` | disjoint |
| `Arrival = [900, 1000], Departure = [1000, 1100]` | `2` | touching times overlap |
| `Arrival = [100, 100, 100], Departure = [200, 200, 200]` | `3` | all together |

**Common wrong turn here:** no touching-times test.

## If you got stuck
- **At step 3:** a comprehension gap. Count trains present at 11:20 in the first test.
- **At step 5:** the real algorithmic difficulty. Which events change the count?
- **At step 7:** an implementation problem. Process arrivals before departures on ties.
