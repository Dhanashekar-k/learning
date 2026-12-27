# Length of loop in LL: model 7-step loop

[Length of loop in LL (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/length-of-loop-in-ll?category=faqs--medium&source=strivers-a2z-dsa-sheet) · Day 12, optional · Tools allowed: Days 1 to 12 (linked lists and fast/slow pointers, Day 12)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `lengthOfLoop(self, head)` returning 0 when there is no cycle [Unclear]. Nodes are LeetCode-style `ListNode(val, next)`; the site's class may name the fields differently [Unclear].

## 1. Constraints
- 1 ≤ length ≤ 10^5 [Unclear].
- Floyd plus one lap, O(n) time, O(1) space [Certain].

**Common wrong turn here:** returning the number of nodes in the whole list.

## 2. Contract
- **Input:** `head` (the test gives the values and pos).
- **Output:** the number of nodes on the cycle, or 0 [Certain].
- **Edge cases the output must handle:**
  - no cycle (0);
  - self-loop (1);
  - whole list is the cycle.

**Common wrong turn here:** counting the tail before the cycle.

## 3. Brute force
Walk storing each node's step index in a dict; at the first repeat, the loop length is the current step minus the stored step. Time O(n), space O(n) [Certain].

**Common wrong turn here:** storing values instead of identities.

## 4. Target complexity
O(n) time, O(1) space [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> The dict stores every node, though once slow and fast meet inside the cycle, walking one lap from the meeting point counts the cycle length.

**Common wrong turn here:** not naming the lap.

## 6. Tool and invariant
> The meeting node lies on the cycle; advancing a pointer from it until it returns counts exactly the cycle's nodes.

**Common wrong turn here:** counting from the head instead of from the meeting node.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Floyd until meeting or the end.
2. No meeting → 0.
3. Count steps around the cycle from the meeting node.

| Input | Expected | What it catches |
|---|---|---|
| `head = [1, 2, 3, 4, 5], pos = 1` | `4` | the ordinary case |
| `head = [1, 2, 3], pos = -1` | `0` | no cycle |
| `head = [7], pos = 0` | `1` | self-loop |
| `head = [1, 2, 3], pos = 0` | `3` | whole list |

**Common wrong turn here:** no self-loop test.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the first test.
- **At step 5:** the real algorithmic difficulty. Where must you start counting?
- **At step 7:** an implementation problem. Count until you return to the meeting node.
