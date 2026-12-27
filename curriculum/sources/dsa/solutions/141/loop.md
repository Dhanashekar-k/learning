# 141. Linked List Cycle: model 7-step loop

[LeetCode 141](https://leetcode.com/problems/linked-list-cycle/) · Day 12, core · Tools allowed: Days 1 to 12 (hash sets, fast and slow pointers).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 10^4 nodes; values within ±10^5; `pos` (where the tail links back, or −1) is only used to build the input, not passed to the function; the follow-up asks for O(1) memory [Likely].
- Walking until `None` never ends on a cyclic list, so a plain traversal is not an algorithm here [Certain].

**Common wrong turn here:** detecting a cycle by repeated values; values can repeat without a cycle.

## 2. Contract
- **Input:** the head of a possibly cyclic list.
- **Output:** `True` if following `next` from the head ever revisits a node [Certain].
- **Edge cases the output must handle:**
  - empty list;
  - one node pointing to itself;
  - one node without a cycle;
  - a cycle that starts at the head, or deep in the list.

**Common wrong turn here:** comparing node values instead of node identities.

## 3. Brute force
Walk the list, storing every visited node in a set; a node already in the set means a cycle, `None` means none. Time O(n), space O(n) [Certain].

**Common wrong turn here:** storing values in the set instead of the nodes themselves.

## 4. Target complexity
O(n) time; the follow-up wants O(1) extra space [Certain].

**Common wrong turn here:** thinking O(1) space forces modifying the list (marking nodes); two pointers avoid that.

## 5. Redundancy
> The set remembers every node visited just to notice a repeat, though inside a cycle a pointer moving twice as fast must land on the slow pointer, which detects the repeat with no memory at all.

**Common wrong turn here:** "the set is big" without the meeting argument that replaces it.

## 6. Tool and invariant
> Move `slow` one step and `fast` two steps: if there is no cycle `fast` reaches the end, and if there is one, once both are inside it the gap between them shrinks by one node per step, so they meet.

**Common wrong turn here:** checking `fast.next` without first checking `fast`, which fails on lists of even length.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `slow = fast = head`.
2. While `fast` and `fast.next`: `slow = slow.next`; `fast = fast.next.next`; if `slow is fast`, return `True`.
3. Return `False`.

The table builds the input from values and `pos` (the index the tail points to, −1 for none).

| Input | Expected | What it catches |
|---|---|---|
| `head = [3, 2, 0, -4], pos = 1` | `True` | the ordinary cycle |
| `head = [1, 2], pos = 0` | `True` | a cycle through the head |
| `head = [1], pos = -1` | `False` | one node, no cycle |
| `head = [], pos = -1` | `False` | empty list |
| `head = [1], pos = 0` | `True` | a self-loop |
| `head = [1, 1, 1], pos = -1` | `False` | repeated values, no cycle |

**Common wrong turn here:** comparing `slow == fast` before the first move, which returns `True` immediately.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the first example and follow the arrows until you come back.
- **At step 5:** the real algorithmic difficulty. Two runners on a circular track: the faster one laps the slower one.
- **At step 7:** an implementation problem. Guard `fast and fast.next`, move first, then compare identities.
