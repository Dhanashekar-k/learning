# 135. Candy: model 7-step loop

[LeetCode 135](https://leetcode.com/problems/candy/) · Day 32, optional · Tools allowed: Days 1 to 32 (greedy with an exchange argument, Day 32)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 2 · 10^4 [Likely].
- Two linear passes [Certain].

**Common wrong turn here:** one left-to-right pass (misses decreasing runs).

## 2. Contract
- **Input:** `ratings`.
- **Output:** the minimum candies such that each child has at least 1 and a higher rating than a neighbour means more candy [Certain].
- **Edge cases the output must handle:**
  - equal neighbours (no constraint between them);
  - strictly decreasing;
  - one child.

**Common wrong turn here:** giving equal ratings equal candy.

## 3. Brute force
Start everyone at 1 and repeatedly fix any violated neighbour pair until nothing changes. Time O(n²), space O(n) [Certain].

**Common wrong turn here:** stopping after one sweep.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** nothing faster: every rating is read.

## 5. Redundancy
> The relaxation sweeps repeatedly push increases along long decreasing runs, though each child's requirement is the longer of its increasing run from the left and from the right, which two passes compute.

**Common wrong turn here:** not naming the two run lengths.

## 6. Tool and invariant
> After the left pass, left[i] = 1 + left[i − 1] when rating rises, else 1; after the right pass, candy[i] = max(left[i], right[i]), which satisfies both neighbours and is minimal.

**Common wrong turn here:** adding the two passes instead of taking the max.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. left pass for rises from the left.
2. right pass for rises from the right, taking the max.
3. Sum.

| Input | Expected | What it catches |
|---|---|---|
| `ratings = [1, 0, 2]` | `5` | the ordinary case |
| `ratings = [1, 2, 2]` | `4` | equal neighbours |
| `ratings = [1]` | `1` | one child |
| `ratings = [1, 3, 2, 2, 1]` | `7` | peak then plateau |

**Common wrong turn here:** no equal-neighbours test.

## If you got stuck
- **At step 3:** a comprehension gap. Hand out candy for [1, 3, 2, 2, 1].
- **At step 5:** the real algorithmic difficulty. What forces a child's minimum from each side?
- **At step 7:** an implementation problem. Take the max of the two passes.
