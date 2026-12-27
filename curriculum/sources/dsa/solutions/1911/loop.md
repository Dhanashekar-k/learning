# 1911. Maximum Alternating Subsequence Sum: model 7-step loop

[LeetCode 1911](https://leetcode.com/problems/maximum-alternating-subsequence-sum/) · Test 7, cold · Best tool: two-state DP (even/odd length), a state machine (Day 33).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 10^5; values 1 to 10^5 [Likely].
- Subsequences are 2^n; a two-state DP is O(n) [Certain].

**Common wrong turn here:** taking the max element only.

## 2. Contract
- **Input:** `nums`.
- **Output:** the maximum over non-empty subsequences of (sum at even positions) − (sum at odd positions), positions counted 0-based within the subsequence [Certain].
- **Edge cases the output must handle:**
  - one element;
  - strictly increasing input (answer = the last element);
  - zig-zag input.

**Common wrong turn here:** positions counted in the original array instead of in the subsequence.

## 3. Brute force
Every non-empty subsequence. Time O(2^n · n), space O(n) [Certain].

**Common wrong turn here:** forcing even length.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** O(n^2) DP over pairs.

## 5. Redundancy
> Enumerating subsequences ignores that the future only cares whether the chosen subsequence has even or odd length so far, so two running bests summarise every prefix.

**Common wrong turn here:** "subsequences are many" without the parity state.

## 6. Tool and invariant
> `even` = best value of a subsequence of the prefix with even length (next pick is added), `odd` = best with odd length (next pick is subtracted); for x: odd' = max(odd, even + x), even' = max(even, odd − x), using old values.

**Common wrong turn here:** updating even with the new odd value in the same step.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. even = 0, odd = −inf.
2. Update both from the old pair per element.
3. Return odd (a best subsequence ends on an added element).

| Input | Expected | What it catches |
|---|---|---|
| `nums = [4, 2, 5, 3]` | `7` | the ordinary case |
| `nums = [5, 6, 7, 8]` | `8` | increasing |
| `nums = [6, 2, 1, 2, 4, 5]` | `10` | several swings |
| `nums = [3]` | `3` | one element |
| `nums = [1, 5, 1, 5, 1]` | `9` | zig-zag (5 − 1 + 5) |

**Common wrong turn here:** no increasing-input test.

## If you got stuck
- **At step 3:** a comprehension gap. Pick the subsequence for 7 in the first test.
- **At step 5:** the real algorithmic difficulty. What single bit about the past matters?
- **At step 7:** an implementation problem. Update from old values.
