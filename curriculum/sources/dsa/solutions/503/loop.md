# 503. Next Greater Element II: model 7-step loop

[LeetCode 503](https://leetcode.com/problems/next-greater-element-ii/) · Day 9, core · Tools allowed: Days 1 to 9 (monotonic stack).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n up to 10^4; values up to 10^9 in absolute value; duplicates allowed; the array is circular [Likely].
- A circular scan per element is O(n^2) = 10^8: too slow in Python; O(n) fits [Certain].

**Common wrong turn here:** forgetting that duplicates are allowed, so values cannot be dictionary keys as in 496.

## 2. Contract
- **Input:** a circular list `nums`.
- **Output:** `ans[i]` = the first value greater than `nums[i]` met when walking right and wrapping around; −1 if none [Certain].
- **Edge cases the output must handle:**
  - the maximum value (always −1), possibly repeated;
  - an answer found only after wrapping;
  - all values equal;
  - one element.

**Common wrong turn here:** walking the full circle and returning the element itself when nothing else is greater.

## 3. Brute force
For each i, walk `j = i + 1, ..., i + n − 1` modulo n until a greater value appears. Time O(n^2), space O(1) beyond the output [Certain].

**Common wrong turn here:** stopping at the end of the array without wrapping.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** concatenating the array with itself and running 496's value-keyed method, which breaks on duplicates.

## 5. Redundancy
> The brute force rescans the same elements for every index, though a single stack pass over the array twice settles every element's next greater value once.

**Common wrong turn here:** "wrapping is the hard part"; iterating 2n indices modulo n handles it.

## 6. Tool and invariant
> Walk indices 0 to 2n − 1 (position `i % n`) with a stack of indices still waiting, values non-increasing bottom to top; a greater value pops and answers them, and pushing only during the first lap means every element waits at most one full circle.

**Common wrong turn here:** pushing during the second lap too, which is harmless for correctness but doubles the stack.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `ans = [-1] * n`, `st = []`.
2. For i in range(2n): `v = nums[i % n]`; while the top's value is less than `v`, pop it and set its answer to `v`; if `i < n`, push i.
3. Return `ans`.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 2, 1]` | `[2, -1, 2]` | an answer found after wrapping |
| `nums = [1, 2, 3, 4, 3]` | `[2, 3, 4, -1, 4]` | the ordinary case |
| `nums = [5]` | `[-1]` | one element |
| `nums = [3, 3, 3]` | `[-1, -1, -1]` | equal is not greater |
| `nums = [5, 4, 3, 2, 1]` | `[-1, 5, 5, 5, 5]` | everything wraps to the start |
| `nums = [2, 1, 2, 4, 3]` | `[4, 2, 4, -1, 4]` | duplicates with different answers |

**Common wrong turn here:** popping on `<=`, which answers equal values.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the array on a circle and answer `[5, 4, 3, 2, 1]` by hand.
- **At step 5:** the real algorithmic difficulty. Circularity is handled by visiting each element twice; the stack logic is unchanged from Day 9's next-greater pattern.
- **At step 7:** an implementation problem. Store indices (values repeat), use `i % n`, and push only in the first lap.
