# 930. Binary Subarrays With Sum: model 7-step loop

[LeetCode 930](https://leetcode.com/problems/binary-subarrays-with-sum/) · Test 1 cold set (unlabelled) · Best tool: prefix sums with a count map, taught on Day 6 (the "at most" window trick from Day 5 also works).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n up to 3·10^4; every value is 0 or 1; 0 ≤ goal ≤ n [Likely].
- O(n^2) = 4.5·10^8 additions is too slow in Python; O(n) fits [Certain].
- Zeros make "exactly goal" non-monotone for a plain window: extending by a zero keeps the sum the same [Certain].

**Common wrong turn here:** running a single shrinking window for "sum exactly goal", which undercounts because of zeros.

## 2. Contract
- **Input:** a list `nums` of 0s and 1s and an integer `goal`.
- **Output:** the number of non-empty contiguous subarrays with sum exactly `goal` [Certain].
- **Edge cases the output must handle:**
  - goal = 0: count subarrays made only of zeros;
  - goal larger than the number of ones: 0;
  - runs of zeros around the ones (each extends the count);
  - a single element.

**Common wrong turn here:** counting the empty subarray when goal = 0.

## 3. Brute force
For each start, extend to the right with a running sum and count matches. Time O(n^2), space O(1) [Certain].

**Common wrong turn here:** breaking when the sum reaches goal, which misses extensions by zeros.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** thinking zeros force O(n^2) because the answer can be Θ(n^2); count, do not list.

## 5. Redundancy
> For each end the brute force recomputes the sums of all its starts, though each is the current prefix sum minus an earlier one, so it only needs how many earlier prefixes equal the current prefix minus goal.

**Common wrong turn here:** saying "running sums fix it"; a running sum still visits every start.

## 6. Tool and invariant
> A count of prefix sums seen so far, starting with the empty prefix (`{0: 1}`); at each position, `count[prefix − goal]` is the number of subarrays ending there with sum goal, and the current prefix is added only after the lookup.

**Common wrong turn here:** adding the current prefix before the lookup, which counts an empty subarray when goal = 0.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `count = {0: 1}`, `prefix = 0`, `total = 0`.
2. For each `x`: `prefix += x`; `total += count.get(prefix − goal, 0)`; `count[prefix] += 1`.
3. Return `total`.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 0, 1, 0, 1], goal = 2` | `4` | the ordinary case |
| `nums = [0, 0, 0, 0, 0], goal = 0` | `15` | goal 0, all zeros: n(n + 1)/2 |
| `nums = [1], goal = 1` | `1` | a single element |
| `nums = [1], goal = 0` | `0` | the empty subarray must not count |
| `nums = [0, 1, 0], goal = 1` | `4` | zeros on both sides of a one |
| `nums = [1, 1, 1], goal = 4` | `0` | goal above the number of ones |

**Common wrong turn here:** testing only goal ≥ 1, which never exercises the empty-subarray bug.

## If you got stuck
- **At step 3:** a comprehension gap. List the four subarrays of the first example with sum 2 by index.
- **At step 5:** the real algorithmic difficulty. This is Subarray Sum Equals K (Day 6) restricted to 0/1 values; recognising that is the step.
- **At step 7:** an implementation problem. `{0: 1}` first, look up before inserting.
