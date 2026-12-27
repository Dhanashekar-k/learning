# Sum of Array Elements II: model 7-step loop

[Sum of Array Elements II (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/sum-of-array-elements-ii?category=basic-recursion&source=strivers-a2z-dsa-sheet) · Day 15, optional · Tools allowed: Days 1 to 15 (recursion, Day 15; sorting, Day 13)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `arraySum(self, nums)`, practised recursively [Unclear].

## 1. Constraints
- 1 ≤ n ≤ 10^3 or so for the recursive version [Unclear].
- One pass [Certain].

**Common wrong turn here:** slicing in every recursive call, which copies the list each time.

## 2. Contract
- **Input:** `nums`.
- **Output:** the sum [Certain].
- **Edge cases the output must handle:**
  - one element;
  - negatives;
  - length near the recursion limit.

**Common wrong turn here:** returning the count.

## 3. Brute force
Recursion on slices: nums[0] + arraySum(nums[1:]). Time O(n^2), space O(n^2) total copies [Certain].

**Common wrong turn here:** no base case for the empty slice.

## 4. Target complexity
O(n) time; O(n) stack for the recursive form or O(1) for a loop [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> Slicing copies the remaining list at every level, though passing an index into the same list gives the same recursion with no copies.

**Common wrong turn here:** not naming the index parameter.

## 6. Tool and invariant
> go(i) = nums[i] + go(i + 1), go(n) = 0.

**Common wrong turn here:** starting the index at 1.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Recursive helper with an index, or a loop.
2. Base case at the end.
3. Return go(0).

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 2, 3]` | `6` | the ordinary case |
| `nums = [5]` | `5` | one element |
| `nums = [-1, -2, 3]` | `0` | negatives |
| `nums = [0, 0]` | `0` | zeros |

**Common wrong turn here:** no negatives test.

## If you got stuck
- **At step 3:** a comprehension gap. Write the recursion tree for [1, 2, 3].
- **At step 5:** the real algorithmic difficulty. What does each slice copy?
- **At step 7:** an implementation problem. Pass an index instead.
