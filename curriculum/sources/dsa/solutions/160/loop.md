# 160. Intersection of Two Linked Lists: model 7-step loop

[LeetCode 160](https://leetcode.com/problems/intersection-of-two-linked-lists/) · Day 12, optional · Tools allowed: Days 1 to 12 (linked lists, Day 12)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ lengths ≤ 3·10^4; no cycles; the lists keep their structure [Likely].
- Two-pointer switching is O(m + n) time, O(1) space [Certain].

**Common wrong turn here:** comparing values instead of node identity.

## 2. Contract
- **Input:** `headA`, `headB` (the test format gives the lists, the intersection value and how many nodes to skip in each).
- **Output:** the first shared node, or None [Certain].
- **Edge cases the output must handle:**
  - no intersection;
  - intersection at the first node of one list;
  - different lengths.

**Common wrong turn here:** returning the first node with equal values.

## 3. Brute force
Put every node of A in a set (by identity) and walk B until a member is found. Time O(m + n), space O(m) [Certain].

**Common wrong turn here:** nested loops, O(m · n).

## 4. Target complexity
O(m + n) time, O(1) space [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> The set stores every node of A, though two pointers that each walk A then B (or B then A) travel equal distances and meet exactly at the intersection.

**Common wrong turn here:** not explaining why the distances match.

## 6. Tool and invariant
> Pointer p walks A then B, q walks B then A; after a + c + b steps both have covered the same distance, so they reach the shared tail together, or both reach None.

**Common wrong turn here:** switching a pointer to its own list's head again, which loops forever.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. p, q = headA, headB.
2. While p is not q: advance each, switching to the other head at the end.
3. Return p.

| Input | Expected | What it catches |
|---|---|---|
| `intersectVal = 8, listA = [4, 1, 8, 4, 5], listB = [5, 6, 1, 8, 4, 5], skipA = 2, skipB = 3` | `8` | the ordinary case |
| `intersectVal = 2, listA = [1, 9, 1, 2, 4], listB = [3, 2, 4], skipA = 3, skipB = 1` | `2` | different lengths |
| `intersectVal = 0, listA = [2, 6, 4], listB = [1, 5], skipA = 3, skipB = 2` | `None` | no intersection |
| `intersectVal = 1, listA = [1], listB = [1], skipA = 0, skipB = 0` | `1` | same single node |

**Common wrong turn here:** no 'no intersection' test.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the two lists of the first test.
- **At step 5:** the real algorithmic difficulty. Why do the switching pointers travel the same distance?
- **At step 7:** an implementation problem. Switch to the other list's head.
