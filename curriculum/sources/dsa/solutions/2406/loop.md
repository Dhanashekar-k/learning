# 2406. Divide Intervals Into Minimum Number of Groups: model 7-step loop

[LeetCode 2406](https://leetcode.com/problems/divide-intervals-into-minimum-number-of-groups/) · Day 13, core · Tools allowed: Days 1 to 13 (sorting, sweeping events, difference arrays from Day 6). The min-heap version in the solutions comes on Day 18.

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 10^5 intervals; `1 ≤ left ≤ right ≤ 10^6`; intervals are inclusive [Likely].
- The answer equals the largest number of intervals covering one point; computing coverage per interval pair is O(n^2) = 10^10. A sweep is O(n log n); a difference array is O(n + 10^6) [Certain].

**Common wrong turn here:** treating intervals as half-open, so `[1, 5]` and `[5, 8]` look disjoint; they share the point 5.

## 2. Contract
- **Input:** `intervals`, each `[left, right]` inclusive.
- **Output:** the minimum number of groups such that intervals in a group do not intersect [Certain].
- **Edge cases the output must handle:**
  - intervals sharing only an endpoint (they intersect);
  - identical intervals;
  - all disjoint (one group);
  - one interval.

**Common wrong turn here:** assigning greedily to the first group without proving it is enough.

## 3. Brute force
The answer is the maximum overlap at any point, and the maximum is reached at some interval's left end. For each interval, count the intervals containing its left end; take the maximum. Time O(n^2), space O(1) [Certain].

**Common wrong turn here:** checking only interval right ends for overlap with the half-open habit.

## 4. Target complexity
O(n log n) with sorted events [Certain].

**Common wrong turn here:** simulating group assignment with a list of groups scanned each time (O(n·groups)).

## 5. Redundancy
> The brute force recounts, for every interval, all the intervals covering its start, though the coverage only changes at starts and just after ends, so one sorted sweep of those events tracks it for every point.

**Common wrong turn here:** "counting is slow" without the event observation.

## 6. Tool and invariant
> Turn each interval into events `+1` at `left` and `−1` at `right + 1` (inclusive ends), sort them with removals before additions at the same coordinate, and sweep; the running sum is the number of intervals covering the current point, and its maximum is the answer (a group per simultaneously active interval is necessary and, by greedy reuse of freed groups, sufficient).

**Common wrong turn here:** placing the −1 at `right` instead of `right + 1`.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Events: `(left, +1)` and `(right + 1, −1)` for each interval.
2. Sort (at equal coordinates, −1 sorts before +1).
3. Sweep, tracking the running sum and its maximum; return the maximum.

| Input | Expected | What it catches |
|---|---|---|
| `intervals = [[5, 10], [6, 8], [1, 5], [2, 3], [1, 10]]` | `3` | the ordinary case |
| `intervals = [[1, 3], [5, 6], [8, 10], [11, 13]]` | `1` | all disjoint |
| `intervals = [[1, 5], [5, 8]]` | `2` | sharing an endpoint intersects |
| `intervals = [[1, 1]]` | `1` | one point interval |
| `intervals = [[1, 2], [1, 2], [1, 2]]` | `3` | identical intervals |

**Common wrong turn here:** testing without endpoint-sharing intervals, where the inclusive/exclusive bug hides.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the intervals and find the point covered most often; that many groups are needed.
- **At step 5:** the real algorithmic difficulty. Reduce "minimum groups" to "maximum overlap", then compute the overlap with events or a difference array.
- **At step 7:** an implementation problem. Inclusive ends: subtract at `right + 1`.
