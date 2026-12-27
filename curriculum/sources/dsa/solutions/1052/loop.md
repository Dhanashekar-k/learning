# 1052. Grumpy Bookstore Owner: model 7-step loop

[LeetCode 1052](https://leetcode.com/problems/grumpy-bookstore-owner/) · Day 38 (window review) · Tools allowed: Days 1 to 38 (fixed-size sliding window, Day 5).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ minutes ≤ n ≤ 2·10^4; 0 ≤ customers[i] ≤ 1000; grumpy[i] is 0 or 1 [Likely].
- Recomputing each window is O(n · minutes) = 4·10^8 worst case: too slow. A sliding window is O(n) [Certain].

**Common wrong turn here:** maximising the window's total customers instead of only the grumpy-minute customers it rescues.

## 2. Contract
- **Input:** `customers`, `grumpy`, `minutes`.
- **Output:** the most satisfied customers when the owner can stay not grumpy for one block of `minutes` consecutive minutes [Certain].
- **Edge cases the output must handle:**
  - minutes == n;
  - never grumpy (the technique adds nothing);
  - always grumpy.

**Common wrong turn here:** adding the window's non-grumpy customers twice.

## 3. Brute force
For each window start, compute base satisfaction plus the grumpy customers inside the window. Time O(n · minutes), space O(1) [Certain].

**Common wrong turn here:** recomputing the base every time.

## 4. Target complexity
O(n) time, O(1) space [Certain].

**Common wrong turn here:** prefix sums, fine but more than needed.

## 5. Redundancy
> Recomputing each window's rescued customers repeats almost all the additions, though consecutive windows differ by one minute entering and one leaving, so a running sum updates in O(1).

**Common wrong turn here:** "sums repeat" without the fixed-size window.

## 6. Tool and invariant
> Answer = (customers at non-grumpy minutes) + the maximum, over windows of length minutes, of Σ customers[i]·grumpy[i] inside the window, kept as a running window sum.

**Common wrong turn here:** subtracting the leaving minute before the window is full.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `base = Σ customers[i]` where grumpy[i] == 0.
2. Slide a window of length minutes over `customers[i]·grumpy[i]`, tracking the best sum.
3. Return `base + best`.

| Input | Expected | What it catches |
|---|---|---|
| `customers = [1, 0, 1, 2, 1, 1, 7, 5], grumpy = [0, 1, 0, 1, 0, 1, 0, 1], minutes = 3` | `16` | the ordinary case |
| `customers = [1], grumpy = [0], minutes = 1` | `1` | one minute |
| `customers = [4, 10, 10], grumpy = [1, 1, 0], minutes = 2` | `24` | window at the start |
| `customers = [2, 6, 6, 9], grumpy = [0, 0, 1, 1], minutes = 1` | `17` | window at the end |
| `customers = [5, 8], grumpy = [1, 1], minutes = 2` | `13` | always grumpy, whole array |

**Common wrong turn here:** no test where the window must cover the end.

## If you got stuck
- **At step 3:** a comprehension gap. In the first test, where should the 3-minute window go?
- **At step 5:** the real algorithmic difficulty here is small: a fixed-size window over the rescued customers.
- **At step 7:** an implementation problem. Count base customers once; slide only over grumpy minutes.
