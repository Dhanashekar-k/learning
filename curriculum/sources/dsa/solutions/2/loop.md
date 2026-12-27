# 2. Add Two Numbers: model 7-step loop

[LeetCode 2](https://leetcode.com/problems/add-two-numbers/) · Day 14, coverage set · Tools allowed: Days 1 to 14 (linked lists from Day 12, carry arithmetic as in Plus One on Day 7).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Each list has 1 to 100 nodes; digits 0 to 9, stored least significant first; no leading zeros except the number 0 itself [Likely].
- A 100-digit number overflows 64-bit integers; Python's integers would cope, but the digit method is what is asked [Certain].

**Common wrong turn here:** reading the digits as most significant first.

## 2. Contract
- **Input:** two lists `l1`, `l2` of digits in reverse order.
- **Output:** a list of the sum's digits, also in reverse order [Certain].
- **Edge cases the output must handle:**
  - lists of different lengths;
  - a final carry that adds a node (`[5] + [5] = [0, 1]`);
  - a carry propagating through many 9s;
  - both numbers 0.

**Common wrong turn here:** dropping the final carry.

## 3. Brute force
Convert both lists to integers, add, convert back. Time O(n + m), space O(n + m); relies on unbounded integers [Certain].

**Common wrong turn here:** building the integer most significant digit first.

## 4. Target complexity
O(max(n, m)) [Certain].

**Common wrong turn here:** reversing the lists first; the given order is already the convenient one.

## 5. Redundancy
> The conversion builds whole integers just to add them, though column addition needs only the two current digits and a carry at each position.

**Common wrong turn here:** "big integers are slow" instead of the column-addition observation.

## 6. Tool and invariant
> Walk both lists together with a carry: after processing position k, the output holds the k lowest digits of the sum and `carry` is what flows into position k + 1; continue while either list or the carry remains.

**Common wrong turn here:** stopping when the shorter list ends.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `dummy = tail = ListNode()`, `carry = 0`.
2. While `l1` or `l2` or `carry`: add the available digits and the carry; append `total % 10`; `carry = total // 10`; advance.
3. Return `dummy.next`.

| Input | Expected | What it catches |
|---|---|---|
| `l1 = [2, 4, 3], l2 = [5, 6, 4]` | `[7, 0, 8]` | the ordinary case |
| `l1 = [0], l2 = [0]` | `[0]` | zero |
| `l1 = [9, 9, 9, 9, 9, 9, 9], l2 = [9, 9, 9, 9]` | `[8, 9, 9, 9, 0, 0, 0, 1]` | different lengths, long carry |
| `l1 = [5], l2 = [5]` | `[0, 1]` | a final carry adds a node |
| `l1 = [1, 8], l2 = [0]` | `[1, 8]` | one list longer, no carry |

**Common wrong turn here:** testing only equal lengths without a final carry.

## If you got stuck
- **At step 3:** a comprehension gap. Write 342 + 465 in columns and read the lists as those columns from the right.
- **At step 5:** the real algorithmic difficulty here is small: column addition with a carry.
- **At step 7:** an implementation problem. Loop on `l1 or l2 or carry`.
