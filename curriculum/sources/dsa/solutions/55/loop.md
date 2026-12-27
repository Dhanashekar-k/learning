# 55. Jump Game: model 7-step loop

[LeetCode 55](https://leetcode.com/problems/jump-game/) · Day 32 · Tools allowed: Days 1 to 32 (greedy, Day 32).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 10^4; 0 ≤ nums[i] ≤ 10^5 [Likely].
- A reachability search can cost O(n^2) = 10^8; the greedy reach is O(n) [Certain].

**Common wrong turn here:** always taking the longest jump, which can land on a zero.

## 2. Contract
- **Input:** `nums`, where nums[i] is the maximum jump length from index i.
- **Output:** `True` if the last index is reachable from index 0 [Certain].
- **Edge cases the output must handle:**
  - one element (already there);
  - a zero at index 0 with more elements;
  - a zero that can be jumped over.

**Common wrong turn here:** returning False for [0].

## 3. Brute force
Mark reachable indices: from each reachable i, mark i + 1 .. i + nums[i]. Time O(n · max jump) = O(n^2), space O(n) [Certain].

**Common wrong turn here:** recursion that tries every jump length without memoisation.

## 4. Target complexity
O(n) time, O(1) space [Certain].

**Common wrong turn here:** BFS with a queue, which is still O(n^2) edges.

## 5. Redundancy
> Marking every index in each jump range repeats work, though the reachable indices always form a prefix 0..reach, so tracking only the farthest reachable index suffices.

**Common wrong turn here:** "ranges overlap" without the prefix property.

## 6. Tool and invariant
> Scan i from left to right while i ≤ reach, updating `reach = max(reach, i + nums[i])`; the reachable set is exactly 0..reach, so the answer is whether reach ≥ n − 1.

**Common wrong turn here:** continuing the scan past an index that is not reachable.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `reach = 0`.
2. For i in order: if i > reach, return False; `reach = max(reach, i + nums[i])`.
3. Return True.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [2, 3, 1, 1, 4]` | `True` | the ordinary case |
| `nums = [3, 2, 1, 0, 4]` | `False` | stuck at a zero |
| `nums = [0]` | `True` | already at the end |
| `nums = [0, 1]` | `False` | stuck at the start |
| `nums = [2, 0, 0]` | `True` | jump exactly to the end |
| `nums = [1, 0, 1]` | `False` | a zero in the middle |

**Common wrong turn here:** no single-element test.

## If you got stuck
- **At step 3:** a comprehension gap. Mark the reachable indices of [3, 2, 1, 0, 4].
- **At step 5:** the real algorithmic difficulty. Why is the reachable set always a prefix?
- **At step 7:** an implementation problem. Check i > reach before using nums[i].
