# Sum of Array Elements: model 7-step loop

[Sum of Array Elements (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/sum-all-array-elements/1) · Day 2, optional · Tools allowed: Days 1 to 2 (loops, arithmetic, lists and strings from the Python fluency course)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `arraySum(self, arr)` [Unclear].

## 1. Constraints
- 1 ≤ n ≤ 10^5; values up to 10^4 in size [Unclear].
- One pass [Certain].

**Common wrong turn here:** worrying about overflow in Python (integers are unbounded; it matters in C++ or Java).

## 2. Contract
- **Input:** `arr`, a list of integers.
- **Output:** the sum of all elements [Certain].
- **Edge cases the output must handle:**
  - one element;
  - negative values;
  - large n.

**Common wrong turn here:** returning the count instead of the sum.

## 3. Brute force
Recursive sum: arr[0] + sum(arr[1:]). Time O(n^2) because of the slices, space O(n^2) in total copies [Certain].

**Common wrong turn here:** recursion depth near n = 10^5, which exceeds Python's default limit.

## 4. Target complexity
O(n) time, O(1) space [Certain].

**Common wrong turn here:** nothing faster is possible: every element must be read.

## 5. Redundancy
> The recursive version copies the remaining list at every level, though one running total over a single pass reads each element exactly once.

**Common wrong turn here:** missing that slicing copies.

## 6. Tool and invariant
> `total` = sum of the elements read so far.

**Common wrong turn here:** initialising total to arr[0] and then adding arr[0] again.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. total = 0.
2. Add each element.
3. Return total.

| Input | Expected | What it catches |
|---|---|---|
| `arr = [3, 2, 1]` | `6` | the ordinary case |
| `arr = [5]` | `5` | one element |
| `arr = [-1, 1]` | `0` | negatives |
| `arr = [0, 0, 0]` | `0` | zeros |

**Common wrong turn here:** no negative test.

## If you got stuck
- **At step 3:** a comprehension gap. Add [3, 2, 1] by hand.
- **At step 5:** the real algorithmic difficulty. Why does slicing make the recursion quadratic?
- **At step 7:** an implementation problem. Start from 0.
