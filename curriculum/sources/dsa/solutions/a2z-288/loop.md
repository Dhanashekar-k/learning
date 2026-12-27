# Frog Jump: model 7-step loop

[Geek Jump (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/geek-jump/1) · Day 29, optional · Tools allowed: Days 1 to 29 (recursion with memoisation and 1-D DP, Day 29)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: start on stone 0, jump to i + 1 or i + 2, paying |height[i] − height[j]|; return the least total cost to reach the last stone; signature `minCost(self, height)` [Unclear].

## 1. Constraints
- 1 ≤ n ≤ 10^5 [Unclear].
- O(n) DP [Certain].

**Common wrong turn here:** greedily jumping to the closer height (a locally cheap jump can force an expensive one).

## 2. Contract
- **Input:** `height`.
- **Output:** the least cost [Certain].
- **Edge cases the output must handle:**
  - one stone (0);
  - two stones;
  - greedy trap.

**Common wrong turn here:** allowing backward jumps.

## 3. Brute force
Recursion over the last jump: f(i) = min(f(i − 1) + |h_i − h_{i−1}|, f(i − 2) + |h_i − h_{i−2}|). Time O(φ^n), space O(n) [Certain].

**Common wrong turn here:** missing the i − 2 option at i = 1.

## 4. Target complexity
O(n) time, O(1) space [Certain].

**Common wrong turn here:** nothing faster: every stone is read.

## 5. Redundancy
> The recursion solves f(i) for the same i many times, though f(i) depends only on f(i − 1) and f(i − 2), so two rolling values suffice.

**Common wrong turn here:** not naming the two-term dependency.

## 6. Tool and invariant
> After processing stone i, a = f(i − 1) and b = f(i) are the least costs to reach those stones.

**Common wrong turn here:** updating a before computing the new b.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. a = f(0) = 0, b = f(1).
2. For i ≥ 2: new = min(b + |h_i − h_{i−1}|, a + |h_i − h_{i−2}|).
3. Return b (or 0 for one stone).

| Input | Expected | What it catches |
|---|---|---|
| `height = [20, 30, 40, 20]` | `20` | the ordinary case |
| `height = [30, 20, 50, 10, 40]` | `30` | greedy trap |
| `height = [10]` | `0` | one stone |
| `height = [10, 20]` | `10` | two stones |

**Common wrong turn here:** no one-stone test.

## If you got stuck
- **At step 3:** a comprehension gap. Compute f for each stone of the second test.
- **At step 5:** the real algorithmic difficulty. What does f(i) depend on?
- **At step 7:** an implementation problem. Keep two rolling values.
