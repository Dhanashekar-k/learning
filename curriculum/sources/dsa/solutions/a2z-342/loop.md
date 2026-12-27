# Reverse an array: model 7-step loop

[Reverse an array (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/reverse-an-array/1) · Day 2, optional · Tools allowed: Days 1 to 2 (loops, arithmetic, lists and strings from the Python fluency course)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `reverseArray(self, arr)` reversing in place and returning nothing [Unclear].

## 1. Constraints
- 1 ≤ n ≤ 10^5 [Unclear].
- n / 2 swaps [Certain].

**Common wrong turn here:** returning a reversed copy when the task asks for in-place reversal.

## 2. Contract
- **Input:** `arr`, modified in place.
- **Output:** nothing; arr ends in reverse order [Certain].
- **Edge cases the output must handle:**
  - one element;
  - even length;
  - odd length (middle stays).

**Common wrong turn here:** assigning `arr = arr[::-1]`, which rebinds the local name and leaves the caller's list unchanged.

## 3. Brute force
Build a reversed copy and write it back element by element. Time O(n), space O(n) [Certain].

**Common wrong turn here:** writing into arr while reading from it in the same direction.

## 4. Target complexity
O(n) time, O(1) extra space [Certain].

**Common wrong turn here:** nothing faster is possible.

## 5. Redundancy
> The copy stores all n elements, though swapping the two ends and moving inward reverses the list with two indices.

**Common wrong turn here:** no time redundancy; the gain is memory.

## 6. Tool and invariant
> With i at the left and j at the right, everything outside [i, j] is already in its final place; swap arr[i], arr[j] and move both inward until they meet.

**Common wrong turn here:** looping while i ≤ j and swapping the middle element with itself (harmless) or running i over the whole array (reverses twice).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. i, j = 0, n − 1.
2. While i < j, swap and move inward.
3. Return nothing.

| Input | Expected | What it catches |
|---|---|---|
| `arr = [1, 2, 3, 4]` | `[4, 3, 2, 1]` | even length |
| `arr = [1, 2, 3]` | `[3, 2, 1]` | odd length |
| `arr = [7]` | `[7]` | one element |
| `arr = [5, 5, 1]` | `[1, 5, 5]` | duplicates |

**Common wrong turn here:** no odd-length test.

## If you got stuck
- **At step 3:** a comprehension gap. Reverse [1, 2, 3] by swapping.
- **At step 5:** the real algorithmic difficulty. What part is finished after k swaps?
- **At step 7:** an implementation problem. Stop when i meets j.
