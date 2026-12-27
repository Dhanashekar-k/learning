# Segregate odd and even nodes in Linked List: model 7-step loop

[Odd Even Linked List (LeetCode 328, Striver A2Z item)](https://leetcode.com/problems/odd-even-linked-list/) · Day 12, optional · Tools allowed: Days 1 to 12 (linked lists and fast/slow pointers, Day 12)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 0 ≤ length ≤ 10^4 [Likely].
- One pass with O(1) extra space [Certain].

**Common wrong turn here:** grouping by odd and even values (the problem groups by position).

## 2. Contract
- **Input:** `head`.
- **Output:** the list reordered as nodes at positions 1, 3, 5, … followed by positions 2, 4, …, keeping relative order [Certain].
- **Edge cases the output must handle:**
  - empty list;
  - one or two nodes;
  - odd versus even length.

**Common wrong turn here:** sorting by value parity.

## 3. Brute force
Collect odd-position and even-position values separately and rebuild. Time O(n), space O(n) [Certain].

**Common wrong turn here:** rebuilding without keeping relative order.

## 4. Target complexity
O(n) time, O(1) extra space [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> Rebuilding copies every node, though relinking each node to the one two steps ahead builds both chains in place.

**Common wrong turn here:** no time redundancy; the gain is memory.

## 6. Tool and invariant
> odd and even are the tails of the two chains; each step links odd.next = even.next, advances odd, then even.next = odd.next, advances even; finally the odd tail points to the even head.

**Common wrong turn here:** losing the even head before the final link.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. If head is None return it.
2. Relink in steps of two while even and even.next exist.
3. odd.next = even_head; return head.

| Input | Expected | What it catches |
|---|---|---|
| `head = [1, 2, 3, 4, 5]` | `[1, 3, 5, 2, 4]` | odd length |
| `head = [2, 1, 3, 5, 6, 4, 7]` | `[2, 3, 6, 7, 1, 5, 4]` | values unrelated to positions |
| `head = []` | `[]` | empty |
| `head = [1, 2]` | `[1, 2]` | two nodes |

**Common wrong turn here:** no even-length test.

## If you got stuck
- **At step 3:** a comprehension gap. Write positions next to the values in the second test.
- **At step 5:** the real algorithmic difficulty. What does each node need to point to?
- **At step 7:** an implementation problem. Save the even head.
