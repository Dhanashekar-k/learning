# 2816. Double a Number Represented as a Linked List: model 7-step loop

[LeetCode 2816](https://leetcode.com/problems/double-a-number-represented-as-a-linked-list/) · Day 27, mixed (unlabelled practice) · Best tool: carry propagation over a linked list (Days 12 and 14).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 10^4 nodes, each a digit; most significant digit first; no leading zeros except the number 0 [Likely].
- Converting to a Python integer looks easy, but CPython 3.11+ rejects decimal conversions longer than 4300 digits by default, so 10^4 digits raise `ValueError`; the point is the carry anyway [Certain].

**Common wrong turn here:** propagating carries from the head, which is the most significant digit.

## 2. Contract
- **Input:** the head of the list.
- **Output:** the head of a list holding the digits of twice the number [Certain].
- **Edge cases the output must handle:**
  - a carry out of the first digit (a new head node);
  - the number 0;
  - a chain of 9s.

**Common wrong turn here:** forgetting the new leading 1.

## 3. Brute force
Read the digits into an integer, double it, write the digits back into a new list. Time O(n) digit operations plus the cost of big-integer conversion, space O(n) [Certain].

**Common wrong turn here:** relying on fixed-width integers.

## 4. Target complexity
O(n) time, O(1) extra space [Certain].

**Common wrong turn here:** reversing twice when one forward pass suffices (fine, but say it).

## 5. Redundancy
> Carry propagation from the right needs the digits reversed or stored, though when doubling, a digit receives a carry exactly when the next digit is at least 5, which a forward pass can see.

**Common wrong turn here:** "carries go right to left" without noticing the next-digit rule for doubling.

## 6. Tool and invariant
> Doubling a digit d gives `2d mod 10` plus 1 if the next digit is at least 5 (its doubled value carries 1); prepend a 1 if the head is at least 5; then update every node in one forward pass.

**Common wrong turn here:** adding the carry from the current digit instead of from the next one.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. If `head.val ≥ 5`, prepend a node with value 0 (it will become 1).
2. For each node: `node.val = (2·node.val) % 10 + (1 if node.next and node.next.val ≥ 5 else 0)`.
3. Return the (possibly new) head.

| Input | Expected | What it catches |
|---|---|---|
| `head = [1, 8, 9]` | `[3, 7, 8]` | the ordinary case |
| `head = [9, 9, 9]` | `[1, 9, 9, 8]` | a new leading digit |
| `head = [0]` | `[0]` | zero |
| `head = [5]` | `[1, 0]` | single digit with carry |
| `head = [4, 9]` | `[9, 8]` | carry into a non-carrying head |

**Common wrong turn here:** no test where the head itself is below 5 but receives a carry.

## If you got stuck
- **At step 3:** a comprehension gap. Double 189 on paper and watch where carries come from.
- **At step 5:** the real algorithmic difficulty. Doubling a digit carries exactly when the digit is at least 5, so look one node ahead.
- **At step 7:** an implementation problem. Handle the new head before the loop.
