# 494. Target Sum: model 7-step loop

[LeetCode 494](https://leetcode.com/problems/target-sum/) · Day 31 · Tools allowed: Days 1 to 31 (counting knapsack, Day 31).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 20; 0 ≤ nums[i] ≤ 1000; sum(nums) ≤ 1000; −1000 ≤ target ≤ 1000 [Likely].
- 2^20 ≈ 10^6 sign choices is borderline fine; the counting DP is O(n · sum) = 2·10^4 [Certain].

**Common wrong turn here:** ignoring zeros, each of which doubles the count (+0 and −0 are different expressions).

## 2. Contract
- **Input:** `nums` and `target`.
- **Output:** the number of ways to put + or − before each number so the expression equals target [Certain].
- **Edge cases the output must handle:**
  - zeros in nums;
  - |target| larger than the total (0 ways);
  - (total + target) odd (0 ways).

**Common wrong turn here:** a negative target producing a negative array index.

## 3. Brute force
Try both signs for every number recursively. Time O(2^n), space O(n) [Certain].

**Common wrong turn here:** pruning by "running sum already past target", which is wrong because later numbers can subtract.

## 4. Target complexity
O(n · total) time, O(total) space [Certain].

**Common wrong turn here:** a dictionary over every possible running sum when the subset-sum reduction halves the range.

## 5. Redundancy
> The sign search reaches the same running sum many times at the same index, though the count of ways to finish depends only on (index, running sum); better still, choosing the plus set P with sum(P) = (total + target) / 2 turns it into counting subsets with a fixed sum.

**Common wrong turn here:** "branches repeat" without the algebra P − (total − P) = target.

## 6. Tool and invariant
> `ways[s]` = number of subsets of the processed elements summing to s; for each x, update s from goal down to x with `ways[s] += ways[s − x]`; zeros double every count automatically.

**Common wrong turn here:** iterating upward, which counts an element twice.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. If `|target| > total` or `(total + target)` is odd, return 0; `goal = (total + target) // 2`.
2. `ways = [1] + [0] · goal`; for each x, s from goal down to x: `ways[s] += ways[s − x]`.
3. Return `ways[goal]`.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 1, 1, 1, 1], target = 3` | `5` | the ordinary case |
| `nums = [1], target = 1` | `1` | one element |
| `nums = [1], target = 2` | `0` | target beyond the total |
| `nums = [0, 0, 0, 0, 0, 0, 0, 0, 1], target = 1` | `256` | zeros double the count |
| `nums = [1, 0], target = 1` | `2` | one zero |
| `nums = [100], target = -200` | `0` | negative target beyond the total |

**Common wrong turn here:** no test with zeros.

## If you got stuck
- **At step 3:** a comprehension gap. List the five expressions for the first test.
- **At step 5:** the real algorithmic difficulty. Write the expression as sum(P) − sum(N) and solve for sum(P).
- **At step 7:** an implementation problem. Check parity and range before building the table.
