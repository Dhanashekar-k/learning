# Maximum Consecutive Ones: model 7-step loop

[Maximum Consecutive Ones (LeetCode 485, Striver A2Z item)](https://leetcode.com/problems/max-consecutive-ones/) · Day 2, optional · Tools allowed: Days 1 to 2 (loops, arithmetic, lists and strings from the Python fluency course)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 10^5; values 0 or 1 [Likely].
- One pass [Certain].

**Common wrong turn here:** counting all ones instead of the longest run.

## 2. Contract
- **Input:** `nums` (0s and 1s).
- **Output:** the length of the longest run of consecutive 1s [Certain].
- **Edge cases the output must handle:**
  - no ones (0);
  - all ones (n);
  - the longest run at the end.

**Common wrong turn here:** forgetting to compare the final run after the loop.

## 3. Brute force
For every start, extend while ones continue. Time O(n^2) worst case, space O(1) [Certain].

**Common wrong turn here:** restarting the count without saving the best.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** splitting a string on '0' and measuring pieces (O(n) but heavier).

## 5. Redundancy
> Restarting from every position re-counts the same run many times, though one counter of the current run, reset at each 0, sees every run once.

**Common wrong turn here:** not saying the run counter resets at zeros.

## 6. Tool and invariant
> `cur` = length of the run of 1s ending at the current index; `best` = longest run seen; update best whenever cur grows.

**Common wrong turn here:** updating best only when a 0 appears, which misses a run at the end.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. cur = best = 0.
2. For each x: cur = cur + 1 if x else 0; best = max(best, cur).
3. Return best.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 1, 0, 1, 1, 1]` | `3` | run at the end |
| `nums = [0, 0]` | `0` | no ones |
| `nums = [1, 1, 1]` | `3` | all ones |
| `nums = [1, 0, 1, 1, 0, 1]` | `2` | run in the middle |

**Common wrong turn here:** no run-at-the-end test.

## If you got stuck
- **At step 3:** a comprehension gap. Mark the runs in the first test.
- **At step 5:** the real algorithmic difficulty. What one number describes the run ending here?
- **At step 7:** an implementation problem. Update best on every 1, not only at zeros.
