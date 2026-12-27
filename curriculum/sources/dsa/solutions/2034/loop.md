# 2034. Stock Price Fluctuation: model 7-step loop

[LeetCode 2034](https://leetcode.com/problems/stock-price-fluctuation/) · Day 45 · Tools allowed: Days 1 to 45 (heaps with lazy deletion, Days 18 and 38; design, Day 45).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 10^5 calls; timestamps and prices up to 10^9; updates can correct an earlier timestamp's price; queries come after at least one update [Likely].
- Scanning all prices per query is O(n), up to 10^10 total: too slow. Lazy heaps give O(log n) amortised [Certain].

**Common wrong turn here:** keeping only the running max and min, which become wrong after a correction.

## 2. Contract
- **Input:** `StockPrice()`, then `update(timestamp, price)`, `current()`, `maximum()`, `minimum()`.
- **Output:** `current` is the price at the latest timestamp; `maximum` and `minimum` are over the latest price of every timestamp [Certain].
- **Edge cases the output must handle:**
  - correcting the current timestamp;
  - correcting the timestamp that held the maximum;
  - updates arriving out of order.

**Common wrong turn here:** treating "latest" as the most recent call rather than the largest timestamp.

## 3. Brute force
A dict timestamp → price; max and min scan all values. Time O(1) per update, O(n) per max/min, space O(n) [Certain].

**Common wrong turn here:** using the last update for `current`.

## 4. Target complexity
O(log n) amortised per call [Certain].

**Common wrong turn here:** deleting from the middle of a heap.

## 5. Redundancy
> Scanning all prices for each query repeats work, though a max-heap and a min-heap of (price, timestamp) answer queries at their tops, and outdated entries can be discarded lazily when they reach the top by checking them against the dict.

**Common wrong turn here:** "scans repeat" without lazy validation.

## 6. Tool and invariant
> Every current (timestamp, price) pair has an entry in both heaps; extra stale entries may exist; a top is valid exactly when `prices[timestamp] == price`, otherwise pop it.

**Common wrong turn here:** validating by price alone, which fails when two timestamps share a price.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `prices` dict, `latest`, `maxh`, `minh`.
2. update: set the dict, push to both heaps, update latest.
3. maximum/minimum: pop invalid tops, return the top's price.

| Input | Expected | What it catches |
|---|---|---|
| `ops = ["StockPrice", "update", "update", "current", "maximum", "update", "maximum", "update", "minimum"], args = [[], [1, 10], [2, 5], [], [], [1, 3], [], [4, 2], []]` | `[None, None, None, 5, 10, None, 5, None, 2]` | the ordinary case |
| `ops = ["StockPrice", "update", "maximum", "minimum", "current"], args = [[], [5, 7], [], [], []]` | `[None, None, 7, 7, 7]` | one price |
| `ops = ["StockPrice", "update", "update", "current"], args = [[], [3, 4], [1, 9], []]` | `[None, None, None, 4]` | out-of-order timestamps |
| `ops = ["StockPrice", "update", "update", "update", "maximum"], args = [[], [1, 6], [2, 6], [1, 1], []]` | `[None, None, None, None, 6]` | equal prices at two timestamps |
| `ops = ["StockPrice", "update", "update", "minimum"], args = [[], [1, 2], [1, 8], []]` | `[None, None, None, 8]` | correction removes the minimum |

**Common wrong turn here:** no test where two timestamps share a price.

## If you got stuck
- **At step 3:** a comprehension gap. Track the dict through the first test.
- **At step 5:** the real algorithmic difficulty. Keep stale entries and discard them only at the top.
- **At step 7:** an implementation problem. Validate by (timestamp, price), not price alone.
