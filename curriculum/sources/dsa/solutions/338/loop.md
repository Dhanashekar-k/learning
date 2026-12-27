# 338. Counting Bits: model 7-step loop

[LeetCode 338](https://leetcode.com/problems/counting-bits/) · Day 42, coverage set · Tools allowed: Days 1 to 42 (bit tricks, Day 36; DP, Day 29).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 0 ≤ n ≤ 10^5 [Likely].
- Counting each number's bits separately is O(n log n); the DP is O(n), as the follow-up asks [Certain].

**Common wrong turn here:** returning a list of length n instead of n + 1.

## 2. Contract
- **Input:** n.
- **Output:** a list `ans` of length n + 1 with ans[i] = number of set bits in i [Certain].
- **Edge cases the output must handle:**
  - n = 0 ([0]);
  - powers of two;
  - n not a power of two.

**Common wrong turn here:** starting at 1 and leaving out ans[0].

## 3. Brute force
`bin(i).count("1")` for every i. Time O(n log n), space O(n) [Certain].

**Common wrong turn here:** looping to n − 1.

## 4. Target complexity
O(n) time [Certain].

**Common wrong turn here:** splitting at powers of two with extra bookkeeping when a one-line recurrence works.

## 5. Redundancy
> Counting each number's bits from scratch ignores that i shifted right by one is a smaller number whose count is already known, and i differs from it only in the lowest bit.

**Common wrong turn here:** "counts repeat" without relating i to i >> 1.

## 6. Tool and invariant
> `ans[i] = ans[i >> 1] + (i & 1)`, filled in increasing i, since i >> 1 < i for i ≥ 1.

**Common wrong turn here:** `ans[i − 1] + 1`, which is wrong whenever i − 1 ends in ones.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `ans = [0] · (n + 1)`.
2. For i = 1..n: `ans[i] = ans[i >> 1] + (i & 1)`.
3. Return ans.

| Input | Expected | What it catches |
|---|---|---|
| `n = 2` | `[0, 1, 1]` | small |
| `n = 5` | `[0, 1, 1, 2, 1, 2]` | the ordinary case |
| `n = 0` | `[0]` | zero |
| `n = 1` | `[0, 1]` | one |
| `n = 8` | `[0, 1, 1, 2, 1, 2, 2, 3, 1]` | a power of two resets the count |

**Common wrong turn here:** no n = 0 test.

## If you got stuck
- **At step 3:** a comprehension gap. Write 0..5 in binary.
- **At step 5:** the real algorithmic difficulty here is small: relate i to i >> 1.
- **At step 7:** an implementation problem. Length n + 1.
