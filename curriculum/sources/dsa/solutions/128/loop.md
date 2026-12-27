# 128. Longest Consecutive Sequence: model 7-step loop

[LeetCode 128](https://leetcode.com/problems/longest-consecutive-sequence/) · Day 3, core · Tools allowed: Days 1 to 3 (hash sets and maps; sorting is known but the problem asks for O(n)).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n between 0 and 10^5; values up to 10^9 in absolute value; the statement asks for an O(n) algorithm [Likely].
- The value range is too wide for an array indexed by value, so membership must come from hashing [Certain].

**Common wrong turn here:** sorting (O(n log n)) and calling it done, which ignores the stated requirement even though it would pass the time limit.

## 2. Contract
- **Input:** an unsorted list `nums`.
- **Output:** the length of the longest run of consecutive integers (x, x + 1, ..., x + m − 1) all present in `nums`, in any positions [Certain].
- **Edge cases the output must handle:**
  - empty input: 0;
  - duplicates (`[1, 2, 0, 1]` has run 0, 1, 2 of length 3);
  - negative numbers and runs crossing zero;
  - a single element: 1.

**Common wrong turn here:** looking for consecutive positions in the array (a subarray) instead of consecutive values anywhere.

## 3. Brute force
Put the values in a set; for each value `x`, count upward `x + 1, x + 2, ...` while present, and keep the longest. Time O(n^2) on input such as n, n − 1, ..., 1, where each element walks the rest of its run; space O(n) [Certain].

**Common wrong turn here:** using `x + 1 in nums` on the list, which makes each lookup O(n) and the brute force O(n^3).

## 4. Target complexity
O(n) on average [Certain].

**Common wrong turn here:** believing a nested `while` inside a `for` must be quadratic; it is linear if each element is walked over only once in total.

## 5. Redundancy
> The brute force walks the same run again from every member of it, though only the run's smallest element needs to start a walk.

**Common wrong turn here:** naming "duplicates" as the waste; removing duplicates does not fix walking a run from each of its members.

## 6. Tool and invariant
> A set of the values, and a walk started only from values `x` with `x − 1` absent; each run is then walked exactly once, from its start, so the total walking is O(n).

**Common wrong turn here:** iterating over `nums` instead of over the set, so a duplicated run start launches the same walk twice (correct, but quadratic on inputs like `[1, 1, 1, ..., 2, 3, ..., m]`).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `s = set(nums)`, `best = 0`.
2. For each `x` in `s`: if `x - 1` is in `s`, skip it (not a run start).
3. Otherwise walk `y = x` upward while `y + 1` is in `s`; record `y - x + 1`.
4. Return `best` (0 for empty input).

| Input | Expected | What it catches |
|---|---|---|
| `nums = [100, 4, 200, 1, 3, 2]` | `4` | the ordinary case |
| `nums = []` | `0` | empty input |
| `nums = [0, 3, 7, 2, 5, 8, 4, 6, 0, 1]` | `9` | a long run with a duplicate |
| `nums = [1, 2, 0, 1]` | `3` | duplicates must not break the run |
| `nums = [-1, -3, -2, 5]` | `3` | negative values |
| `nums = [9]` | `1` | a single element |

**Common wrong turn here:** returning 1 for empty input because `best` starts at 1.

## If you got stuck
- **At step 3:** a comprehension gap. Sort the first example by hand and see the run 1, 2, 3, 4; that is what is being measured, wherever its elements sit.
- **At step 5:** the real algorithmic difficulty. The lesson's derive question: on n, n − 1, ..., 1, which walks repeat work? All but one. Starting walks only at run starts removes the repeats.
- **At step 7:** an implementation problem. Iterate over the set, test `x - 1` before walking, and handle the empty list.
