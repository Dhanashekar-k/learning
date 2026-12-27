# 496. Next Greater Element I: model 7-step loop

[LeetCode 496](https://leetcode.com/problems/next-greater-element-i/) · Day 9, core · Tools allowed: Days 1 to 9 (monotonic stack, hash maps).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- `len(nums1) ≤ len(nums2) ≤ 1000`; all values distinct, between 0 and 10^4; every value of `nums1` appears in `nums2`; the follow-up asks for O(n + m) [Likely].
- The brute force is about 10^6 steps and passes; the follow-up sets the target [Certain].
- Distinct values make "value → its position" well defined [Certain].

**Common wrong turn here:** missing the distinctness guarantee, which is what lets a value act as a dictionary key.

## 2. Contract
- **Input:** `nums1` (queries) and `nums2` (the sequence).
- **Output:** for each `x` in `nums1`, the first value to the right of `x`'s position in `nums2` that is greater than `x`, or −1 [Certain].
- **Edge cases the output must handle:**
  - `x` is the last element of `nums2`;
  - nothing greater to the right;
  - the next greater value is far away;
  - one element.

**Common wrong turn here:** searching to the right of `x`'s position in `nums1` instead of in `nums2`.

## 3. Brute force
For each query, find its position in `nums2`, then scan right. Time O(n·m), space O(1) beyond the output [Certain].

**Common wrong turn here:** returning the index instead of the value.

## 4. Target complexity
O(n + m) [Certain].

**Common wrong turn here:** precomputing with an O(m^2) double loop "once", which is the brute force in disguise.

## 5. Redundancy
> The brute force rescans the right part of `nums2` for every query, though one pass over `nums2` can find the next greater value of every element at once.

**Common wrong turn here:** "it searches for the position of x"; a map fixes that but not the scan.

## 6. Tool and invariant
> One pass over `nums2` with a stack of values still waiting for a greater value (decreasing from bottom to top), recording `nxt[v]` when a greater value pops `v`; each query is then a dictionary lookup.

**Common wrong turn here:** running the stack over `nums1`.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `nxt = {}`, `st = []`.
2. For each `v` in `nums2`: while the stack's top is smaller than `v`, pop it and set `nxt[popped] = v`; push `v`.
3. Return `[nxt.get(x, -1) for x in nums1]`.

| Input | Expected | What it catches |
|---|---|---|
| `nums1 = [4, 1, 2], nums2 = [1, 3, 4, 2]` | `[-1, 3, -1]` | the ordinary case |
| `nums1 = [2, 4], nums2 = [1, 2, 3, 4]` | `[3, -1]` | the last element |
| `nums1 = [1], nums2 = [1]` | `[-1]` | a single element |
| `nums1 = [3, 1], nums2 = [1, 2, 3]` | `[-1, 2]` | query order differs from `nums2` order |
| `nums1 = [5], nums2 = [5, 4, 3, 6]` | `[6]` | the answer is far to the right |

**Common wrong turn here:** leaving values that never popped out of the map and indexing it directly (KeyError).

## If you got stuck
- **At step 3:** a comprehension gap. For each query, mark its position in `nums2` and read right.
- **At step 5:** the real algorithmic difficulty. Answer "next greater" for every element of `nums2` once (yesterday's Daily Temperatures stack), then answer queries from a table.
- **At step 7:** an implementation problem. Default to −1 for values still on the stack.
