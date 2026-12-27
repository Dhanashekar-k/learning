# 287. Find the Duplicate Number: model 7-step loop

[LeetCode 287](https://leetcode.com/problems/find-the-duplicate-number/) · Day 14, coverage set · Tools allowed: Days 1 to 14 (fast and slow pointers from Day 12, binary search on the answer from Day 11).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n up to 10^5; the array has n + 1 values, each in `[1, n]`; exactly one value repeats, possibly more than twice; the array must not be modified and extra space should be O(1) [Likely].
- Pairs are O(n^2) = 10^10. A hash set is O(n) time but O(n) space; sorting modifies or copies. The space rule rules both out [Certain].

**Common wrong turn here:** the sum formula `sum − n(n+1)/2`, which fails when the duplicate appears three or more times (some values are then missing).

## 2. Contract
- **Input:** `nums` (n + 1 values in `[1, n]`).
- **Output:** the repeated value [Certain].
- **Edge cases the output must handle:**
  - n = 1 (`[1, 1]`);
  - the duplicate appearing many times (`[3, 3, 3, 3, 3]`);
  - the duplicate equal to n or to 1.

**Common wrong turn here:** assuming the duplicate appears exactly twice.

## 3. Brute force
For each pair of positions, compare values. Time O(n^2), space O(1) [Certain].

**Common wrong turn here:** sorting in place to compare neighbours, which breaks the "do not modify" rule.

## 4. Target complexity
O(n) time and O(1) space; O(n log n) with O(1) space is the fallback [Certain].

**Common wrong turn here:** marking visited values by negating entries without restoring them.

## 5. Redundancy
> Comparing pairs ignores that every value is a valid index, so `i → nums[i]` is a function on positions whose path from 0 must enter a cycle exactly at the repeated value, which fast and slow pointers find without memory.

**Common wrong turn here:** "too many pairs" without the index-as-pointer view.

## 6. Tool and invariant
> Follow `next(i) = nums[i]` from index 0 (no value points to 0, so 0 is on the tail): slow moves one step and fast two until they meet inside the cycle, then a pointer restarted at 0 and the meeting pointer, stepping together, meet at the cycle's entrance, which has two predecessors and is therefore the duplicate.

**Common wrong turn here:** returning the first meeting point, which is somewhere in the cycle, not its entrance.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `slow = fast = 0`; repeat `slow = nums[slow]`, `fast = nums[nums[fast]]` until they are equal.
2. `slow = 0`; while `slow != fast`: both step once.
3. Return `slow`.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 3, 4, 2, 2]` | `2` | the ordinary case |
| `nums = [3, 1, 3, 4, 2]` | `3` | duplicate not adjacent |
| `nums = [3, 3, 3, 3, 3]` | `3` | many copies (sum trick fails) |
| `nums = [1, 1]` | `1` | n = 1 |
| `nums = [2, 5, 9, 6, 9, 3, 8, 9, 7, 1]` | `9` | duplicate equal to n, three copies |
| `nums = [1, 4, 4, 2, 4]` | `4` | missing values |

**Common wrong turn here:** starting at `nums[0]` for one pointer and 0 for the other in phase 1, which breaks the meeting arithmetic.

## If you got stuck
- **At step 3:** a comprehension gap. Draw arrows `i → nums[i]` for the first example and see the shape.
- **At step 5:** the real algorithmic difficulty. Seeing the array as a linked list is the whole trick; then it is Linked List Cycle II from Day 12. If that does not come, binary search on the value with the count `#{x ≤ mid}` also meets the space rule.
- **At step 7:** an implementation problem. Both pointers start at 0, and phase 2 restarts one of them at 0.
