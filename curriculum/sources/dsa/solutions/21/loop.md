# 21. Merge Two Sorted Lists: model 7-step loop

[LeetCode 21](https://leetcode.com/problems/merge-two-sorted-lists/) · Day 12, core · Tools allowed: Days 1 to 12 (linked lists, two sequences walked together).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Each list has 0 to 50 nodes; values within ±100; both sorted non-decreasingly [Likely].
- Size is tiny; the task is correct splicing of existing nodes [Certain].

**Common wrong turn here:** creating new nodes; the problem asks to splice the given ones.

## 2. Contract
- **Input:** heads `list1` and `list2` of two sorted lists.
- **Output:** the head of one sorted list made of all their nodes [Certain].
- **Edge cases the output must handle:**
  - one or both lists empty;
  - equal values across the lists;
  - one list entirely smaller than the other;
  - lists of different lengths.

**Common wrong turn here:** dropping the leftover tail of the longer list.

## 3. Brute force
Collect all values, sort them, build a new list. Time O((n + m) log(n + m)), space O(n + m) [Certain].

**Common wrong turn here:** forgetting that the inputs are already sorted, which is the whole point.

## 4. Target complexity
O(n + m) time, O(1) extra space [Certain].

**Common wrong turn here:** recursion as the default; it uses O(n + m) stack.

## 5. Redundancy
> The brute force re-sorts values that are already in order within each list, though the next node of the merged list is always the smaller of the two current heads.

**Common wrong turn here:** "it allocates nodes" without the "smaller head" observation.

## 6. Tool and invariant
> A dummy node and a `tail` pointer: the list after the dummy is always a sorted merge of everything taken so far, and taking the smaller current head (either one on a tie) keeps it sorted; when one list runs out, the other's remainder is attached whole.

**Common wrong turn here:** special-casing the first node instead of using a dummy, which duplicates the loop logic.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `dummy = tail = ListNode()`.
2. While both lists are non-empty: attach the smaller head to `tail`, advance that list and `tail`.
3. Attach whichever list remains; return `dummy.next`.

| Input | Expected | What it catches |
|---|---|---|
| `list1 = [1, 2, 4], list2 = [1, 3, 4]` | `[1, 1, 2, 3, 4, 4]` | the ordinary case with ties |
| `list1 = [], list2 = []` | `[]` | both empty |
| `list1 = [], list2 = [0]` | `[0]` | one empty |
| `list1 = [5], list2 = [1, 2, 3]` | `[1, 2, 3, 5]` | leftover tail of list1 |
| `list1 = [1, 1], list2 = [1]` | `[1, 1, 1]` | all equal |

**Common wrong turn here:** testing only lists of equal length.

## If you got stuck
- **At step 3:** a comprehension gap. Merge two short sorted lists of cards by hand.
- **At step 5:** the real algorithmic difficulty here is small: the smaller head always comes next.
- **At step 7:** an implementation problem. Use a dummy head and attach the remainder after the loop.
