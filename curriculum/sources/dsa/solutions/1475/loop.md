# 1475. Final Prices With a Special Discount in a Shop: model 7-step loop

[LeetCode 1475](https://leetcode.com/problems/final-prices-with-a-special-discount-in-a-shop/) · Day 9, optional · Tools allowed: Days 1 to 9 (monotonic stack and deque, Day 9)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 500; prices 1 to 1000 [Likely].
- O(n^2) is fine at this size; a monotonic stack makes it O(n) [Certain].

**Common wrong turn here:** using the next smaller price strictly (the discount uses the next price ≤ the current one).

## 2. Contract
- **Input:** `prices`.
- **Output:** prices[i] minus the first later price ≤ prices[i], or prices[i] if none [Certain].
- **Edge cases the output must handle:**
  - equal later price (counts);
  - no later smaller price;
  - strictly increasing prices (no discounts).

**Common wrong turn here:** using any later smaller price instead of the first.

## 3. Brute force
For each i, scan right for the first price ≤ prices[i]. Time O(n^2), space O(n) [Certain].

**Common wrong turn here:** using < instead of ≤.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** sorting.

## 5. Redundancy
> Each item rescans the prices to its right, though when a price arrives it is the discount for every earlier, still-undiscounted item whose price is ≥ it, which a monotonic stack holds.

**Common wrong turn here:** not naming the stack of waiting items.

## 6. Tool and invariant
> The stack holds indices still waiting for a discount, with non-decreasing prices from bottom to top; a new price pops every top with price ≥ it and gives each its discount.

**Common wrong turn here:** popping only one index per new price.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. ans = prices copy; stack = [].
2. For each j: while top price ≥ prices[j], pop i and set ans[i] −= prices[j]; push j.
3. Return ans.

| Input | Expected | What it catches |
|---|---|---|
| `prices = [8, 4, 6, 2, 3]` | `[4, 2, 4, 2, 3]` | the ordinary case |
| `prices = [1, 2, 3, 4, 5]` | `[1, 2, 3, 4, 5]` | no discounts |
| `prices = [10, 1, 1, 6]` | `[9, 0, 1, 6]` | equal price counts |
| `prices = [5]` | `[5]` | one item |

**Common wrong turn here:** no equal-price test.

## If you got stuck
- **At step 3:** a comprehension gap. Find each discount in the first test.
- **At step 5:** the real algorithmic difficulty. When a price arrives, whose discount is it?
- **At step 7:** an implementation problem. Pop with ≥.
