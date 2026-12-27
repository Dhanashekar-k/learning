# Left Rotate Array by One: model 7-step loop

[Left Rotate Array by One (Striver A2Z item; links to LeetCode 189)](https://leetcode.com/problems/rotate-array/) · Day 2, optional · Tools allowed: Days 1 to 2 (loops, arithmetic, lists and strings from the Python fluency course)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

The link points to LeetCode 189, which rotates right by k; this item is the left rotation by one place. Signature chosen here: `rotateLeftByOne(self, nums)` modifying nums in place [Unclear].

## 1. Constraints
- 1 ≤ n ≤ 10^5 [Unclear].
- One pass of shifts [Certain].

**Common wrong turn here:** `nums = nums[1:] + nums[:1]`, which rebinds the local name and leaves the caller's list unchanged.

## 2. Contract
- **Input:** `nums`, modified in place.
- **Output:** nothing; nums becomes nums[1], …, nums[n − 1], nums[0] [Certain].
- **Edge cases the output must handle:**
  - one element (unchanged);
  - two elements (swap);
  - duplicates.

**Common wrong turn here:** rotating right instead of left.

## 3. Brute force
Build the rotated copy and write it back. Time O(n), space O(n) [Certain].

**Common wrong turn here:** shifting right to left, which overwrites values before they are read.

## 4. Target complexity
O(n) time, O(1) extra space [Certain].

**Common wrong turn here:** nothing faster: every element moves.

## 5. Redundancy
> The copy holds all n elements, though only the first element needs saving before every other element moves one step left.

**Common wrong turn here:** no time redundancy; the gain is memory.

## 6. Tool and invariant
> Save nums[0]; for i from 1 to n − 1 copy nums[i] into nums[i − 1]; put the saved value last.

**Common wrong turn here:** looping i from n − 1 down, which copies one value into every slot.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. first = nums[0].
2. Shift nums[1:] left by one.
3. nums[-1] = first.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 2, 3, 4, 5]` | `[2, 3, 4, 5, 1]` | the ordinary case |
| `nums = [9]` | `[9]` | one element |
| `nums = [1, 2]` | `[2, 1]` | two elements |
| `nums = [3, 3, 1]` | `[3, 1, 3]` | duplicates |

**Common wrong turn here:** no single-element test.

## If you got stuck
- **At step 3:** a comprehension gap. Rotate [1, 2, 3] left by hand.
- **At step 5:** the real algorithmic difficulty. Which single value must be saved?
- **At step 7:** an implementation problem. Shift from left to right.
