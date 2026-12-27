# 234. Palindrome Linked List: model 7-step loop

[LeetCode 234](https://leetcode.com/problems/palindrome-linked-list/) · Day 12, optional · Tools allowed: Days 1 to 12 (linked lists, Day 12)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ length ≤ 10^5; values 0 to 9 [Likely].
- Copying to a list is O(n) space; reversing the second half is O(1) extra space [Certain].

**Common wrong turn here:** reversing the whole list, which destroys the order you need to compare against.

## 2. Contract
- **Input:** `head`.
- **Output:** `True` if the values read the same forwards and backwards [Certain].
- **Edge cases the output must handle:**
  - one node;
  - even length;
  - odd length (middle ignored).

**Common wrong turn here:** comparing node identities instead of values.

## 3. Brute force
Copy values to a Python list and compare with its reverse. Time O(n), space O(n) [Certain].

**Common wrong turn here:** none; it is correct, only memory-heavy.

## 4. Target complexity
O(n) time, O(1) extra space [Certain].

**Common wrong turn here:** recursion, which uses O(n) stack.

## 5. Redundancy
> The copy stores every value, though the second half can be reversed in place and compared against the first half with two pointers.

**Common wrong turn here:** no time redundancy; the gain is memory.

## 6. Tool and invariant
> Fast and slow pointers find the middle; reversing from the middle gives a second half that reads backwards; walking both halves together compares mirrored values.

**Common wrong turn here:** off-by-one at the middle for odd lengths (the middle node can join either half).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Find the middle with slow/fast pointers.
2. Reverse the second half.
3. Compare the halves (optionally restore).

| Input | Expected | What it catches |
|---|---|---|
| `head = [1, 2, 2, 1]` | `True` | even palindrome |
| `head = [1, 2]` | `False` | not a palindrome |
| `head = [1, 2, 1]` | `True` | odd palindrome |
| `head = [7]` | `True` | one node |
| `head = [1, 2, 3, 1]` | `False` | middle mismatch |

**Common wrong turn here:** no odd-length test.

## If you got stuck
- **At step 3:** a comprehension gap. Write the reversed second half of [1, 2, 2, 1].
- **At step 5:** the real algorithmic difficulty. What can you reverse without losing information you still need?
- **At step 7:** an implementation problem. Handle the odd middle.
