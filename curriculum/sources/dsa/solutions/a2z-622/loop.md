# Find the starting point in LL: model 7-step loop

[Linked List Cycle II (LeetCode 142, Striver A2Z item)](https://leetcode.com/problems/linked-list-cycle-ii/) · Day 12, optional · Tools allowed: Days 1 to 12 (linked lists and fast/slow pointers, Day 12)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 0 ≤ length ≤ 10^4; pos is −1 or a valid index [Likely].
- Floyd's method is O(n) time, O(1) space [Certain].

**Common wrong turn here:** modifying node values to mark visits.

## 2. Contract
- **Input:** `head` (the test gives the values and pos, the index the tail links to).
- **Output:** the node where the cycle begins, or None [Certain].
- **Edge cases the output must handle:**
  - no cycle;
  - cycle at the head;
  - a self-loop on the last node.

**Common wrong turn here:** returning the meeting point of the fast and slow pointers.

## 3. Brute force
Walk the list storing visited nodes in a set; the first repeat is the start. Time O(n), space O(n) [Certain].

**Common wrong turn here:** comparing values instead of identities.

## 4. Target complexity
O(n) time, O(1) space [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> The set stores every node, though after slow and fast meet, a pointer from the head and one from the meeting point reach the cycle start after the same number of steps.

**Common wrong turn here:** not stating the distance identity.

## 6. Tool and invariant
> If the tail before the cycle has length a, the cycle length c, and they meet b steps into the cycle, then 2(a + b) = a + b + kc, so a = kc − b: walking a steps from the meeting point lands on the start.

**Common wrong turn here:** restarting both pointers at the head.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Move slow by 1, fast by 2 until they meet or fast ends.
2. No meeting → None.
3. Move one pointer from head and one from the meeting point in step; return where they meet.

| Input | Expected | What it catches |
|---|---|---|
| `head = [3, 2, 0, -4], pos = 1` | `1` | the ordinary case |
| `head = [1, 2], pos = 0` | `0` | cycle at the head |
| `head = [1], pos = -1` | `None` | no cycle |
| `head = [1, 2, 3], pos = 2` | `2` | self-loop on the last node |

**Common wrong turn here:** no self-loop test.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the first test and run both pointers.
- **At step 5:** the real algorithmic difficulty. Why does a pointer from the head meet one from the meeting point at the start?
- **At step 7:** an implementation problem. Restart only one pointer.
