# 283. Move Zeroes: model 7-step loop

[LeetCode 283](https://leetcode.com/problems/move-zeroes/) · Day 4, core · Tools allowed: Days 1 to 4 (two pointers: read and write in the same direction).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n up to 10^4; 32-bit integers; must be done in place, ideally with few operations [Likely].
- n^2 = 10^8 element moves is too slow in Python; the in-place rule forbids building a new list as the answer [Certain].

**Common wrong turn here:** returning a new list; the method returns nothing and the caller reads the modified input.

## 2. Contract
- **Input:** a list `nums`, modified in place; nothing is returned.
- **Output (the list afterwards):** all non-zero elements first, in their original relative order, then all zeros [Certain].
- **Edge cases the output must handle:**
  - no zeros (list unchanged);
  - all zeros;
  - a single element;
  - negative values, which are not zeros.

**Common wrong turn here:** sorting, which breaks the relative order of non-zeros (and negatives would go first).

## 3. Brute force
Scan for a zero; when found, shift everything after it one place left and put the zero at the end; repeat without advancing past the shifted position. Time O(n^2), space O(1) [Certain].

**Common wrong turn here:** advancing the scan after a shift, which skips the element that just moved into the current position (fails on `[0, 0, 1]`).

## 4. Target complexity
O(n) time, O(1) extra space [Certain].

**Common wrong turn here:** counting zeros, removing them with `remove` and appending, which is O(n^2) because each `remove` scans and shifts.

## 5. Redundancy
> The brute force shifts the same non-zero elements left again for every zero they pass, though each non-zero element only needs to move once, straight to its final position.

**Common wrong turn here:** saying "it moves zeros too often"; the waste is in moving the non-zeros repeatedly.

## 6. Tool and invariant
> A write pointer marks the end of the finished prefix: `nums[:write]` holds the non-zeros read so far, in order, so each non-zero is copied (or swapped) to `write` once, and whatever lies from `write` onward is filled with zeros at the end.

**Common wrong turn here:** writing to `write` before checking whether the current element is non-zero, which overwrites unread data.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `write = 0`.
2. For each `read` index: if `nums[read] != 0`, swap it with `nums[write]` and increment `write`.
3. Swapping (instead of copying) leaves the zeros behind in the tail, so nothing else is needed.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [0, 1, 0, 3, 12]` | `[1, 3, 12, 0, 0]` | the ordinary case |
| `nums = [0]` | `[0]` | a single zero |
| `nums = [1, 2]` | `[1, 2]` | no zeros |
| `nums = [0, 0, 1]` | `[1, 0, 0]` | consecutive zeros |
| `nums = [4, 0, -2, 0, 0, 7]` | `[4, -2, 7, 0, 0, 0]` | negatives are kept in order |

**Common wrong turn here:** using the copy version and forgetting the final zero-fill, which leaves stale values in the tail.

## If you got stuck
- **At step 3:** a comprehension gap. Re-read "in place" and "keep the relative order"; write the final list for the first example.
- **At step 5:** the real algorithmic difficulty. Each non-zero has a final position you can compute as you go (the number of non-zeros before it); that is the write pointer.
- **At step 7:** an implementation problem. Swap or copy only for non-zeros, and if you copy, zero-fill the tail.
