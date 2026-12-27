# 1. Two Sum: model 7-step loop

[LeetCode 1](https://leetcode.com/problems/two-sum/) · Day 1, drill · Tools allowed: what Day 1 teaches (the solving loop and Python's `dict` and `set` from the Python fluency course, Part 3). The hash-map patterns get their full lesson on Day 3.

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n is between 2 and 10^4; values and target are up to about 10^9 in absolute value; exactly one valid pair exists [Likely].
- n^2 = 10^8 pair checks is too slow in Python (roughly 10^7 simple steps per second), so the constraints rule out the obvious nested loop as the final answer [Likely].
- Values can be negative and repeated, so "smaller than the target" pruning and "values are distinct" shortcuts are not available [Certain].

**Common wrong turn here:** assuming the input is sorted because the examples look sorted, then reaching for two pointers on the original indices.

## 2. Contract
- **Input:** a list of integers `nums` and an integer `target`.
- **Output:** the two indices `[i, j]`, `i != j`, with `nums[i] + nums[j] == target`; any order [Certain].
- **Edge cases the output must handle:**
  - the two numbers are equal (`[3, 3]`, target 6): two different indices with the same value;
  - one value is exactly half the target but appears once (`[3, 2, 4]`, target 6): it must not pair with itself;
  - negatives and zero (`[-3, 4, 3, 90]`, target 0);
  - the pair is the last two elements, so nothing can stop early.

**Common wrong turn here:** returning the two values instead of their indices, or returning indices after sorting (which no longer point into the original list).

## 3. Brute force
Try every pair `i < j` and return the first whose sum is the target. Time O(n^2), space O(1) [Certain].

**Common wrong turn here:** looping `j` from 0 instead of `i + 1`, which lets an element pair with itself.

## 4. Target complexity
O(n) time, one pass with O(1) work per element; O(n log n) would also fit [Certain].

**Common wrong turn here:** aiming for O(1) extra space and forcing a sort, which loses the original indices unless you sort index pairs.

## 5. Redundancy
> The brute force rescans every earlier element to ask whether `target - x` is there, for every new element `x`.

**Common wrong turn here:** naming the waste as "checking pairs twice" (that only halves the work) instead of "searching for the complement by scanning".

## 6. Tool and invariant
> A dict from value to index of the elements before the current position: when you reach `x` at index `i`, every earlier value is in the dict, so `target - x` is found in O(1) average time if a partner exists.

**Common wrong turn here:** inserting `x` before looking up its complement, so `[3, 2, 4]` with target 6 returns `[0, 0]`.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Start with an empty dict `seen` (value to index).
2. For each index `i` and value `x`: compute `need = target - x`; if `need` is in `seen`, return `[seen[need], i]`.
3. Only then record `seen[x] = i` (look up first, insert second, so `x` cannot pair with itself).
4. The problem guarantees a pair, so the loop always returns; an empty return after the loop is only a guard.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [3, 3], target = 6` | `[0, 1]` | equal values at two indices |
| `nums = [3, 2, 4], target = 6` | `[1, 2]` | inserting before the lookup (would give `[0, 0]`) |
| `nums = [-3, 4, 3, 90], target = 0` | `[0, 2]` | negatives and a zero target |
| `nums = [1, 5, 9, 2, 7], target = 9` | `[3, 4]` | answer at the very end; `5 + 4` is not there |
| `nums = [1000000000, -1000000000], target = 0` | `[0, 1]` | extreme values (no overflow in Python, but check your reasoning) |

**Common wrong turn here:** testing only the examples from the page, which never include a value equal to half the target that appears once.

## If you got stuck
- **At step 3:** a comprehension gap. Write the contract with two examples, including `[3, 3]`, before thinking about speed.
- **At step 5:** the real algorithmic difficulty. Ask "what question does the inner loop answer?" It answers "have I seen `target - x`?", and a membership question is what a hash map answers in O(1).
- **At step 7:** an implementation problem. Almost always the order of lookup and insert; say the invariant ("the dict holds only earlier elements") before you type the loop body.
