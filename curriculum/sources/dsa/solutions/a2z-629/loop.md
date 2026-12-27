# Sort a Linked List of 0's 1's and 2's: model 7-step loop

[Sort a Linked List of 0s, 1s and 2s (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/given-a-linked-list-of-0s-1s-and-2s-sort-it/1) · Day 12, optional · Tools allowed: Days 1 to 12 (linked lists and fast/slow pointers, Day 12)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `segregate(self, head)` returning the head of the sorted list [Unclear]. Nodes are LeetCode-style `ListNode(val, next)`; the site's class may name the fields differently [Unclear].

## 1. Constraints
- 1 ≤ length ≤ 10^5; values 0, 1, 2 [Unclear].
- Counting or three chains, O(n) [Certain].

**Common wrong turn here:** a general sort, O(n log n).

## 2. Contract
- **Input:** `head`.
- **Output:** the list sorted by value [Certain].
- **Edge cases the output must handle:**
  - only one value present;
  - already sorted;
  - reverse order.

**Common wrong turn here:** dropping nodes of a missing value's chain.

## 3. Brute force
Copy values, sort, rebuild. Time O(n log n), space O(n) [Certain].

**Common wrong turn here:** sorting node objects without a key.

## 4. Target complexity
O(n) time, O(1) extra space [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> Sorting compares values that can only be 0, 1 or 2, though three chains (one per value) collect the nodes in one pass and are joined at the end.

**Common wrong turn here:** not naming the three chains.

## 6. Tool and invariant
> Each node is appended to the tail of its value's chain; at the end, join chain 0 → chain 1 → chain 2 and end chain 2 with None.

**Common wrong turn here:** joining a chain to an empty chain's dummy.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Three dummies and tails.
2. Append each node to its chain.
3. Join non-empty chains; terminate the last.

| Input | Expected | What it catches |
|---|---|---|
| `head = [1, 2, 2, 1, 2, 0, 2, 2]` | `[0, 1, 1, 2, 2, 2, 2, 2]` | the ordinary case |
| `head = [2, 2, 0, 1]` | `[0, 1, 2, 2]` | short |
| `head = [1, 1]` | `[1, 1]` | one value |
| `head = [2, 1, 0]` | `[0, 1, 2]` | reverse order |

**Common wrong turn here:** no single-value test.

## If you got stuck
- **At step 3:** a comprehension gap. Sort the second test by hand.
- **At step 5:** the real algorithmic difficulty. Why do three chains suffice?
- **At step 7:** an implementation problem. Skip empty chains when joining.
