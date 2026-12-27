# 740. Delete and Earn: model 7-step loop

[LeetCode 740](https://leetcode.com/problems/delete-and-earn/) · Test 5, cold · Best tool: reduce to House Robber over values (1-D DP, Day 29).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 2·10^4; 1 ≤ nums[i] ≤ 10^4 [Likely].
- Values are small, so an array indexed by value works: O(n + max value) [Certain].

**Common wrong turn here:** simulating deletions one element at a time.

## 2. Contract
- **Input:** `nums`. Taking a value x earns x and deletes every x − 1 and x + 1.
- **Output:** the maximum total that can be earned [Certain].
- **Edge cases the output must handle:**
  - one element;
  - many copies of one value (take them all);
  - gaps between values (no conflict across a gap).

**Common wrong turn here:** earning only one copy of a value; once x − 1 and x + 1 are gone, every copy of x can be taken.

## 3. Brute force
Choose any set of distinct values with no two consecutive, earning value × count for each; try every subset. Time O(2^D · D) for D distinct values, space O(D) [Certain].

**Common wrong turn here:** treating equal values as conflicting.

## 4. Target complexity
O(n + max value) time and space [Certain].

**Common wrong turn here:** sorting and running a DP with special cases for gaps when an array over values avoids them.

## 5. Redundancy
> Subsets of values are House Robber in disguise: with `gain[v] = v · count(v)`, choosing v forbids only v − 1 and v + 1, so the best total over values 1..v depends only on the best totals up to v − 1 and v − 2.

**Common wrong turn here:** "subsets are many" without spotting the reduction.

## 6. Tool and invariant
> Build `gain[v] = v · count(v)` and run House Robber over v = 1..max: `best(v) = max(best(v − 1), best(v − 2) + gain[v])`.

**Common wrong turn here:** running House Robber over the original array order instead of over values.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `gain = [0] · (max + 1)`; add each x to `gain[x]`.
2. `prev = cur = 0`; for each v: `prev, cur = cur, max(cur, prev + gain[v])`.
3. Return `cur`.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [3, 4, 2]` | `6` | the ordinary case |
| `nums = [2, 2, 3, 3, 3, 4]` | `9` | copies count fully |
| `nums = [1]` | `1` | one element |
| `nums = [1, 1, 1, 2, 4, 5, 5, 5, 6]` | `18` | a gap between groups |
| `nums = [8, 10, 4, 9, 1, 3, 5, 9, 4, 10]` | `37` | larger mix |

**Common wrong turn here:** no test with many copies of one value.

## If you got stuck
- **At step 3:** a comprehension gap. In the second test, why take all three 3s?
- **At step 5:** the real algorithmic difficulty. Collapse each value's copies into one "house" worth v · count.
- **At step 7:** an implementation problem. Index by value, not by position.
