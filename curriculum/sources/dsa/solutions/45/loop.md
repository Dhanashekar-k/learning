# 45. Jump Game II: model 7-step loop

[LeetCode 45](https://leetcode.com/problems/jump-game-ii/) · Day 32 · Tools allowed: Days 1 to 32 (greedy, Day 32; BFS layers, Day 23).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 10^4; 0 ≤ nums[i] ≤ 1000; the last index is always reachable [Likely].
- DP over indices is O(n · max jump) = 10^7; the greedy layer scan is O(n) [Certain].

**Common wrong turn here:** always taking the longest jump, which is not always optimal.

## 2. Contract
- **Input:** `nums`, maximum jump lengths.
- **Output:** the fewest jumps from index 0 to the last index [Certain].
- **Edge cases the output must handle:**
  - one element (0 jumps);
  - one jump straight to the end;
  - all ones.

**Common wrong turn here:** counting a jump when already at the last index.

## 3. Brute force
BFS over indices: from i, enqueue every unvisited i + 1 .. i + nums[i]. Time O(n · max jump), space O(n) [Certain].

**Common wrong turn here:** DFS that tries every jump sequence.

## 4. Target complexity
O(n) time, O(1) space [Certain].

**Common wrong turn here:** keeping an explicit queue for the BFS.

## 5. Redundancy
> The BFS examines each jump edge separately, though the indices reachable in k jumps form a contiguous window, so the next window is just up to the farthest reach from the current one.

**Common wrong turn here:** "edges are many" without the contiguous-layer property.

## 6. Tool and invariant
> Scan with `end` = the last index reachable using `jumps` jumps and `far` = the farthest reachable using one more; when i reaches `end`, take a jump: `jumps += 1`, `end = far`.

**Common wrong turn here:** scanning up to n − 1 inclusive, which counts an extra jump when `end` lands exactly on the last index.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `jumps = end = far = 0`.
2. For i in 0..n − 2: `far = max(far, i + nums[i])`; if i == end: `jumps += 1`, `end = far`.
3. Return `jumps`.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [2, 3, 1, 1, 4]` | `2` | the ordinary case |
| `nums = [2, 3, 0, 1, 4]` | `2` | a zero on the way |
| `nums = [0]` | `0` | already at the end |
| `nums = [1, 1, 1, 1]` | `3` | all ones |
| `nums = [10, 1, 1, 1]` | `1` | one jump |
| `nums = [1, 2]` | `1` | stop before the last index |

**Common wrong turn here:** no single-element test.

## If you got stuck
- **At step 3:** a comprehension gap. Write the indices reachable in exactly 1 and 2 jumps for the first test.
- **At step 5:** the real algorithmic difficulty. The reachable set after k jumps is a window; find the next window's end.
- **At step 7:** an implementation problem. Loop to n − 2 only.
