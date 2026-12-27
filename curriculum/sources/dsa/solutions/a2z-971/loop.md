# Sum of Subarray Minimums: model 7-step loop

[Sum of Subarray Minimums (LeetCode 907, Striver A2Z item)](https://leetcode.com/problems/sum-of-subarray-minimums/) · Day 9, optional · Tools allowed: Days 1 to 9 (monotonic stack and deque, Day 9)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 3·10^4; values 1 to 3·10^4; answer modulo 10^9 + 7 [Likely].
- All subarrays O(n^2) = 9·10^8: too slow; contribution counting is O(n) [Certain].

**Common wrong turn here:** strict comparisons on both sides, which drops subarrays with tied minima.

## 2. Contract
- **Input:** `arr`.
- **Output:** Σ over subarrays of their minimum, modulo 10^9 + 7 [Certain].
- **Edge cases the output must handle:**
  - ties;
  - strictly increasing;
  - one element.

**Common wrong turn here:** forgetting the modulus.

## 3. Brute force
Every subarray with a running minimum. Time O(n^2), space O(1) [Certain].

**Common wrong turn here:** recomputing min of each slice (O(n^3)).

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** a segment tree for range minimum per subarray.

## 5. Redundancy
> Each subarray's minimum is recomputed, though each element is the designated minimum of exactly (left span) × (right span) subarrays, with spans found by a monotonic stack.

**Common wrong turn here:** not naming the contribution count.

## 6. Tool and invariant
> Give each subarray one designated minimum, its rightmost minimum; element i owns subarrays from just after the previous element < arr[i] to just before the next element ≤ arr[i].

**Common wrong turn here:** using ≤ on both sides, which counts tied subarrays twice.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Pass with a stack, popping while the top ≥ the current value (so the popping index is the next ≤ and the new top is the previous <).
2. Add arr[i] · left · right for each popped i, with a sentinel at the end.
3. Return the sum mod 10^9 + 7.

| Input | Expected | What it catches |
|---|---|---|
| `arr = [3, 1, 2, 4]` | `17` | the ordinary case |
| `arr = [11, 81, 94, 43, 3]` | `444` | longer |
| `arr = [2, 2, 2]` | `12` | ties |
| `arr = [5]` | `5` | one element |

**Common wrong turn here:** no tie test.

## If you got stuck
- **At step 3:** a comprehension gap. List the subarrays of [3, 1, 2, 4] and their minima.
- **At step 5:** the real algorithmic difficulty. Of how many subarrays is arr[i] the minimum?
- **At step 7:** an implementation problem. One strict and one non-strict comparison.
