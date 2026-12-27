# 268. Missing Number: model 7-step loop

[LeetCode 268](https://leetcode.com/problems/missing-number/) · Day 36 · Tools allowed: Days 1 to 36 (XOR tricks, Day 36; hashing, Day 3).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n = len(nums), 1 ≤ n ≤ 10^4; the values are distinct and lie in 0..n, so exactly one value is missing [Likely].
- O(n) time and O(1) extra space is the follow-up [Likely].

**Common wrong turn here:** sorting and scanning, O(n log n), when O(n) is easy.

## 2. Contract
- **Input:** `nums`, n distinct numbers from 0..n.
- **Output:** the one number in 0..n that is missing [Certain].
- **Edge cases the output must handle:**
  - the missing number is 0;
  - the missing number is n;
  - n = 1.

**Common wrong turn here:** looping only to n − 1 and never considering n itself.

## 3. Brute force
For each k in 0..n, check whether k is in the list. Time O(n^2), space O(1) [Certain].

**Common wrong turn here:** forgetting k = n.

## 4. Target complexity
O(n) time, O(1) space [Certain].

**Common wrong turn here:** a set, which is O(n) space.

## 5. Redundancy
> Searching the list for each candidate repeats a full scan per candidate, though the expected total 0 + 1 + … + n (or the XOR of 0..n) differs from the actual one by exactly the missing value.

**Common wrong turn here:** "searches repeat" without the cancellation idea.

## 6. Tool and invariant
> XOR every index 0..n with every element; each present value appears twice and cancels, leaving only the missing value.

**Common wrong turn here:** starting the XOR at 0 but forgetting to include n.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `x = n`.
2. For each i: `x ^= i ^ nums[i]`.
3. Return `x`.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [3, 0, 1]` | `2` | the ordinary case |
| `nums = [0, 1]` | `2` | missing n |
| `nums = [9, 6, 4, 2, 3, 5, 7, 0, 1]` | `8` | longer input |
| `nums = [1]` | `0` | missing 0 |
| `nums = [0]` | `1` | n = 1 |

**Common wrong turn here:** no test where the missing value is n.

## If you got stuck
- **At step 3:** a comprehension gap. Which values from 0..3 appear in [3, 0, 1]?
- **At step 5:** the real algorithmic difficulty here is small: compare what should be there with what is.
- **At step 7:** an implementation problem. Seed the XOR with n.
