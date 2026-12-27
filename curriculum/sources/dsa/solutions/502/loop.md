# 502. IPO: model 7-step loop

[LeetCode 502](https://leetcode.com/problems/ipo/) · Day 38 · Tools allowed: Days 1 to 38 (sorted unlocks with a max-heap, Days 18 and 38).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ k ≤ 10^5; 0 ≤ w ≤ 10^9; up to 10^5 projects; profits and capitals up to 10^4 and 10^9 [Likely].
- Rescanning all projects each round is O(k·n) = 10^10: too slow. Sorting plus a heap is O((n + k) log n) [Certain].

**Common wrong turn here:** picking the project with the best profit-to-capital ratio.

## 2. Contract
- **Input:** k, w, `profits`, `capital`.
- **Output:** the final capital after doing at most k distinct projects, each requiring current capital ≥ its capital and adding its profit (capital is not spent) [Certain].
- **Edge cases the output must handle:**
  - no affordable project (stop early);
  - k larger than the number of projects;
  - a profitable project unlocking a bigger one.

**Common wrong turn here:** subtracting the capital requirement from w.

## 3. Brute force
Each round, scan all unused projects with capital ≤ w and take the largest profit. Time O(k·n), space O(n) [Certain].

**Common wrong turn here:** reusing a project.

## 4. Target complexity
O((n + k) log n) [Certain].

**Common wrong turn here:** re-sorting affordable projects every round.

## 5. Redundancy
> Rescanning all projects each round repeats checks, though capital only grows, so projects become affordable in order of their capital requirement and never stop being affordable; a max-heap of unlocked profits gives each round's choice.

**Common wrong turn here:** "scans repeat" without noting that affordability is monotone.

## 6. Tool and invariant
> Sort projects by capital; each round push every newly affordable profit into a max-heap, then take the largest; stop when the heap is empty.

**Common wrong turn here:** pushing only one newly affordable project per round.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Sort (capital, profit); pointer p; max-heap.
2. k times: push all with capital ≤ w; if the heap is empty, stop; else add the top profit to w.
3. Return w.

| Input | Expected | What it catches |
|---|---|---|
| `k = 2, w = 0, profits = [1, 2, 3], capital = [0, 1, 1]` | `4` | the ordinary case |
| `k = 3, w = 0, profits = [1, 2, 3], capital = [0, 1, 2]` | `6` | each project unlocks the next |
| `k = 1, w = 0, profits = [1], capital = [1]` | `0` | nothing affordable |
| `k = 10, w = 5, profits = [1, 2], capital = [0, 0]` | `8` | k exceeds the projects |
| `k = 1, w = 2, profits = [5, 3], capital = [3, 2]` | `5` | best profit not yet affordable |

**Common wrong turn here:** no test where nothing is affordable.

## If you got stuck
- **At step 3:** a comprehension gap. Simulate the second test round by round.
- **At step 5:** the real algorithmic difficulty here is small: affordability only grows.
- **At step 7:** an implementation problem. Stop when the heap is empty.
