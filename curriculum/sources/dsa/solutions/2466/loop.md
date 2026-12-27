# 2466. Count Ways To Build Good Strings: model 7-step loop

[LeetCode 2466](https://leetcode.com/problems/count-ways-to-build-good-strings/) · Day 32 (DP review) · Tools allowed: Days 1 to 32 (1-D DP, Day 29).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ low ≤ high ≤ 10^5; 1 ≤ zero, one ≤ low; answer modulo 10^9 + 7 [Likely].
- Enumerating strings is exponential; a DP over lengths is O(high) [Certain].

**Common wrong turn here:** counting only strings of length exactly high.

## 2. Contract
- **Input:** low, high, zero, one; a string is built by repeatedly appending either `zero` copies of "0" or `one` copies of "1".
- **Output:** the number of distinct strings that can be built with length in [low, high], modulo 10^9 + 7 [Certain].
- **Edge cases the output must handle:**
  - zero == one (both blocks the same length but different characters);
  - lengths in the range that cannot be built;
  - low == high.

**Common wrong turn here:** treating equal block lengths as one choice.

## 3. Brute force
Recursively append either block while the length stays ≤ high, counting every string whose length is ≥ low. Time exponential in high / min(zero, one), space O(high) [Certain].

**Common wrong turn here:** worrying that two different block sequences give the same string; they cannot, because the first differing block changes a character.

## 4. Target complexity
O(high) time and space [Certain].

**Common wrong turn here:** a 2-D DP over (zeros used, ones used).

## 5. Redundancy
> The recursion builds every string separately, though the number of strings of length L depends only on L (the last block was a zero-block or a one-block), so one count per length suffices.

**Common wrong turn here:** "strings are many" without counting by length.

## 6. Tool and invariant
> `dp[L]` = number of buildable strings of length L, with `dp[0] = 1` and `dp[L] = dp[L − zero] + dp[L − one]`; the answer is the sum of dp[low..high] modulo 10^9 + 7.

**Common wrong turn here:** forgetting to reduce modulo while filling the table (Python will not overflow, but the numbers get huge and slow).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `dp = [1] + [0] · high`.
2. For L = 1..high: add `dp[L − zero]` and `dp[L − one]` when the index is ≥ 0, modulo M.
3. Return `sum(dp[low : high + 1]) % M`.

| Input | Expected | What it catches |
|---|---|---|
| `low = 3, high = 3, zero = 1, one = 1` | `8` | the ordinary case |
| `low = 2, high = 3, zero = 1, one = 2` | `5` | a range of lengths |
| `low = 1, high = 1, zero = 1, one = 1` | `2` | smallest |
| `low = 5, high = 5, zero = 2, one = 2` | `0` | unbuildable length |
| `low = 4, high = 4, zero = 2, one = 2` | `4` | equal block lengths |

**Common wrong turn here:** no test where some lengths are unbuildable.

## If you got stuck
- **At step 3:** a comprehension gap. List the five strings for the second test.
- **At step 5:** the real algorithmic difficulty here is small: split by the last block appended.
- **At step 7:** an implementation problem. Guard negative indices; sum only the range.
