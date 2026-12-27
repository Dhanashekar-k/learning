# Reverse an array 2: model 7-step loop

[Reverse an array II (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/reverse-an-array-ii?category=basic-recursion&source=strivers-a2z-dsa-sheet) · Day 15, optional · Tools allowed: Days 1 to 15 (recursion, Day 15; sorting, Day 13)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `reverseArray(self, nums)` returning the reversed list (practised recursively) [Unclear].

## 1. Constraints
- 1 ≤ n ≤ 10^4 or so [Unclear].
- O(n) [Certain].

**Common wrong turn here:** building the answer with nums[-1:] + recurse(nums[:-1]), which copies at every level.

## 2. Contract
- **Input:** `nums`.
- **Output:** a new list with the elements in reverse order [Certain].
- **Edge cases the output must handle:**
  - one element;
  - duplicates;
  - even and odd lengths.

**Common wrong turn here:** modifying the input when a new list is expected.

## 3. Brute force
Recursion on slices: rev(a) = rev(a[1:]) + [a[0]]. Time O(n^2), space O(n^2) total [Certain].

**Common wrong turn here:** returning in the original order.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> Slicing and concatenating copy the partial results at every level, though writing nums[n − 1 − i] into position i of one output list touches each element once.

**Common wrong turn here:** not naming the copies.

## 6. Tool and invariant
> out[i] = nums[n − 1 − i] for every i.

**Common wrong turn here:** an off-by-one: nums[n − i].

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. out = [0] · n.
2. Fill out[i] = nums[n − 1 − i].
3. Return out.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 2, 3, 4]` | `[4, 3, 2, 1]` | even length |
| `nums = [1, 2, 3]` | `[3, 2, 1]` | odd length |
| `nums = [7]` | `[7]` | one element |
| `nums = [5, 5, 1]` | `[1, 5, 5]` | duplicates |

**Common wrong turn here:** no one-element test.

## If you got stuck
- **At step 3:** a comprehension gap. Reverse [1, 2, 3] by hand.
- **At step 5:** the real algorithmic difficulty. What do the slices copy?
- **At step 7:** an implementation problem. Index n − 1 − i.
