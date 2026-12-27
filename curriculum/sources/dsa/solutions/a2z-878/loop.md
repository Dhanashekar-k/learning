# Power Set: model 7-step loop

[Power Set (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/power-set?category=implementation-problems&source=strivers-a2z-dsa-sheet) · Day 15, optional · Tools allowed: Days 1 to 15 (recursion, Day 15; sorting, Day 13); bitmasks preview Day 36

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: return all subsets of the distinct integers in nums, in any order (LeetCode 78's contract); signature `powerSet(self, nums)` [Unclear].

## 1. Constraints
- 1 ≤ n ≤ 16 [Unclear].
- There are 2^n subsets, so Θ(n · 2^n) output is unavoidable [Certain].

**Common wrong turn here:** returning only subsets of one size.

## 2. Contract
- **Input:** `nums` (distinct).
- **Output:** all 2^n subsets, in any order [Certain].
- **Edge cases the output must handle:**
  - n = 1;
  - negative values;
  - the empty subset must be included.

**Common wrong turn here:** forgetting the empty subset.

## 3. Brute force
Iterate masks from 0 to 2^n − 1 and build each subset from the set bits. Time O(n · 2^n), space O(n · 2^n) [Certain].

**Common wrong turn here:** iterating masks to 2^n inclusive.

## 4. Target complexity
O(n · 2^n), the output size [Certain].

**Common wrong turn here:** trying to beat the output size.

## 5. Redundancy
> Building each subset from scratch from its mask re-adds common elements, though the recursion 'take or skip nums[i]' extends one partial subset and shares its prefix across both branches.

**Common wrong turn here:** claiming a big-O improvement; both are Θ(n · 2^n).

## 6. Tool and invariant
> go(i, cur) has decided elements 0..i − 1; at i = n, cur is one subset; otherwise branch on skipping or taking nums[i].

**Common wrong turn here:** appending cur itself instead of a copy.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. go(0, []).
2. Skip branch, then take branch (append, recurse, pop).
3. Record a copy at i == n.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 2, 3]` | `[[], [1], [2], [1, 2], [3], [1, 3], [2, 3], [1, 2, 3]]` | the ordinary case |
| `nums = [0]` | `[[], [0]]` | one element |
| `nums = [-1, 5]` | `[[], [-1], [5], [-1, 5]]` | negatives |
| `nums = [4, 2]` | `[[], [4], [2], [4, 2]]` | order inside subsets |

**Common wrong turn here:** no one-element test.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the take/skip tree for [1, 2].
- **At step 5:** the real algorithmic difficulty. Why is n · 2^n unavoidable?
- **At step 7:** an implementation problem. Append copies.
