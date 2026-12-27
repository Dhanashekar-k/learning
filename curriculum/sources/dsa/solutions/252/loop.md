# 252. Meeting Rooms: model 7-step loop

[LeetCode 252](https://leetcode.com/problems/meeting-rooms/) (Premium) · Day 14, coverage set · Tools allowed: Days 1 to 14 (sorting and interval sweeps from Day 13).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 10^4 meetings (possibly none); `0 ≤ start < end ≤ 10^6` [Likely].
- All pairs is O(n^2) = 10^8 comparisons, slow in Python; sorting is O(n log n) [Certain].

**Common wrong turn here:** checking only consecutive meetings in the given order, which is not sorted.

## 2. Contract
- **Input:** `intervals`, each `[start, end]`, read as half-open `[start, end)`.
- **Output:** `True` if one person can attend every meeting, i.e. no two overlap; a meeting ending at t and one starting at t do not conflict [Likely].
- **Edge cases the output must handle:**
  - no meetings, or one;
  - back-to-back meetings (allowed);
  - nested meetings;
  - identical meetings.

**Common wrong turn here:** treating back-to-back meetings as a conflict.

## 3. Brute force
Check every pair for `a.start < b.end and b.start < a.end`. Time O(n^2), space O(1) [Certain].

**Common wrong turn here:** an overlap test that misses nesting (checking only whether one start lies inside the other interval).

## 4. Target complexity
O(n log n) [Certain].

**Common wrong turn here:** a time-indexed array of 10^6 slots per meeting (O(n·T)).

## 5. Redundancy
> The brute force compares meetings that are far apart in time, though after sorting by start, any overlap forces an overlap between some two neighbours.

**Common wrong turn here:** "too many pairs" without the sorted-neighbours fact.

## 6. Tool and invariant
> Sort by start; then a conflict exists exactly when some meeting starts before the previous one ends, because if every neighbour pair is clean, the end times increase and each meeting ends before every later one starts.

**Common wrong turn here:** comparing with `≤`, which rejects back-to-back meetings.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Sort by start.
2. For each i ≥ 1: if `start[i] < end[i − 1]`, return `False`.
3. Return `True`.

| Input | Expected | What it catches |
|---|---|---|
| `intervals = [[0, 30], [5, 10], [15, 20]]` | `False` | the ordinary conflict |
| `intervals = [[7, 10], [2, 4]]` | `True` | unsorted input |
| `intervals = []` | `True` | nothing to attend |
| `intervals = [[5, 10], [10, 15]]` | `True` | back-to-back |
| `intervals = [[1, 5], [2, 3]]` | `False` | nested |
| `intervals = [[1, 2], [1, 2]]` | `False` | identical |

**Common wrong turn here:** not testing back-to-back meetings, where `<` versus `≤` matters.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the first example as bars on a timeline.
- **At step 5:** the real algorithmic difficulty here is small: sorting makes neighbour checks enough.
- **At step 7:** an implementation problem. Strict `<` for half-open meetings.
