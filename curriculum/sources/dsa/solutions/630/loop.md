# 630. Course Schedule III: model 7-step loop

[LeetCode 630](https://leetcode.com/problems/course-schedule-iii/) · Day 38 · Tools allowed: Days 1 to 38 (deadline scheduling with a max-heap, Day 38).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 10^4; 1 ≤ duration, lastDay ≤ 10^4 [Likely].
- Subsets are 2^n; the greedy with a heap is O(n log n) [Certain].

**Common wrong turn here:** taking courses by shortest duration first, ignoring deadlines.

## 2. Contract
- **Input:** `courses[i] = [duration, lastDay]`; courses run back to back from day 1 and must finish by their last day.
- **Output:** the most courses that can be taken [Certain].
- **Edge cases the output must handle:**
  - a course longer than its own deadline (never taken);
  - swapping a long course for a short one later;
  - one course.

**Common wrong turn here:** dropping a new course when it does not fit instead of swapping it with a longer taken one.

## 3. Brute force
Try every subset; a subset is feasible exactly when, in order of last day, every prefix sum of durations meets its deadline. Time O(2^n · n log n), space O(n) [Certain].

**Common wrong turn here:** checking feasibility in input order instead of deadline order.

## 4. Target complexity
O(n log n) [Certain].

**Common wrong turn here:** a DP over (course, total time), O(n · max day) = 10^8.

## 5. Redundancy
> Enumerating subsets ignores that, in deadline order, the best set of k courses among the first i is the one with the smallest total duration, which a max-heap maintains by evicting the longest course whenever the total overshoots.

**Common wrong turn here:** "subsets are many" without the exchange argument for evicting the longest.

## 6. Tool and invariant
> Sort by last day; push each duration and add it to the total; if the total exceeds the current last day, pop the largest duration; the heap size is the answer.

**Common wrong turn here:** popping before pushing the new course, which can evict the wrong one.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Sort courses by last day.
2. For each: push −duration, add to total; while total > lastDay, pop the largest and subtract.
3. Return the heap size.

| Input | Expected | What it catches |
|---|---|---|
| `courses = [[100, 200], [200, 1300], [1000, 1250], [2000, 3200]]` | `3` | the ordinary case |
| `courses = [[1, 2]]` | `1` | one course |
| `courses = [[3, 2], [4, 3]]` | `0` | longer than its own deadline |
| `courses = [[5, 5], [4, 6], [2, 6]]` | `2` | swap out the long course |
| `courses = [[1, 2], [2, 3]]` | `2` | exactly on time |

**Common wrong turn here:** no swap test.

## If you got stuck
- **At step 3:** a comprehension gap. In the fourth test, which two courses fit?
- **At step 5:** the real algorithmic difficulty. Why is evicting the longest course always safe?
- **At step 7:** an implementation problem. Push first, then evict while over the deadline.
