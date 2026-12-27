# 352. Data Stream as Disjoint Intervals: model 7-step loop

[LeetCode 352](https://leetcode.com/problems/data-stream-as-disjoint-intervals/) · Day 38, optional · Tools allowed: Days 1 to 38 (sweep lines and ordered structures, Day 38)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Values 0 to 10^4, up to 3 · 10^4 calls, at most 10^2 getIntervals calls [Likely].
- Sorted interval lists with binary search: O(log k) search plus an O(k) list shift per add [Certain].

**Common wrong turn here:** rebuilding intervals from scratch on every add.

## 2. Contract
- **Input:** addNum(value), getIntervals().
- **Output:** the current disjoint intervals in order [Certain].
- **Edge cases the output must handle:**
  - repeated value;
  - a value that bridges two intervals;
  - getIntervals before any add.

**Common wrong turn here:** leaving adjacent intervals unmerged.

## 3. Brute force
Keep a set of values and build intervals by sorting on each getIntervals. Time O(1) add, O(k log k) get, space O(k) [Certain].

**Common wrong turn here:** merging only on equality instead of adjacency.

## 4. Target complexity
O(log k) search per add, output-size per get [Certain].

**Common wrong turn here:** a balanced tree gives O(log k) inserts (not in the standard library).

## 5. Redundancy
> Rebuilding sorts every value each time, though a new value only touches the interval just before it and the one just after it, which binary search finds.

**Common wrong turn here:** not naming the two neighbours.

## 6. Tool and invariant
> starts and ends are parallel sorted lists of disjoint, non-adjacent intervals; adding v either does nothing, extends a neighbour, bridges two neighbours or inserts [v, v].

**Common wrong turn here:** the bridge case: merge both neighbours, not just one.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. i = last interval with start ≤ v.
2. Contained → nothing; else check left adjacency and right adjacency.
3. Bridge, extend or insert.

| Input | Expected | What it catches |
|---|---|---|
| `ops = ["SummaryRanges", "addNum", "getIntervals", "addNum", "addNum", "getIntervals", "addNum", "getIntervals"], args = [[], [1], [], [3], [7], [], [2], []]` | `[None, None, [[1, 1]], None, None, [[1, 1], [3, 3], [7, 7]], None, [[1, 3], [7, 7]]]` | bridge |
| `ops = ["SummaryRanges", "getIntervals"], args = [[], []]` | `[None, []]` | empty |
| `ops = ["SummaryRanges", "addNum", "addNum", "getIntervals"], args = [[], [5], [5], []]` | `[None, None, None, [[5, 5]]]` | repeat |
| `ops = ["SummaryRanges", "addNum", "addNum", "addNum", "getIntervals"], args = [[], [6], [7], [5], []]` | `[None, None, None, None, [[5, 7]]]` | extend both sides |

**Common wrong turn here:** no bridge test.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the intervals after each add in the first test.
- **At step 5:** the real algorithmic difficulty. Which intervals can a new value touch?
- **At step 7:** an implementation problem. Handle the bridge case first.
