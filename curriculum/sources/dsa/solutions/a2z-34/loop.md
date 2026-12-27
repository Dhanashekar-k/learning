# Rearrange array elements by sign: model 7-step loop

[Rearrange Array Elements by Sign (LeetCode 2149, Striver A2Z item)](https://leetcode.com/problems/rearrange-array-elements-by-sign/) · Day 4, optional · Tools allowed: Days 1 to 4 (two pointers, Day 4; hash maps, Day 3)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 2 ≤ n ≤ 2·10^5, n even; equal numbers of positive and negative values; no zeros [Likely].
- One pass with two write indices is O(n) [Certain].

**Common wrong turn here:** sorting by sign, which breaks the original relative order.

## 2. Contract
- **Input:** `nums`.
- **Output:** a new list alternating positive, negative, …, starting with a positive, keeping the original order within each sign [Certain].
- **Edge cases the output must handle:**
  - n = 2;
  - all positives first in the input;
  - alternating input already.

**Common wrong turn here:** starting with a negative.

## 3. Brute force
Split into positives and negatives preserving order, then interleave. Time O(n), space O(n) [Certain].

**Common wrong turn here:** interleaving in the wrong order.

## 4. Target complexity
O(n) time, O(n) output [Certain].

**Common wrong turn here:** expecting O(1) extra space (the output list is required).

## 5. Redundancy
> Building two separate lists and then interleaving makes two passes and two buffers, though each element's final index is known as soon as it is read: positives go to 0, 2, 4, … and negatives to 1, 3, 5, ….

**Common wrong turn here:** claiming a big-O improvement; the gain is one pass and one buffer.

## 6. Tool and invariant
> pos_idx and neg_idx are the next free even and odd slots; each element goes to its sign's slot, which preserves order within the sign.

**Common wrong turn here:** advancing the index by 1 instead of 2.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. out = [0] · n, p = 0, q = 1.
2. Positive → out[p], p += 2; negative → out[q], q += 2.
3. Return out.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [3, 1, -2, -5, 2, -4]` | `[3, -2, 1, -5, 2, -4]` | the ordinary case |
| `nums = [-1, 1]` | `[1, -1]` | n = 2 |
| `nums = [1, 2, -1, -2]` | `[1, -1, 2, -2]` | grouped input |
| `nums = [5, -5, 6, -6]` | `[5, -5, 6, -6]` | already alternating |

**Common wrong turn here:** no grouped-input test.

## If you got stuck
- **At step 3:** a comprehension gap. Write the output of the first test.
- **At step 5:** the real algorithmic difficulty. Where does the k-th positive go?
- **At step 7:** an implementation problem. Step each index by 2.
