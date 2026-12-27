# 853. Car Fleet: model 7-step loop

[LeetCode 853](https://leetcode.com/problems/car-fleet/) · Day 9, core · Tools allowed: Days 1 to 9 (sorting, monotonic stack).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n up to 10^5; target up to 10^6; positions distinct and below target; speeds between 1 and 10^6 [Likely].
- Simulating time steps is hopeless (arrival times are fractions); comparing every car with every other is O(n^2) = 10^10. Sorting (O(n log n)) fits [Certain].
- Arrival times are fractions, so equality must be compared exactly [Certain].

**Common wrong turn here:** comparing floating-point arrival times with `==`, which can misjudge a catch-up exactly at the target.

## 2. Contract
- **Input:** `target`, `position`, `speed` (car i starts at `position[i]` with speed `speed[i]`).
- **Output:** the number of fleets that arrive at the target, where a car that catches a slower car ahead (at or before the target) joins it and moves at its speed [Certain].
- **Edge cases the output must handle:**
  - one car;
  - a catch-up exactly at the target (counts as one fleet);
  - a faster car behind that never catches up before the target;
  - all cars merge into one.

**Common wrong turn here:** processing cars in input order instead of by position.

## 3. Brute force
Sort cars by position, nearest to the target first; a car starts a new fleet exactly when its own arrival time is later than the arrival time of every car ahead of it (otherwise it is blocked by some car ahead). Checking all cars ahead each time is O(n^2), space O(n) [Certain].

**Common wrong turn here:** comparing a car only with the car directly ahead of it, which may itself be blocked by a slower car further ahead.

## 4. Target complexity
O(n log n) for the sort, then O(n) [Certain].

**Common wrong turn here:** looking for O(n) overall; the order by position is essential and costs a sort.

## 5. Redundancy
> The brute force recomputes the latest arrival time among all cars ahead for every car, though that maximum is a running value that only changes when a new fleet forms.

**Common wrong turn here:** "it sorts"; the sort is necessary, the repeated maximum is not.

## 6. Tool and invariant
> Scan cars from nearest to farthest keeping the arrival time of the fleet just ahead (the slowest so far); a car whose time is later than that starts a new fleet and becomes the new reference, otherwise it catches up and merges, so the count of new fleets is the answer.

**Common wrong turn here:** updating the reference time with a merging car's earlier time, which forgets the blocker.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Pair cars and sort by position, descending.
2. `fleets = 0`, `lead = None` (the fleet ahead's distance and speed, so times compare exactly: `d1/s1 > d2/s2` ⇔ `d1·s2 > d2·s1`).
3. For each car: if there is no lead or its time is strictly later than the lead's, increment `fleets` and make it the lead.
4. Return `fleets`.

| Input | Expected | What it catches |
|---|---|---|
| `target = 12, position = [10, 8, 0, 5, 3], speed = [2, 4, 1, 1, 3]` | `3` | the ordinary case |
| `target = 10, position = [3], speed = [3]` | `1` | one car |
| `target = 100, position = [0, 2, 4], speed = [4, 2, 1]` | `1` | everything merges |
| `target = 10, position = [6, 8], speed = [3, 2]` | `2` | a faster car that arrives later |
| `target = 10, position = [0, 5], speed = [2, 1]` | `1` | catch-up exactly at the target |

**Common wrong turn here:** using `>=` for "later", which splits cars that meet exactly at the target.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the cars on a line and compute each one's arrival time alone; then decide who blocks whom.
- **At step 5:** the real algorithmic difficulty. Order by position turns "who blocks me" into "is anyone ahead slower to arrive", which is a running maximum; the stack form of the lesson holds exactly the fleet leaders.
- **At step 7:** an implementation problem. Sort by position descending and compare times exactly.
