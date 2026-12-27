# Find missing number: model 7-step loop

[Find missing number (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/find-missing-number?category=logic-building&source=strivers-a2z-dsa-sheet) · Day 4, optional · Tools allowed: Days 1 to 4 (arithmetic, hash sets); XOR is taught on Day 36

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: nums has n distinct values from 0 to n with exactly one missing; signature `missingNumber(self, nums)` [Unclear]. Some versions use 1 to n instead; replace n(n + 1)/2 accordingly.

## 1. Constraints
- 1 ≤ n ≤ 10^5 [Unclear].
- One pass [Certain].

**Common wrong turn here:** sorting, O(n log n).

## 2. Contract
- **Input:** `nums` of length n.
- **Output:** the one value in 0..n not in nums [Certain].
- **Edge cases the output must handle:**
  - missing 0;
  - missing n;
  - n = 1.

**Common wrong turn here:** assuming the missing value is never n.

## 3. Brute force
For each v in 0..n, test membership with a scan. Time O(n^2), space O(1) [Certain].

**Common wrong turn here:** checking only 0..n − 1.

## 4. Target complexity
O(n) time, O(1) space [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> Testing each candidate with a scan repeats the pass n + 1 times, though the expected total n(n + 1)/2 minus the actual sum is exactly the missing value.

**Common wrong turn here:** not naming the sum identity.

## 6. Tool and invariant
> Σ_{v=0}^{n} v − Σ nums = the missing value, because every other value appears exactly once.

**Common wrong turn here:** using n − 1 in the formula.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. n = len(nums).
2. Return n(n + 1)/2 − sum(nums).
3. (Python integers cannot overflow.)

| Input | Expected | What it catches |
|---|---|---|
| `nums = [3, 0, 1]` | `2` | the ordinary case |
| `nums = [0, 1]` | `2` | missing n |
| `nums = [1]` | `0` | missing 0 |
| `nums = [9, 6, 4, 2, 3, 5, 7, 0, 1]` | `8` | longer |

**Common wrong turn here:** no 'missing n' test.

## If you got stuck
- **At step 3:** a comprehension gap. What should the values sum to?
- **At step 5:** the real algorithmic difficulty. What single number captures everything present?
- **At step 7:** an implementation problem. Use n = len(nums), and the range 0..n.
