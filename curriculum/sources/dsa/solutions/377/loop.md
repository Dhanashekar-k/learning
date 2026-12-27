# 377. Combination Sum IV: model 7-step loop

[LeetCode 377](https://leetcode.com/problems/combination-sum-iv/) · Day 34 (mixed set) · Tools allowed: Days 1 to 34 (1-D DP, Day 29).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 to 200 distinct positive numbers, each at most 1000; 1 ≤ target ≤ 1000; the answer fits a 32-bit integer [Likely].
- O(target · len(nums)) = 2·10^5 [Certain].

**Common wrong turn here:** reading "combination" in the title literally; different orders count as different sequences here.

## 2. Contract
- **Input:** `nums` (each usable any number of times) and `target`.
- **Output:** the number of ordered sequences of elements of nums that sum to target [Certain].
- **Edge cases the output must handle:**
  - no way to reach the target (0);
  - target equal to an element;
  - orderings: (1, 2) and (2, 1) both count.

**Common wrong turn here:** looping coins outside and amounts inside, which counts multisets (that is 518).

## 3. Brute force
Recursively pick the next element while the sum stays ≤ target, counting sequences that hit target exactly. Time exponential in target, space O(target) [Certain].

**Common wrong turn here:** sorting nums and enforcing non-decreasing picks, which counts combinations instead of sequences.

## 4. Target complexity
O(target · len(nums)) time, O(target) space [Certain].

**Common wrong turn here:** a 2-D table indexed by the last element used.

## 5. Redundancy
> The recursion counts the ways to finish from the same remaining amount over and over, though that count depends only on the remaining amount, since any element may come next.

**Common wrong turn here:** "branching repeats" without naming the remaining amount as the state.

## 6. Tool and invariant
> `ways[t]` = number of ordered sequences summing to t; split by the last element: `ways[t] = Σ ways[t − x]` over x ≤ t, with `ways[0] = 1`, filling t upward with the amount loop outside.

**Common wrong turn here:** putting the nums loop outside, which fixes an order of elements and undercounts.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `ways = [1] + [0] · target`.
2. For t = 1..target, for x in nums with x ≤ t: `ways[t] += ways[t − x]`.
3. Return `ways[target]`.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 2, 3], target = 4` | `7` | the ordinary case |
| `nums = [9], target = 3` | `0` | unreachable |
| `nums = [1], target = 1` | `1` | smallest |
| `nums = [2, 1], target = 3` | `3` | orders count separately |
| `nums = [1, 2, 3], target = 10` | `274` | larger target |

**Common wrong turn here:** no test that tells combinations from sequences.

## If you got stuck
- **At step 3:** a comprehension gap. List the seven sequences for target 4.
- **At step 5:** the real algorithmic difficulty here is small: split by the last element of the sequence.
- **At step 7:** an implementation problem. Amounts outside, nums inside.
