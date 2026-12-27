# 435. Non-overlapping Intervals: model 7-step loop

[LeetCode 435](https://leetcode.com/problems/non-overlapping-intervals/) · Day 13, core · Tools allowed: Days 1 to 13 (sorting, interval sweeps). The exchange-argument greedy is used here as an interval technique; greedy as a topic returns on Day 32.

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 10^5 intervals; endpoints within ±5·10^4; start < end [Likely].
- Trying all subsets is exponential; an O(n^2) dynamic programme is 10^10; O(n log n) is needed [Certain].

**Common wrong turn here:** thinking touching intervals (`[1, 2]`, `[2, 3]`) overlap; here they do not.

## 2. Contract
- **Input:** a list of `[start, end]` intervals.
- **Output:** the minimum number to remove so that the rest do not overlap [Certain].
- **Edge cases the output must handle:**
  - touching intervals (no removal);
  - identical intervals;
  - one long interval overlapping many short ones;
  - a single interval.

**Common wrong turn here:** counting overlapping pairs instead of removals.

## 3. Brute force
Try every subset to keep, check it is pairwise non-overlapping, and keep the largest; the answer is n minus its size. Time O(2^n·n log n), space O(n) [Certain].

**Common wrong turn here:** greedily removing the interval with the most overlaps, which is not always optimal.

## 4. Target complexity
O(n log n) [Certain].

**Common wrong turn here:** sorting by start and keeping the first of each overlapping pair, which keeps a long interval that blocks many short ones.

## 5. Redundancy
> The brute force examines every subset, though among intervals compatible with those kept so far, keeping the one that ends earliest never leaves less room for the rest.

**Common wrong turn here:** saying "subsets are many" without the earliest-end exchange argument.

## 6. Tool and invariant
> Sort by end and keep an interval whenever it starts at or after the end of the last kept one; the kept set is always as large as any valid set over the processed prefix and ends no later, because replacing any first choice with the earliest-ending interval keeps validity.

**Common wrong turn here:** sorting by start without adjusting the rule.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Sort by end; `last = −infinity`, `kept = 0`.
2. For each `[s, e]`: if `s >= last`, keep it (`kept += 1`, `last = e`).
3. Return `n − kept`.

| Input | Expected | What it catches |
|---|---|---|
| `intervals = [[1, 2], [2, 3], [3, 4], [1, 3]]` | `1` | the ordinary case |
| `intervals = [[1, 2], [1, 2], [1, 2]]` | `2` | identical intervals |
| `intervals = [[1, 2], [2, 3]]` | `0` | touching is allowed |
| `intervals = [[1, 100], [11, 22], [1, 11], [2, 12]]` | `2` | a long interval must go |
| `intervals = [[0, 1]]` | `0` | one interval |

**Common wrong turn here:** using `s > last`, which treats touching intervals as overlapping.

## If you got stuck
- **At step 3:** a comprehension gap. Reframe: minimum removals = n − maximum number of non-overlapping intervals.
- **At step 5:** the real algorithmic difficulty. Why the earliest end? Swap it into any optimal answer's first slot: nothing breaks, so greedy is optimal.
- **At step 7:** an implementation problem. Sort by end, `>=` for compatibility.
