# 143. Reorder List: model 7-step loop

[LeetCode 143](https://leetcode.com/problems/reorder-list/) · Day 12, core · Tools allowed: Days 1 to 12 (middle by fast/slow pointers, reversal, merging).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 5·10^4 nodes; values between 1 and 1000; node values must not be changed, only links [Likely].
- Repeatedly walking to the last node is O(n^2) = 2.5·10^9: too slow; O(n) fits [Certain].

**Common wrong turn here:** rewriting values instead of relinking nodes, which the statement forbids.

## 2. Contract
- **Input:** the head of a list L0 → L1 → ... → Ln; modified in place, nothing returned.
- **Output (the list afterwards):** L0 → Ln → L1 → Ln−1 → L2 → ... [Certain].
- **Edge cases the output must handle:**
  - one or two nodes (unchanged);
  - odd length (the middle node ends last);
  - even length;
  - the new last node must point to `None`.

**Common wrong turn here:** leaving the old middle's `next` pointing into the reversed half, which creates a cycle.

## 3. Brute force
Repeatedly detach the current last node and insert it after the current front node, then advance two nodes. Each detach walks the list: time O(n^2), space O(1) [Certain].

**Common wrong turn here:** stopping one step too late on odd lengths and re-inserting the middle.

## 4. Target complexity
O(n) time, O(1) extra space [Certain].

**Common wrong turn here:** settling for an array of nodes (O(n) space) without mentioning the O(1) method.

## 5. Redundancy
> The brute force walks to the end again for every node it moves, though the nodes it moves are exactly the second half in reverse order, which one reversal produces all at once.

**Common wrong turn here:** "it walks the list many times" without naming that the second half reversed is what is needed.

## 6. Tool and invariant
> Split at the middle (fast/slow pointers), reverse the second half, then interleave: the result alternates nodes from the first half (in order) and the reversed second half, which is exactly L0, Ln, L1, Ln−1, ...

**Common wrong turn here:** splitting so the second half is the longer one, which leaves a node out of the merge on odd lengths.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Find the end of the first half: `slow = fast = head`; while `fast.next and fast.next.next`: advance.
2. `second = reverse(slow.next)`; `slow.next = None`.
3. Interleave: while `second`: save the two `next` pointers, link `first → second → first.next`, advance both.

| Input | Expected | What it catches |
|---|---|---|
| `head = [1, 2, 3, 4]` | `[1, 4, 2, 3]` | even length |
| `head = [1, 2, 3, 4, 5]` | `[1, 5, 2, 4, 3]` | odd length: the middle ends last |
| `head = [1]` | `[1]` | one node |
| `head = [1, 2]` | `[1, 2]` | two nodes |
| `head = [1, 2, 3]` | `[1, 3, 2]` | three nodes |

**Common wrong turn here:** not cutting `slow.next = None`, which makes the checker hang on a cycle.

## If you got stuck
- **At step 3:** a comprehension gap. Write the target order for five nodes and notice which half each node comes from.
- **At step 5:** the real algorithmic difficulty. The answer is "first half, merged with the reversed second half": three Day 12 primitives in a row.
- **At step 7:** an implementation problem. Cut after the first half and save both `next` pointers before relinking.
