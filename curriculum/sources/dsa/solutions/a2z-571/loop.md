# Check if an array represents a min heap: model 7-step loop

[Check if an array represents a min heap (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/check-if-an-array-represents-a-min-heap-?category=theory-and-implementation&source=strivers-a2z-dsa-sheet) · Day 18, optional · Tools allowed: Days 1 to 18 (heaps, Day 18)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `isHeap(self, nums)` [Unclear].

## 1. Constraints
- 1 ≤ n ≤ 10^5 [Unclear].
- Check each parent once, O(n) [Certain].

**Common wrong turn here:** checking only that nums[0] is the minimum.

## 2. Contract
- **Input:** `nums`.
- **Output:** `True` if nums[i] ≤ nums[2i + 1] and nums[i] ≤ nums[2i + 2] wherever those children exist [Certain].
- **Edge cases the output must handle:**
  - one element;
  - equal values;
  - a violation at the last parent.

**Common wrong turn here:** requiring the array to be sorted.

## 3. Brute force
For every pair i < j where i is an ancestor of j, check nums[i] ≤ nums[j]. Time O(n log n), space O(1) [Certain].

**Common wrong turn here:** checking siblings against each other.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> Checking every ancestor pair is unnecessary, because ≤ is transitive along each path, so checking each parent against its two children suffices.

**Common wrong turn here:** not naming transitivity.

## 6. Tool and invariant
> Only indices 0..n // 2 − 1 have children; each must be ≤ both existing children.

**Common wrong turn here:** indexing children past the end.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. For i in range(n // 2):
2. compare with 2i + 1 and 2i + 2 when they exist.
3. Return True if no violation.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [10, 20, 30, 21, 23]` | `True` | the ordinary case |
| `nums = [10, 20, 30, 25, 15]` | `False` | violation |
| `nums = [5]` | `True` | one element |
| `nums = [1, 1, 1]` | `True` | equal values |

**Common wrong turn here:** no equal-values test.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the second array as a tree.
- **At step 5:** the real algorithmic difficulty. Why are parent-child checks enough?
- **At step 7:** an implementation problem. Stop at the last parent.
