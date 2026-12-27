# Job sequencing Problem: model 7-step loop

[Job Sequencing Problem (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/job-sequencing-problem-1587115620/1) · Day 32, optional · Tools allowed: Days 1 to 32 (greedy with an exchange argument, Day 32); Approach 2 uses a heap (Day 18)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: each job takes one unit of time and earns its profit if finished by its deadline; return [number of jobs done, maximum profit]; signature `jobSequencing(self, deadline, profit)` [Unclear].

## 1. Constraints
- 1 ≤ n ≤ 10^5, deadlines up to n, profits positive [Unclear].
- O(n log n) [Certain].

**Common wrong turn here:** scheduling by earliest deadline only (drops high-profit jobs).

## 2. Contract
- **Input:** `deadline`, `profit`.
- **Output:** [count, profit] of a maximum-profit feasible set [Certain].
- **Edge cases the output must handle:**
  - all deadlines 1 (one job);
  - every job fits;
  - a high-profit job with a late deadline.

**Common wrong turn here:** putting a job in the earliest free slot (blocks later jobs with earlier deadlines).

## 3. Brute force
Try every subset; a subset is feasible when, sorted by deadline, the k-th job has deadline ≥ k. Time O(2^n · n log n), space O(n) [Certain].

**Common wrong turn here:** checking only the total count against the largest deadline.

## 4. Target complexity
O(n log n) [Certain].

**Common wrong turn here:** nothing faster with comparison sorting.

## 5. Redundancy
> Subsets are tried blindly, though feasible sets form a matroid, so taking jobs by decreasing profit whenever the set stays feasible is optimal; feasibility is kept by placing each job in the latest free slot before its deadline.

**Common wrong turn here:** not naming the latest-free-slot rule.

## 6. Tool and invariant
> Slots 1..D; a job goes into the latest free slot ≤ its deadline; find(d) returns that slot via union-find over slots, with 0 meaning none.

**Common wrong turn here:** filling the earliest free slot.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Sort jobs by profit descending.
2. For each: s = find(deadline); if s > 0, take it and union s into s − 1.
3. Return [count, total].

| Input | Expected | What it catches |
|---|---|---|
| `deadline = [4, 1, 1, 1], profit = [20, 10, 40, 30]` | `[2, 60]` | the ordinary case |
| `deadline = [2, 1, 2, 1, 1], profit = [100, 19, 27, 25, 15]` | `[2, 127]` | deadline clash |
| `deadline = [1], profit = [5]` | `[1, 5]` | one job |
| `deadline = [3, 3, 3], profit = [1, 2, 3]` | `[3, 6]` | every job fits |

**Common wrong turn here:** no every-job-fits test.

## If you got stuck
- **At step 3:** a comprehension gap. Schedule the second test by hand.
- **At step 5:** the real algorithmic difficulty. Where should a job go so it blocks the fewest others?
- **At step 7:** an implementation problem. Use the latest free slot.
