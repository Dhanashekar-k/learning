# Largest Divisible Subset: model 7-step loop

[Largest Divisible Subset](https://leetcode.com/problems/largest-divisible-subset/) (LeetCode 368, Striver A2Z item) · Day 49 (coverage) · Tools allowed: Days 1 to 49 (LIS-style DP with parent pointers, Day 30).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 1000; distinct positive integers up to 2·10^9 [Likely].
- 2^n subsets is impossible; sorting plus an O(n^2) chain DP is 10^6 [Certain].

**Common wrong turn here:** checking only adjacent pairs without sorting first.

## 2. Contract
- **Input:** `nums`.
- **Output:** a largest subset in which every pair (a, b) has a % b == 0 or b % a == 0; any largest one is accepted [Certain].
- **Edge cases the output must handle:**
  - one element;
  - several subsets of the same maximum size;
  - 1 in the input (divides everything).

**Common wrong turn here:** returning the size instead of the subset.

## 3. Brute force
Try every subset and keep the largest whose pairs all divide. Time O(2^n · n^2), space O(n) [Certain].

**Common wrong turn here:** checking divisibility in one direction only.

## 4. Target complexity
O(n^2) [Certain].

**Common wrong turn here:** a graph and longest-path search without the sorted-chain insight.

## 5. Redundancy
> Checking every pair of a subset is unnecessary, though after sorting, divisibility is transitive along the chain, so a sorted set is valid exactly when each element divides the next, which turns the problem into a longest chain (LIS-style) DP.

**Common wrong turn here:** missing transitivity, which is what lets adjacent checks suffice.

## 6. Tool and invariant
> Sort ascending; `size[i]` = largest valid chain ending at nums[i]; `size[i] = 1 + max size[j]` over j < i with nums[i] % nums[j] == 0; keep parent pointers to rebuild the chain.

**Common wrong turn here:** forgetting parent pointers and trying to rebuild from sizes alone.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Sort.
2. Double loop for size and parent.
3. Follow parents back from the best index.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 2, 4, 8]` | `[1, 2, 4, 8]` | a full chain |
| `nums = [1, 2, 3]` | `[1, 2]` | ties (either [1, 2] or [1, 3]) |
| `nums = [7]` | `[7]` | one element |
| `nums = [3, 4, 16, 8]` | `[4, 8, 16]` | unsorted input |
| `nums = [5, 9, 18, 54, 108, 540, 90, 180, 360, 720]` | `[9, 18, 90, 180, 360, 720]` | a long chain among distractors |

**Common wrong turn here:** no tie test.

## If you got stuck
- **At step 3:** a comprehension gap. Why is [4, 8, 16] valid but [3, 4, 8] not?
- **At step 5:** the real algorithmic difficulty. Why do adjacent checks suffice after sorting?
- **At step 7:** an implementation problem. Keep parents.
