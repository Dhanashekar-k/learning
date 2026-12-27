# 787. Cheapest Flights Within K Stops: model 7-step loop

[LeetCode 787](https://leetcode.com/problems/cheapest-flights-within-k-stops/) · Day 25, core · Tools allowed: Days 1 to 25 (Bellman-Ford with a round limit, Day 25).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n up to 100 cities, up to n(n − 1)/2 flights with prices up to 10^4; `0 ≤ k < n` [Likely].
- Bellman-Ford limited to k + 1 rounds is O(k·E) ≈ 5·10^5; plain Dijkstra ignores the stop limit [Certain].

**Common wrong turn here:** plain Dijkstra on price, which can settle a city via a cheap route with too many stops.

## 2. Contract
- **Input:** n, `flights` (`[from, to, price]`), `src`, `dst`, k.
- **Output:** the cheapest price from src to dst using at most k intermediate stops (at most k + 1 flights), or −1 [Certain].
- **Edge cases the output must handle:**
  - k = 0 (direct flight only);
  - the cheapest route has too many stops;
  - no route at all.

**Common wrong turn here:** counting cities instead of stops (off by one: k stops means k + 1 flights).

## 3. Brute force
DFS over all routes from src with at most k + 1 flights, tracking the cheapest arrival at dst. Exponential in k, space O(k) [Certain].

**Common wrong turn here:** forbidding revisits, which is unnecessary (prices are positive, so cycles never help) but harmless.

## 4. Target complexity
O(k · E) [Certain].

**Common wrong turn here:** Floyd–Warshall, which has no notion of stops.

## 5. Redundancy
> The DFS explores the same (city, flights used) situations along many routes, though the cheapest price to reach each city with at most i flights depends only on the cheapest prices with at most i − 1 flights.

**Common wrong turn here:** "routes repeat" without indexing the state by the number of flights.

## 6. Tool and invariant
> Bellman-Ford for k + 1 rounds where each round relaxes every flight from a copy of the previous round's prices; after round i, `price[v]` is the cheapest cost to reach v with at most i flights.

**Common wrong turn here:** relaxing in place within a round, which lets one round chain several flights.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `price = [inf] * n`; `price[src] = 0`.
2. Repeat k + 1 times: `nxt = price[:]`; for each `u, v, w`: `nxt[v] = min(nxt[v], price[u] + w)`; `price = nxt`.
3. Return `price[dst]` or −1.

| Input | Expected | What it catches |
|---|---|---|
| `n = 4, flights = [[0, 1, 100], [1, 2, 100], [2, 0, 100], [1, 3, 600], [2, 3, 200]], src = 0, dst = 3, k = 1` | `700` | the cheapest route needs too many stops |
| `n = 3, flights = [[0, 1, 100], [1, 2, 100], [0, 2, 500]], src = 0, dst = 2, k = 1` | `200` | one stop allowed |
| `n = 3, flights = [[0, 1, 100], [1, 2, 100], [0, 2, 500]], src = 0, dst = 2, k = 0` | `500` | direct only |
| `n = 2, flights = [], src = 0, dst = 1, k = 1` | `-1` | no flights |
| `n = 3, flights = [[0, 1, 1], [1, 2, 1]], src = 0, dst = 2, k = 0` | `-1` | the only route has a stop |

**Common wrong turn here:** no test where the cheapest route violates the stop limit.

## If you got stuck
- **At step 3:** a comprehension gap. List the routes in the first test with their stops.
- **At step 5:** the real algorithmic difficulty. Add the number of flights to the state; Bellman-Ford rounds are exactly that.
- **At step 7:** an implementation problem. Relax from the previous round's copy.
