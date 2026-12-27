# 1262. Greatest Sum Divisible by Three: model 7-step loop

[LeetCode 1262](https://leetcode.com/problems/greatest-sum-divisible-by-three/) · Day 50 (repair) · Tools allowed: Days 1 to 50 (DP over remainders, Day 33; greedy removal, Day 32).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 4·10^4; values 1 to 10^4 [Likely].
- Subsets are 2^n; a DP over three remainders is O(n) [Certain].

**Common wrong turn here:** dropping the single smallest element whenever the total is not divisible.

## 2. Contract
- **Input:** `nums`.
- **Output:** the largest sum of a subset (possibly empty) divisible by 3 [Certain].
- **Edge cases the output must handle:**
  - total already divisible;
  - no non-empty subset works (0);
  - removing two small elements beats removing one large one.

**Common wrong turn here:** forgetting that the empty subset (sum 0) is allowed.

## 3. Brute force
Try every subset. Time O(2^n · n), space O(n) [Certain].

**Common wrong turn here:** modulo applied to individual values only.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** knapsack over sums, O(n · Σ).

## 5. Redundancy
> Enumerating subsets ignores that only each subset sum's remainder mod 3 matters for the future, so three numbers (best sum with remainder 0, 1, 2) summarise all subsets of a prefix.

**Common wrong turn here:** "subsets are many" without the remainder state.

## 6. Tool and invariant
> `best[r]` = largest subset sum of the prefix with remainder r (−inf if none); for each x, new_best[(r + x) % 3] = max(best[(r + x) % 3], best[r] + x), computed from a copy.

**Common wrong turn here:** updating in place, which uses x twice.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. best = [0, −inf, −inf].
2. For each x, update from a snapshot.
3. Return best[0].

| Input | Expected | What it catches |
|---|---|---|
| `nums = [3, 6, 5, 1, 8]` | `18` | the ordinary case |
| `nums = [4]` | `0` | nothing works |
| `nums = [1, 2, 3, 4, 4]` | `12` | the whole array |
| `nums = [2, 2, 5]` | `9` | total already divisible |
| `nums = [2, 2, 7]` | `9` | drop one element of remainder 2 |
| `nums = [2, 2, 8]` | `12` | drop two small elements instead of one large |

**Common wrong turn here:** no test where two small removals win.

## If you got stuck
- **At step 3:** a comprehension gap. Why is 18 best in the first test?
- **At step 5:** the real algorithmic difficulty. What single number per remainder summarises the past?
- **At step 7:** an implementation problem. Update from a snapshot.
