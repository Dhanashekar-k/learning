# 901. Online Stock Span: model 7-step loop

[LeetCode 901](https://leetcode.com/problems/online-stock-span/) · Day 9, core · Tools allowed: Days 1 to 9 (monotonic stack).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 10^4 calls to `next`; prices between 1 and 10^5 [Likely].
- Scanning back through all previous prices is O(n) per call, O(n^2) = 10^8 overall on a rising sequence: too slow in Python [Certain].
- Prices arrive one at a time, so the method must be online [Certain].

**Common wrong turn here:** reading all prices first; the class receives them one call at a time.

## 2. Contract
- **Input:** a class `StockSpanner` with `next(price)`.
- **Output:** each call returns the number of consecutive days ending today (today included) whose price was at most today's price [Certain].
- **Edge cases the output must handle:**
  - equal prices count toward the span;
  - a falling sequence (every span 1);
  - a rising sequence (span grows by one each day);
  - the first call (span 1).

**Common wrong turn here:** counting only strictly smaller prices.

## 3. Brute force
Store all prices; each call walks back while prices are at most today's. Time O(n) per call, space O(n) [Certain].

**Common wrong turn here:** walking back over the whole history instead of stopping at the first higher price.

## 4. Target complexity
O(1) amortised per call [Certain].

**Common wrong turn here:** a sorted structure with binary search; "consecutive" is about time order, not value order.

## 5. Redundancy
> The brute force walks back over the same days again on every call, though days covered by an earlier day's span never need to be walked over again, because that day stands in for all of them.

**Common wrong turn here:** "it stores every price"; storage is not the issue, rewalking is.

## 6. Tool and invariant
> A stack of (price, span) pairs with strictly decreasing prices: each entry represents its own day plus the span it absorbed, so a new price pops every entry with price at most its own and adds their spans to its own.

**Common wrong turn here:** popping only strictly smaller prices, which leaves equal prices that should have been absorbed.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `st = []`.
2. `next(p)`: `span = 1`; while the stack is non-empty and its top price is at most `p`, add the top's span to `span` and pop it.
3. Push `(p, span)`; return `span`.

| Input | Expected | What it catches |
|---|---|---|
| `ops = ["StockSpanner", "next", "next", "next", "next", "next", "next", "next"], args = [[], [100], [80], [60], [70], [60], [75], [85]]` | `[None, 1, 1, 1, 2, 1, 4, 6]` | the ordinary case |
| `ops = ["StockSpanner", "next", "next", "next"], args = [[], [10], [10], [10]]` | `[None, 1, 2, 3]` | equal prices count |
| `ops = ["StockSpanner", "next"], args = [[], [5]]` | `[None, 1]` | the first call |
| `ops = ["StockSpanner", "next", "next", "next"], args = [[], [3], [2], [1]]` | `[None, 1, 1, 1]` | falling prices |
| `ops = ["StockSpanner", "next", "next", "next", "next"], args = [[], [1], [2], [3], [4]]` | `[None, 1, 2, 3, 4]` | rising prices |

**Common wrong turn here:** returning the number of pops instead of the summed spans.

## If you got stuck
- **At step 3:** a comprehension gap. Compute the spans of the first example by hand, counting back day by day.
- **At step 5:** the real algorithmic difficulty. When today's price beats yesterday's, it also beats everything yesterday's span covered; store that span so it can be absorbed in one step.
- **At step 7:** an implementation problem. Use `<=` when popping and add spans, not counts.
