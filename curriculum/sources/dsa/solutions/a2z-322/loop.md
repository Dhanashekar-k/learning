# Rod cutting problem: model 7-step loop

[Rod Cutting (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/rod-cutting0840/1) · Day 31, optional · Tools allowed: Days 1 to 31 (grid DP and knapsack, Day 31)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: price[i] is the price of a piece of length i + 1; the rod has length n = len(price); signature `cutRod(self, price)` [Unclear].

## 1. Constraints
- 1 ≤ n ≤ 1000 [Unclear].
- O(n²) = 10^6 [Certain].

**Common wrong turn here:** always cutting the best price-per-length piece.

## 2. Contract
- **Input:** `price`.
- **Output:** the maximum total price over all ways to cut the rod [Certain].
- **Edge cases the output must handle:**
  - no cut is best;
  - all unit pieces are best;
  - length 1.

**Common wrong turn here:** forgetting the option of not cutting.

## 3. Brute force
Recursion over the first piece's length. Time O(2^(n−1)), space O(n) [Certain].

**Common wrong turn here:** cutting a piece longer than the remaining rod.

## 4. Target complexity
O(n²) [Certain].

**Common wrong turn here:** nothing much faster for arbitrary prices.

## 5. Redundancy
> The recursion solves the same remaining length many times, though the best price for length L depends only on L.

**Common wrong turn here:** not naming best price per length.

## 6. Tool and invariant
> best[L] = maximum price for a rod of length L = max over first piece k of price[k − 1] + best[L − k].

**Common wrong turn here:** indexing price by length instead of length − 1.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. best[0] = 0.
2. For L in 1..n: best[L] = max over k ≤ L.
3. Return best[n].

| Input | Expected | What it catches |
|---|---|---|
| `price = [1, 5, 8, 9, 10, 17, 17, 20]` | `22` | the ordinary case |
| `price = [3, 5, 8, 9, 10, 17, 17, 20]` | `24` | unit pieces best |
| `price = [3]` | `3` | length 1 |
| `price = [1, 10]` | `10` | no cut best |

**Common wrong turn here:** no no-cut test.

## If you got stuck
- **At step 3:** a comprehension gap. Try all cuts of length 4 for the first test.
- **At step 5:** the real algorithmic difficulty. What does the rest of the rod depend on?
- **At step 7:** an implementation problem. Index price by length − 1.
