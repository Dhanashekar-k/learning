# 641. Design Circular Deque: model 7-step loop

[LeetCode 641](https://leetcode.com/problems/design-circular-deque/) · Day 45 · Tools allowed: Days 1 to 45 (ring buffers, Day 8; design, Day 45).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ k ≤ 1000; values 0..1000; up to 2000 calls [Likely].
- A ring buffer gives O(1) per call [Certain].

**Common wrong turn here:** `list.insert(0, x)`, which is O(k).

## 2. Contract
- **Input:** `MyCircularDeque(k)`, then `insertFront`, `insertLast`, `deleteFront`, `deleteLast`, `getFront`, `getRear`, `isEmpty`, `isFull`.
- **Output:** inserts and deletes return True or False (full or empty); getters return the value or −1 [Certain].
- **Edge cases the output must handle:**
  - inserting into a full deque;
  - deleting from an empty deque;
  - wrap-around of the indices.

**Common wrong turn here:** distinguishing full from empty by head == tail alone.

## 3. Brute force
A Python list with insert(0) and pop(0). Time O(k) per front operation, space O(k) [Certain].

**Common wrong turn here:** not checking the capacity.

## 4. Target complexity
O(1) per call, O(k) space [Certain].

**Common wrong turn here:** a doubly linked list, which works but is heavier.

## 5. Redundancy
> Shifting the list on every front operation moves every element, though a fixed array with a head index and a size can move the head instead, wrapping around modulo k.

**Common wrong turn here:** "shifting is slow" without the moving head.

## 6. Tool and invariant
> Keep `head` (index of the front) and `size`; the elements occupy positions head, head + 1, …, head + size − 1 modulo k; insertFront moves head back by one, insertLast writes at head + size.

**Common wrong turn here:** forgetting the modulo when head moves below 0.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `a = [0] · k`, `head = 0`, `size = 0`.
2. Each operation checks size, adjusts head or writes at (head + size) % k.
3. Getters read a[head] and a[(head + size − 1) % k].

| Input | Expected | What it catches |
|---|---|---|
| `ops = ["MyCircularDeque", "insertLast", "insertLast", "insertFront", "insertFront", "getRear", "isFull", "deleteLast", "insertFront", "getFront"], args = [[3], [1], [2], [3], [4], [], [], [], [4], []]` | `[None, True, True, True, False, 2, True, True, True, 4]` | the ordinary case |
| `ops = ["MyCircularDeque", "deleteFront", "getFront", "isEmpty"], args = [[2], [], [], []]` | `[None, False, -1, True]` | empty deque |
| `ops = ["MyCircularDeque", "insertFront", "getRear", "deleteLast", "isEmpty"], args = [[1], [9], [], [], []]` | `[None, True, 9, True, True]` | k = 1 |
| `ops = ["MyCircularDeque", "insertFront", "insertFront", "getFront", "getRear"], args = [[2], [1], [2], [], []]` | `[None, True, True, 2, 1]` | front inserts wrap around |
| `ops = ["MyCircularDeque", "insertLast", "deleteFront", "insertLast", "insertLast", "getFront", "getRear"], args = [[2], [5], [], [6], [7], [], []]` | `[None, True, True, True, True, 6, 7]` | tail wraps after deletions |

**Common wrong turn here:** no k = 1 test.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the array after each call of the first test.
- **At step 5:** the real algorithmic difficulty here is small: move an index, not the data.
- **At step 7:** an implementation problem. Track size explicitly; use modulo for both directions.
