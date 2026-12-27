# Floor and Ceil in Sorted Array: model 7-step loop

[Floor and Ceil in Sorted Array (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/floor-and-ceil-in-sorted-array?category=logic-building&source=strivers-a2z-dsa-sheet) · Day 10, optional · Tools allowed: Days 1 to 10 (binary search on boundaries, Day 10)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: floor = largest element ≤ x, ceil = smallest element ≥ x, each −1 if missing; signature `getFloorAndCeil(self, nums, x)` returning [floor, ceil] [Unclear].

## 1. Constraints
- 1 ≤ n ≤ 10^5; nums sorted [Unclear].
- Two binary searches, O(log n) [Certain].

**Common wrong turn here:** returning indices instead of values.

## 2. Contract
- **Input:** sorted `nums`, x.
- **Output:** [floor, ceil] values, −1 where missing [Certain].
- **Edge cases the output must handle:**
  - x present (both equal x);
  - x below all (floor −1);
  - x above all (ceil −1).

**Common wrong turn here:** returning strict floor and ceil when x is present.

## 3. Brute force
One scan keeping the best floor and ceil. Time O(n), space O(1) [Certain].

**Common wrong turn here:** stopping the scan at the first element ≥ x without recording the floor.

## 4. Target complexity
O(log n) [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> A scan checks every element, though the ceil is the lower bound of x and the floor is the element just before the upper bound of x, both found by binary search.

**Common wrong turn here:** not linking floor and ceil to the two bounds.

## 6. Tool and invariant
> ceil index = first i with nums[i] ≥ x; floor index = (first i with nums[i] > x) − 1.

**Common wrong turn here:** using the same bound for both.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. c = lower bound of x; f = upper bound of x − 1.
2. Map out-of-range indices to −1.
3. Return [floor, ceil].

| Input | Expected | What it catches |
|---|---|---|
| `nums = [3, 4, 4, 7, 8, 10], x = 5` | `[4, 7]` | the ordinary case |
| `nums = [3, 4, 4, 7, 8, 10], x = 8` | `[8, 8]` | present |
| `nums = [3, 4], x = 2` | `[-1, 3]` | below all |
| `nums = [3, 4], x = 9` | `[4, -1]` | above all |

**Common wrong turn here:** no 'above all' test.

## If you got stuck
- **At step 3:** a comprehension gap. Find floor and ceil of 5 by hand.
- **At step 5:** the real algorithmic difficulty. Which bound gives each one?
- **At step 7:** an implementation problem. Handle missing values.
