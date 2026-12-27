# 2275. Largest Combination With Bitwise AND Greater Than Zero: model 7-step loop

[LeetCode 2275](https://leetcode.com/problems/largest-combination-with-bitwise-and-greater-than-zero/) · Day 36, optional · Tools allowed: Days 1 to 36 (bits and number theory, Day 36)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 10^5, values up to 10^7 (24 bits) [Likely].
- 24 bit counts, O(24 n) [Certain].

**Common wrong turn here:** greedily intersecting numbers one at a time.

## 2. Contract
- **Input:** `candidates`.
- **Output:** the size of the largest subset whose AND is positive [Certain].
- **Edge cases the output must handle:**
  - one number;
  - pairwise disjoint bits (1);
  - all equal.

**Common wrong turn here:** requiring the AND to be a specific value.

## 3. Brute force
Try every subset. Time O(2^n · n), space O(n) [Certain].

**Common wrong turn here:** including the empty subset (its AND is undefined).

## 4. Target complexity
O(n · 24) [Certain].

**Common wrong turn here:** nothing faster: every number is read.

## 5. Redundancy
> A subset's AND is positive exactly when some single bit is set in all its members, so the best subset is all numbers sharing the most common bit.

**Common wrong turn here:** not naming the per-bit view.

## 6. Tool and invariant
> count[b] = number of candidates with bit b set; any subset with positive AND lies inside some bit's group, and each whole group works.

**Common wrong turn here:** counting set bits per number instead of per bit position.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. For each bit b < 24, count candidates with that bit.
2. Answer = max count.
3. Return it.

| Input | Expected | What it catches |
|---|---|---|
| `candidates = [16, 17, 71, 62, 12, 24, 14]` | `4` | the ordinary case |
| `candidates = [8, 8]` | `2` | equal |
| `candidates = [1]` | `1` | one number |
| `candidates = [1, 2, 4]` | `1` | disjoint bits |

**Common wrong turn here:** no disjoint-bits test.

## If you got stuck
- **At step 3:** a comprehension gap. Write the numbers of the first test in binary.
- **At step 5:** the real algorithmic difficulty. When is an AND positive?
- **At step 7:** an implementation problem. Count per bit position.
