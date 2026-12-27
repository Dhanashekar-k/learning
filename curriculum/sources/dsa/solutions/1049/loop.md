# 1049. Last Stone Weight II: model 7-step loop

[LeetCode 1049](https://leetcode.com/problems/last-stone-weight-ii/) · Day 31, optional · Tools allowed: Days 1 to 31 (grid DP and knapsack, Day 31)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 30, weights 1 to 100 [Likely].
- Subset sums up to 1500, so the DP is about 4.5 · 10^4 steps [Certain].

**Common wrong turn here:** simulating 'smash the two heaviest' (that is 1046, and it is not optimal here).

## 2. Contract
- **Input:** `stones`.
- **Output:** the smallest possible weight of the last stone (0 if none remain) [Certain].
- **Edge cases the output must handle:**
  - one stone;
  - two equal stones (0);
  - greedy-heaviest is not optimal.

**Common wrong turn here:** returning the number of stones.

## 3. Brute force
Search over every smash: replace any pair (x, y) by |x − y| (dropped if 0), memoised on the sorted multiset. Time exponential, space exponential [Certain].

**Common wrong turn here:** memoising on the unsorted tuple (misses equal states).

## 4. Target complexity
O(n · S) for S = total weight [Certain].

**Common wrong turn here:** nothing much faster.

## 5. Redundancy
> The game search explores smash orders, though every final weight equals |S − 2 · A| for some subset A (the stones that end with a plus sign) and every such value is reachable, so the answer is a subset-sum question.

**Common wrong turn here:** not naming the sign assignment.

## 6. Tool and invariant
> reach = set (bitset) of achievable subset sums; the answer is min over a in reach with 2a ≤ S of S − 2a.

**Common wrong turn here:** taking a > S / 2 (that gives a negative value).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. S = sum; reach = bitset with bit 0.
2. reach |= reach << x for each stone.
3. Answer = S − 2 · (largest reachable a ≤ S // 2).

| Input | Expected | What it catches |
|---|---|---|
| `stones = [2, 7, 4, 1, 8, 1]` | `1` | the ordinary case |
| `stones = [31, 26, 33, 21, 40]` | `5` | greedy fails |
| `stones = [1]` | `1` | one stone |
| `stones = [1, 1]` | `0` | cancels out |

**Common wrong turn here:** no one-stone test.

## If you got stuck
- **At step 3:** a comprehension gap. Write each result as a sum with signs.
- **At step 5:** the real algorithmic difficulty. Which signed sums can you get?
- **At step 7:** an implementation problem. Pick the subset sum closest to S/2 from below.
