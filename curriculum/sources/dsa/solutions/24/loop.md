# 24. Swap Nodes in Pairs: model 7-step loop

[LeetCode 24](https://leetcode.com/problems/swap-nodes-in-pairs/) · Day 15, core · Tools allowed: Days 1 to 15 (linked lists from Day 12, recursion from Day 15).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 100 nodes; values may not be changed, only links [Likely].
- Size is tiny; the task tests pointer handling and recursive thinking [Certain].

**Common wrong turn here:** swapping values, which the statement forbids.

## 2. Contract
- **Input:** the head of a list.
- **Output:** the head after swapping every two adjacent nodes; an odd last node stays [Certain].
- **Edge cases the output must handle:**
  - empty list;
  - one node;
  - odd length;
  - two nodes (the head changes).

**Common wrong turn here:** returning the old head after the first pair has been swapped.

## 3. Brute force
Collect the nodes in an array, swap neighbours in the array, relink. Time O(n), space O(n) [Certain].

**Common wrong turn here:** creating new nodes instead of relinking the old ones.

## 4. Target complexity
O(n) time; O(1) extra space for the iterative version [Certain].

**Common wrong turn here:** worrying about time; the interesting part is getting three links right.

## 5. Redundancy
> The array stores every node, though a swap only needs the node before the pair and the pair itself, and the rest of the list is the same problem one pair later.

**Common wrong turn here:** "the array costs memory" without seeing the self-similar structure.

## 6. Tool and invariant
> Recursively: the answer for a list starting with `a, b` is `b → a → (answer for the list after b)`; iteratively, keep `prev` before the next pair and relink `prev → b → a → rest`, then move `prev` to `a`.

**Common wrong turn here:** changing `a.next` before saving `b.next`, which cuts off the rest of the list.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `dummy.next = head`, `prev = dummy`.
2. While `prev.next` and `prev.next.next`: `a, b = prev.next, prev.next.next`; `a.next = b.next`; `b.next = a`; `prev.next = b`; `prev = a`.
3. Return `dummy.next`.

| Input | Expected | What it catches |
|---|---|---|
| `head = [1, 2, 3, 4]` | `[2, 1, 4, 3]` | the ordinary case |
| `head = []` | `[]` | empty |
| `head = [1]` | `[1]` | one node |
| `head = [1, 2, 3]` | `[2, 1, 3]` | odd length |
| `head = [1, 2]` | `[2, 1]` | the head changes |

**Common wrong turn here:** testing only even lengths.

## If you got stuck
- **At step 3:** a comprehension gap. Draw four boxes and redraw the arrows after the first swap.
- **At step 5:** the real algorithmic difficulty here is small: a pair, then the same problem on the rest.
- **At step 7:** an implementation problem. Save `b.next` (via `a.next = b.next`) before pointing `b` at `a`.
