# 295. Find Median from Data Stream: model 7-step loop

[LeetCode 295](https://leetcode.com/problems/find-median-from-data-stream/) · Day 21, coverage set · Tools allowed: Days 1 to 21 (heaps, Day 18).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 5·10^4 calls; values within ±10^5; `findMedian` is only called after at least one number [Likely].
- Sorting on each `findMedian` is O(n log n) per call, about 5·10^4 · 5·10^4 · 16 in the worst mix: too slow. O(log n) per add and O(1) per query is the target [Certain].

**Common wrong turn here:** keeping one heap and popping half of it to find the middle.

## 2. Contract
- **Input:** a `MedianFinder` with `addNum(num)` and `findMedian()`.
- **Output:** the median of all numbers so far: the middle value for an odd count, the mean of the two middle values for an even count (a float) [Certain].
- **Edge cases the output must handle:**
  - one number;
  - an even count;
  - duplicates;
  - numbers arriving in decreasing order.

**Common wrong turn here:** integer division for the even case.

## 3. Brute force
Store all numbers; sort on each `findMedian` and read the middle. Time O(n log n) per query, space O(n) [Certain].

**Common wrong turn here:** off-by-one middle indices for even counts.

## 4. Target complexity
O(log n) per `addNum`, O(1) per `findMedian` [Certain].

**Common wrong turn here:** a sorted list with insertion: O(n) per add (fast in practice, not the target).

## 5. Redundancy
> Sorting orders all numbers, though the median depends only on the boundary between the lower half and the upper half, so it is enough to know the largest of the lower half and the smallest of the upper half.

**Common wrong turn here:** "sorting is too much" without the two-halves picture.

## 6. Tool and invariant
> Two heaps: a max-heap `low` (negated) and a min-heap `high` with every element of low ≤ every element of high and `len(low) − len(high)` equal to 0 or 1; the median is `low`'s top or the mean of both tops.

**Common wrong turn here:** balancing the sizes without first restoring the ordering between the heaps.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `addNum`: push into `low`, then move `low`'s top into `high` (restores order).
2. If `high` is larger than `low`, move `high`'s top back into `low` (restores sizes).
3. `findMedian`: `low` top if sizes differ, else the mean of the two tops.

| Input | Expected | What it catches |
|---|---|---|
| `ops = ["MedianFinder", "addNum", "addNum", "findMedian", "addNum", "findMedian"], args = [[], [1], [2], [], [3], []]` | `[None, None, None, 1.5, None, 2.0]` | even then odd |
| `ops = ["MedianFinder", "addNum", "findMedian"], args = [[], [-5], []]` | `[None, None, -5.0]` | one number |
| `ops = ["MedianFinder", "addNum", "addNum", "findMedian"], args = [[], [3], [3], []]` | `[None, None, None, 3.0]` | duplicates |
| `ops = ["MedianFinder", "addNum", "addNum", "addNum", "addNum", "findMedian"], args = [[], [5], [1], [4], [2], []]` | `[None, None, None, None, None, 3.0]` | unsorted arrivals |
| `ops = ["MedianFinder", "addNum", "findMedian", "addNum", "findMedian", "addNum", "findMedian"], args = [[], [100000], [], [-100000], [], [0], []]` | `[None, None, 100000.0, None, 0.0, None, 0.0]` | extremes |

**Common wrong turn here:** no test where numbers arrive in decreasing order (the checker's random tests cover it).

## If you got stuck
- **At step 3:** a comprehension gap. Track the sorted list for the fourth test.
- **At step 5:** the real algorithmic difficulty. Keep the lower half in a max-heap and the upper half in a min-heap.
- **At step 7:** an implementation problem. Order first (push through low into high), then sizes.
