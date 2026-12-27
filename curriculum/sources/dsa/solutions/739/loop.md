# 739. Daily Temperatures: model 7-step loop

[LeetCode 739](https://leetcode.com/problems/daily-temperatures/) · Day 9, core · Tools allowed: Days 1 to 9 (monotonic stack).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n up to 10^5; temperatures between 30 and 100 [Likely].
- Scanning right from every day is O(n^2) = 10^10 on a decreasing run: too slow; O(n) fits [Certain].
- Only 71 distinct temperatures, which allows a per-value table too [Certain].

**Common wrong turn here:** assuming random data and calling the right-scan "usually fast"; a falling sequence is the worst case.

## 2. Contract
- **Input:** a list `temperatures`.
- **Output:** `answer[i]` = days until a strictly warmer day after i, or 0 if none [Certain].
- **Edge cases the output must handle:**
  - equal temperatures are not warmer;
  - strictly decreasing input (all 0 except none);
  - the last day (always 0);
  - a warm day far to the right after many colder ones.

**Common wrong turn here:** using `>=`, which treats an equal day as warmer.

## 3. Brute force
For each day, scan to the right for the first warmer day. Time O(n^2), space O(1) beyond the output [Certain].

**Common wrong turn here:** storing the warmer temperature instead of the distance.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** sorting by temperature, which loses the "first to the right" order.

## 5. Redundancy
> The brute force rescans the same colder days again for every earlier day, though once a day finds its warmer day it never needs to be looked at again.

**Common wrong turn here:** "the scans are long"; the point is that each day is resolved once.

## 6. Tool and invariant
> A stack of indices of days still waiting for a warmer day, with temperatures non-increasing from bottom to top; a new day pops and answers every waiting day colder than it, then waits itself.

**Common wrong turn here:** pushing temperatures instead of indices, so the distance cannot be computed.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `ans = [0] * n`, `st = []`.
2. For each i: while the stack is non-empty and `temperatures[st[-1]] < temperatures[i]`: `j = st.pop()`, `ans[j] = i − j`.
3. Push i. Days left on the stack keep 0.

| Input | Expected | What it catches |
|---|---|---|
| `temperatures = [73, 74, 75, 71, 69, 72, 76, 73]` | `[1, 1, 4, 2, 1, 1, 0, 0]` | the ordinary case |
| `temperatures = [30, 40, 50, 60]` | `[1, 1, 1, 0]` | increasing |
| `temperatures = [50]` | `[0]` | a single day |
| `temperatures = [70, 70, 70]` | `[0, 0, 0]` | equal is not warmer |
| `temperatures = [90, 80, 70, 100]` | `[3, 2, 1, 0]` | one warm day answers many |

**Common wrong turn here:** popping with `<=`, which answers a day with an equal temperature.

## If you got stuck
- **At step 3:** a comprehension gap. Fill in the answer for the first example by hand, right to left.
- **At step 5:** the real algorithmic difficulty. Days waiting for an answer form a falling sequence; a new day can answer only from the top of it. That is the monotonic stack.
- **At step 7:** an implementation problem. Indices on the stack, strict `<`, push after popping.
