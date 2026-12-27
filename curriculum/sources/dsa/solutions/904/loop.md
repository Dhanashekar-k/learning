# 904. Fruit Into Baskets: model 7-step loop

[LeetCode 904](https://leetcode.com/problems/fruit-into-baskets/) · Day 5, optional · Tools allowed: Days 1 to 5 (sliding window, Day 5)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 10^5; fruit types 0 to n − 1 [Likely].
- Every subarray is O(n^2); a sliding window is O(n) [Certain].

**Common wrong turn here:** picking the two most common fruit types globally.

## 2. Contract
- **Input:** `fruits`.
- **Output:** the length of the longest contiguous subarray containing at most two distinct values [Certain].
- **Edge cases the output must handle:**
  - one type only;
  - exactly two types throughout (n);
  - the best window at the end.

**Common wrong turn here:** allowing three types.

## 3. Brute force
For every start, extend until a third type appears. Time O(n^2), space O(1) [Certain].

**Common wrong turn here:** restarting the window from the third type's position.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** binary search on the length (O(n log n), unnecessary).

## 5. Redundancy
> Restarting from every start rescans the same elements, though when a third type enters, the window only needs to drop elements from its left until one type disappears.

**Common wrong turn here:** not naming the shrinking left edge.

## 6. Tool and invariant
> The window [l, r] always has at most two distinct types (counts in a dict); after adding fruits[r], shrink l while the dict has three keys.

**Common wrong turn here:** moving l by just one step when a third type arrives.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. count = {}, l = 0.
2. For each r: add; while len(count) > 2, remove fruits[l] and l += 1.
3. best = max(best, r − l + 1).

| Input | Expected | What it catches |
|---|---|---|
| `fruits = [1, 2, 1]` | `3` | the ordinary case |
| `fruits = [0, 1, 2, 2]` | `3` | window at the end |
| `fruits = [1, 2, 3, 2, 2]` | `4` | shrink by several |
| `fruits = [3, 3, 3, 1, 2, 1, 1, 2, 3, 3, 4]` | `5` | longer |
| `fruits = [5]` | `1` | one tree |

**Common wrong turn here:** no test where the left edge must move several steps.

## If you got stuck
- **At step 3:** a comprehension gap. Find the best window in the third test.
- **At step 5:** the real algorithmic difficulty. What must leave when a third type enters?
- **At step 7:** an implementation problem. Delete a type from the dict when its count hits zero.
