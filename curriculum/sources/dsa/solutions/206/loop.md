# 206. Reverse Linked List: model 7-step loop

[LeetCode 206](https://leetcode.com/problems/reverse-linked-list/) · Day 12, core · Tools allowed: Days 1 to 12 (linked-list pointer discipline).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 5000 nodes; values within ±5000 [Likely].
- Any O(n) method fits; the point is O(1) extra space and correct pointer updates. 5000 levels of recursion exceed Python's default limit of 1000 [Certain].

**Common wrong turn here:** writing the recursive version without noticing the depth.

## 2. Contract
- **Input:** the head of a singly linked list.
- **Output:** the head of the same nodes in reverse order [Certain].
- **Edge cases the output must handle:**
  - empty list (return `None`);
  - one node;
  - two nodes;
  - the old head must end with `next = None`.

**Common wrong turn here:** leaving the old head pointing at its old successor, which creates a cycle.

## 3. Brute force
Copy the values into a list and build new nodes in reverse. Time O(n), space O(n); it creates new nodes instead of reversing the given ones [Certain].

**Common wrong turn here:** reversing values in place by repeatedly walking to the k-th node, which is O(n^2).

## 4. Target complexity
O(n) time with O(1) extra space [Certain].

**Common wrong turn here:** believing O(n) space is unavoidable because "you need to remember the previous nodes"; one pointer is enough.

## 5. Redundancy
> The brute force stores every value to rebuild the list, though reversing needs only the previous node at each step, since each node's `next` can be turned around as it is visited.

**Common wrong turn here:** "it allocates new nodes" without saying what minimal state replaces the list.

## 6. Tool and invariant
> Walk with `prev` and `cur`: everything before `cur` has already been reversed into a list headed by `prev`, so saving `cur.next`, pointing `cur.next` at `prev` and stepping both forward extends the reversed part by one node.

**Common wrong turn here:** overwriting `cur.next` before saving it, which loses the rest of the list.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `prev, cur = None, head`.
2. While `cur`: `nxt = cur.next`; `cur.next = prev`; `prev = cur`; `cur = nxt`.
3. Return `prev`.

| Input | Expected | What it catches |
|---|---|---|
| `head = [1, 2, 3, 4, 5]` | `[5, 4, 3, 2, 1]` | the ordinary case |
| `head = [1, 2]` | `[2, 1]` | two nodes |
| `head = []` | `[]` | empty list |
| `head = [1]` | `[1]` | one node |
| `head = [5, 5, 1]` | `[1, 5, 5]` | duplicate values |

**Common wrong turn here:** returning `head` (now the tail) instead of `prev`.

## If you got stuck
- **At step 3:** a comprehension gap. Draw three boxes with arrows and redraw them reversed.
- **At step 5:** the real algorithmic difficulty here is small: each arrow is reversed once, and you only need to remember where you came from.
- **At step 7:** an implementation problem. Save `next` first; the four assignments in that order.
