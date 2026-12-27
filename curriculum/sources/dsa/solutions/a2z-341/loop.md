# Count of odd numbers in Array: model 7-step loop

[Count of odd numbers in Array (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/count-of-odd-numbers-in-array?category=basic-arrays&source=strivers-a2z-dsa-sheet) · Day 2, optional · Tools allowed: Days 1 to 2 (loops, arithmetic, lists and strings from the Python fluency course)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `countOdd(self, arr)` [Unclear].

## 1. Constraints
- 1 ≤ n ≤ 10^5 [Unclear].
- One pass [Certain].

**Common wrong turn here:** testing oddness with x % 2 == 1 in a language where negative remainders are negative (Python's % is fine).

## 2. Contract
- **Input:** `arr`.
- **Output:** how many elements are odd [Certain].
- **Edge cases the output must handle:**
  - negative odd numbers;
  - zero (even);
  - no odd numbers.

**Common wrong turn here:** counting odd indices.

## 3. Brute force
Build the list of odd elements and take its length. Time O(n), space O(n) [Certain].

**Common wrong turn here:** removing elements from the list while iterating over it.

## 4. Target complexity
O(n) time, O(1) space [Certain].

**Common wrong turn here:** nothing faster is possible.

## 5. Redundancy
> Building a filtered list stores elements only to count them, though a counter suffices.

**Common wrong turn here:** no real redundancy in time; the gain is memory.

## 6. Tool and invariant
> `count` = odd elements among those read; in Python, x % 2 is 1 for every odd x, negative ones included.

**Common wrong turn here:** using x % 2 != 0 in some languages and x % 2 == 1 in others without checking negatives.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. count = 0.
2. Add 1 for each x with x % 2 == 1.
3. Return count.

| Input | Expected | What it catches |
|---|---|---|
| `arr = [1, 2, 3, 4, 5]` | `3` | the ordinary case |
| `arr = [-3, -2]` | `1` | negatives |
| `arr = [0]` | `0` | zero |
| `arr = [2, 4, 6]` | `0` | no odd numbers |

**Common wrong turn here:** no negative test.

## If you got stuck
- **At step 3:** a comprehension gap. Is −3 odd? What is −3 % 2 in Python?
- **At step 5:** the real algorithmic difficulty. What do you need to remember while scanning?
- **At step 7:** an implementation problem. Use x % 2 == 1 in Python, or x & 1.
