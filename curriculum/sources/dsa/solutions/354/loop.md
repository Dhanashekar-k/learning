# 354. Russian Doll Envelopes: model 7-step loop

[LeetCode 354](https://leetcode.com/problems/russian-doll-envelopes/) · Day 44 · Tools allowed: Days 1 to 44 (LIS in n log n, Day 44).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 10^5; widths and heights up to 10^5 [Likely].
- The O(n^2) nesting DP is 5·10^9: too slow. Sorting plus patience LIS is O(n log n) [Certain].

**Common wrong turn here:** sorting both dimensions ascending, which lets equal widths nest.

## 2. Contract
- **Input:** `envelopes[i] = [w, h]`.
- **Output:** the most envelopes that can be nested, each strictly smaller in both width and height than the one containing it; no rotation [Certain].
- **Edge cases the output must handle:**
  - equal widths (cannot nest);
  - identical envelopes;
  - one envelope.

**Common wrong turn here:** rotating envelopes.

## 3. Brute force
Sort by width, then LIS-style DP: `dp[j] = 1 + max dp[i]` over i with both dimensions strictly smaller. Time O(n^2), space O(n) [Certain].

**Common wrong turn here:** non-strict comparisons.

## 4. Target complexity
O(n log n) [Certain].

**Common wrong turn here:** 2-D segment trees.

## 5. Redundancy
> After sorting by width the brute force still compares all pairs, though sorting by width ascending and, for equal widths, height descending makes any strictly increasing sequence of heights automatically strictly increasing in width, so the problem becomes a 1-D LIS on heights.

**Common wrong turn here:** missing the descending tie-break.

## 6. Tool and invariant
> Sort by (w ascending, h descending); run patience LIS on the heights with bisect_left; equal-width envelopes have non-increasing heights, so at most one of them can enter any strictly increasing run.

**Common wrong turn here:** bisect_right, which allows equal heights.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Sort with key (w, −h).
2. tails list; for each h, replace at bisect_left or append.
3. Return len(tails).

| Input | Expected | What it catches |
|---|---|---|
| `envelopes = [[5, 4], [6, 4], [6, 7], [2, 3]]` | `3` | the ordinary case |
| `envelopes = [[1, 1], [1, 1], [1, 1]]` | `1` | identical |
| `envelopes = [[1, 2]]` | `1` | one envelope |
| `envelopes = [[1, 1], [2, 2], [3, 3]]` | `3` | a full chain |
| `envelopes = [[4, 5], [4, 6], [6, 7], [2, 3], [1, 1]]` | `4` | equal widths |

**Common wrong turn here:** no equal-width test.

## If you got stuck
- **At step 3:** a comprehension gap. Nest the first test's envelopes by hand.
- **At step 5:** the real algorithmic difficulty. How do you stop two equal widths from both joining an increasing run?
- **At step 7:** an implementation problem. Height descending on ties; bisect_left.
