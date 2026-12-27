# Single Number - III: model 7-step loop

[Single Number III (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/single-number---iii?category=problems&source=strivers-a2z-dsa-sheet) · Day 36, optional · Tools allowed: Days 1 to 36 (bits and number theory, Day 36)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here (LeetCode 260's): exactly two values appear once, all others twice; return the two in any order; signature `singleNumber(self, nums)` [Unclear].

## 1. Constraints
- 2 ≤ n ≤ 3 · 10^4 [Unclear].
- O(n) time, O(1) space [Certain].

**Common wrong turn here:** XOR of everything and stopping there (that gives a ^ b, not a and b).

## 2. Contract
- **Input:** `nums`.
- **Output:** the two values that appear once [Certain].
- **Edge cases the output must handle:**
  - negative values;
  - zero is one of them;
  - only two elements.

**Common wrong turn here:** assuming the answer is sorted.

## 3. Brute force
Count with a hash map. Time O(n), space O(n) [Certain].

**Common wrong turn here:** returning values with odd counts above 1 (none exist here).

## 4. Target complexity
O(n) time, O(1) space [Certain].

**Common wrong turn here:** O(n) with a hash map.

## 5. Redundancy
> The hash map stores everything, though x = a ^ b is nonzero, and any set bit of x splits the array into two groups that each contain exactly one single, so XOR within each group finds it.

**Common wrong turn here:** not naming the split by one differing bit.

## 6. Tool and invariant
> low = x & −x is a bit where a and b differ; pairs land in the same group, so XOR over the group with that bit set equals whichever single has it.

**Common wrong turn here:** splitting by the highest bit of a negative x without care (x & −x works for Python ints).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. x = XOR of all.
2. low = x & −x.
3. a = XOR of values with that bit; b = x ^ a.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 2, 1, 3, 2, 5]` | `[3, 5]` | the ordinary case |
| `nums = [-1, 0]` | `[-1, 0]` | negative and zero |
| `nums = [0, 1]` | `[0, 1]` | two elements |
| `nums = [2, 1, 2, 3, 4, 1]` | `[3, 4]` | adjacent values |

**Common wrong turn here:** no negative test.

## If you got stuck
- **At step 3:** a comprehension gap. XOR everything in the first test.
- **At step 5:** the real algorithmic difficulty. How does one set bit of a ^ b help?
- **At step 7:** an implementation problem. Use x & −x.
