# 1899. Merge Triplets to Form Target Triplet: model 7-step loop

[LeetCode 1899](https://leetcode.com/problems/merge-triplets-to-form-target-triplet/) · Day 35, coverage set · Tools allowed: Days 1 to 35 (greedy, Day 32).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ number of triplets ≤ 10^5; every value from 1 to 1000 [Likely].
- One pass O(n) [Certain].

**Common wrong turn here:** searching for an order of merges; merging is a coordinate-wise max, so order does not matter.

## 2. Contract
- **Input:** `triplets` and `target`; merging two triplets replaces one with their coordinate-wise maximum.
- **Output:** `True` if some sequence of merges can make some triplet equal target [Certain].
- **Edge cases the output must handle:**
  - a triplet already equal to target;
  - every triplet exceeds target in some coordinate;
  - each coordinate of target reached by a different triplet.

**Common wrong turn here:** using a triplet that exceeds target in any coordinate (the excess can never be removed).

## 3. Brute force
Try every non-empty subset; its coordinate-wise maximum is what merging all of it produces; check against target. Time O(2^n · n), space O(n) [Certain].

**Common wrong turn here:** forgetting that a single triplet (no merges) also counts.

## 4. Target complexity
O(n) time, O(1) space [Certain].

**Common wrong turn here:** sorting the triplets.

## 5. Redundancy
> Trying subsets ignores that adding any triplet whose values are all ≤ target never hurts, so the best subset is simply all such triplets.

**Common wrong turn here:** "subsets are many" without the "safe triplets never hurt" argument.

## 6. Tool and invariant
> Keep only triplets with every coordinate ≤ the target's; the target is reachable exactly when, for each coordinate, some kept triplet equals the target there.

**Common wrong turn here:** requiring one triplet to match two coordinates at once.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `found = [False, False, False]`.
2. For each triplet with all values ≤ target: mark coordinates where it equals target.
3. Return `all(found)`.

| Input | Expected | What it catches |
|---|---|---|
| `triplets = [[2, 5, 3], [1, 8, 4], [1, 7, 5]], target = [2, 7, 5]` | `True` | the ordinary case |
| `triplets = [[3, 4, 5], [4, 5, 6]], target = [3, 2, 5]` | `False` | every triplet overshoots |
| `triplets = [[2, 5, 3], [2, 3, 4], [1, 2, 5], [5, 2, 3]], target = [5, 5, 5]` | `True` | three different triplets |
| `triplets = [[1, 1, 1]], target = [1, 1, 1]` | `True` | already equal |
| `triplets = [[1, 3, 1]], target = [1, 2, 1]` | `False` | overshoot in one coordinate |

**Common wrong turn here:** no test where a triplet that matches one coordinate must be rejected for overshooting another.

## If you got stuck
- **At step 3:** a comprehension gap. Merge the first test's useful triplets by hand.
- **At step 5:** the real algorithmic difficulty here is small: merging can only raise values, so discard anything that overshoots.
- **At step 7:** an implementation problem. Filter first, then check each coordinate separately.
