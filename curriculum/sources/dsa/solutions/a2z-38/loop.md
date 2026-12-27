# Largest Element: model 7-step loop

[Largest Element (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/largest-element?category=fundamentals&source=strivers-a2z-dsa-sheet) · Day 2, optional · Tools allowed: Days 1 to 2 (loops, arithmetic, lists and strings from the Python fluency course)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `largestElement(self, nums)` [Unclear].

## 1. Constraints
- 1 ≤ n ≤ 10^5 [Unclear].
- One pass [Certain].

**Common wrong turn here:** sorting, which is O(n log n) for an O(n) question.

## 2. Contract
- **Input:** `nums`, non-empty.
- **Output:** the maximum value [Certain].
- **Edge cases the output must handle:**
  - one element;
  - all negative;
  - maximum repeated.

**Common wrong turn here:** starting the running maximum at 0, which fails for all-negative input.

## 3. Brute force
Sort and take the last element. Time O(n log n), space O(n) [Certain].

**Common wrong turn here:** sorting in place and changing the caller's list.

## 4. Target complexity
O(n) time, O(1) space [Certain].

**Common wrong turn here:** nothing faster: every element might be the maximum.

## 5. Redundancy
> Sorting orders every element, though only the largest is needed, which a running maximum keeps in one pass.

**Common wrong turn here:** not naming the running maximum.

## 6. Tool and invariant
> `best` = maximum of the elements read so far, starting from nums[0].

**Common wrong turn here:** initialising best to 0 or to a magic small constant.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. best = nums[0].
2. For each x, best = max(best, x).
3. Return best.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [3, 3, 6, 1]` | `6` | the ordinary case |
| `nums = [-5, -2, -9]` | `-2` | all negative |
| `nums = [7]` | `7` | one element |
| `nums = [2, 9, 9]` | `9` | repeated maximum |

**Common wrong turn here:** no all-negative test.

## If you got stuck
- **At step 3:** a comprehension gap. Find the maximum of [−5, −2, −9].
- **At step 5:** the real algorithmic difficulty. What one value do you keep?
- **At step 7:** an implementation problem. Start from nums[0].
