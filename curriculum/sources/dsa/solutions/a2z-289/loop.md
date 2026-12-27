# Frog jump with K distances: model 7-step loop

[Frog jump with K distances (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/frog-jump-with-k-distances?category=1d-dp&source=strivers-a2z-dsa-sheet) · Day 29, optional · Tools allowed: Days 1 to 29 (recursion with memoisation and 1-D DP, Day 29)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: as Frog Jump, but a jump may cover 1 to k stones; signature `frogJump(self, heights, k)` [Unclear].

## 1. Constraints
- 1 ≤ n ≤ 10^5, 1 ≤ k ≤ 100 [Unclear].
- O(n · k) = 10^7 at most; slow but workable in Python [Likely].

**Common wrong turn here:** assuming a sliding-window minimum works (the cost depends on both endpoints' heights).

## 2. Contract
- **Input:** `heights`, k.
- **Output:** the least cost to reach the last stone [Certain].
- **Edge cases the output must handle:**
  - k = 1 (sum of differences);
  - k ≥ n;
  - one stone.

**Common wrong turn here:** jumping past the last stone.

## 3. Brute force
Recursion over the last jump length 1..k. Time O(k^n), space O(n) [Certain].

**Common wrong turn here:** letting j go negative.

## 4. Target complexity
O(n · k) [Certain].

**Common wrong turn here:** O(n log n) with a monotonic structure (does not apply: |h_i − h_j| is not separable).

## 5. Redundancy
> The recursion recomputes f(j) for each j along many paths, though f(i) depends only on f(i − 1)..f(i − k), so filling a table left to right computes each once.

**Common wrong turn here:** not naming the k-term dependency.

## 6. Tool and invariant
> dp[i] = least cost to reach stone i, computed from dp[i − j] + |h_i − h_{i−j}| for 1 ≤ j ≤ min(k, i).

**Common wrong turn here:** using k instead of min(k, i).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. dp[0] = 0.
2. dp[i] = min over j of dp[i − j] + |h_i − h_{i−j}|.
3. Return dp[n − 1].

| Input | Expected | What it catches |
|---|---|---|
| `heights = [10, 5, 20, 0, 15], k = 2` | `15` | the ordinary case |
| `heights = [15, 4, 1, 14, 15], k = 3` | `2` | long jump wins |
| `heights = [5], k = 1` | `0` | one stone |
| `heights = [1, 100, 1], k = 1` | `198` | k = 1 |

**Common wrong turn here:** no k = 1 test.

## If you got stuck
- **At step 3:** a comprehension gap. Fill dp for the second test.
- **At step 5:** the real algorithmic difficulty. What does dp[i] depend on?
- **At step 7:** an implementation problem. Clamp the jump length at i.
