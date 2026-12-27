# 1851. Minimum Interval to Include Each Query: model 7-step loop

[LeetCode 1851](https://leetcode.com/problems/minimum-interval-to-include-each-query/) · Day 42, coverage set · Tools allowed: Days 1 to 42 (offline queries with a sweep and a heap, Days 18 and 38).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 10^5 intervals [l, r] (inclusive) and 10^5 queries; values up to 10^7 [Likely].
- Checking every interval per query is 10^10: too slow. Sorting both and sweeping with a heap is O((n + q) log n) [Certain].

**Common wrong turn here:** answering queries in input order, which prevents a single sweep.

## 2. Contract
- **Input:** `intervals`, `queries`.
- **Output:** for each query, the size (r − l + 1) of the smallest interval containing it, or −1 [Certain].
- **Edge cases the output must handle:**
  - a query outside every interval;
  - repeated queries;
  - an interval of size 1.

**Common wrong turn here:** size r − l instead of r − l + 1.

## 3. Brute force
For each query, scan all intervals containing it and take the smallest size. Time O(n · q), space O(q) [Certain].

**Common wrong turn here:** forgetting to return answers in the original query order.

## 4. Target complexity
O((n + q) log n + q log q) [Certain].

**Common wrong turn here:** a segment tree over 10^7 coordinates.

## 5. Redundancy
> Scanning all intervals per query repeats work, though with queries sorted, intervals start being relevant in order of their left end and stop being relevant once their right end passes, so a min-heap of (size, right) over started intervals answers each query after discarding expired tops.

**Common wrong turn here:** "scans repeat" without processing queries offline in sorted order.

## 6. Tool and invariant
> Sort intervals by left and queries by value; for each query q push every interval with l ≤ q as (size, r), pop tops with r < q, and the top's size (if any) is the answer.

**Common wrong turn here:** removing expired intervals eagerly from the middle of the heap instead of lazily from the top.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Sort intervals; sort query indices by value.
2. Sweep queries: push started intervals, pop expired tops, record the answer.
3. Return answers in the original order.

| Input | Expected | What it catches |
|---|---|---|
| `intervals = [[1, 4], [2, 4], [3, 6], [4, 4]], queries = [2, 3, 4, 5]` | `[3, 3, 1, 4]` | the ordinary case |
| `intervals = [[2, 3], [2, 5], [1, 8], [20, 25]], queries = [2, 19, 5, 22]` | `[2, -1, 4, 6]` | unsorted queries, a gap |
| `intervals = [[1, 1]], queries = [1, 2]` | `[1, -1]` | size-1 interval |
| `intervals = [[1, 10]], queries = [5, 5]` | `[10, 10]` | repeated query |
| `intervals = [[5, 5], [1, 10]], queries = [5]` | `[1]` | smaller interval inside a bigger one |

**Common wrong turn here:** no query outside every interval.

## If you got stuck
- **At step 3:** a comprehension gap. For query 4 in the first test, list the intervals containing it.
- **At step 5:** the real algorithmic difficulty. Process queries offline in sorted order.
- **At step 7:** an implementation problem. Inclusive ends: expire when r < q.
