# Implement queue using Linkedlist: model 7-step loop

[Implement queue using Linkedlist (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/implement-queue-using-linkedlist?category=implementation&source=strivers-a2z-dsa-sheet) · Day 8, optional · Tools allowed: Days 1 to 8 (stacks, Day 8); linked nodes preview Day 12

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Interface chosen here: class `LinkedListQueue` with `push(x)`, `pop()` and `peek()` returning −1 when empty, `isEmpty()` and `size()` [Unclear].

## 1. Constraints
- Up to 10^5 calls [Unclear].
- Tail insertion and head removal are O(1) with a tail pointer [Certain].

**Common wrong turn here:** no tail pointer, which makes push O(n).

## 2. Contract
- **Input:** a sequence of queue calls.
- **Output:** queue behaviour [Certain].
- **Edge cases the output must handle:**
  - pop on empty (−1);
  - the last node leaving (tail must reset);
  - push after emptying.

**Common wrong turn here:** not resetting the tail when the queue empties.

## 3. Brute force
A singly linked list without a tail pointer: push walks to the end. Time O(n) per push, space O(n) [Certain].

**Common wrong turn here:** pushing at the head and popping at the head (stack behaviour).

## 4. Target complexity
O(1) per call [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> Walking to the end on every push repeats a traversal, though keeping a tail pointer makes insertion at the end a single link.

**Common wrong turn here:** not naming the tail pointer.

## 6. Tool and invariant
> head is the front, tail the back; push links after tail; pop unlinks head, and resets tail to None when the list becomes empty.

**Common wrong turn here:** leaving tail pointing at a removed node.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. head = tail = None, n = 0.
2. push: link at tail; pop: unlink head, fix tail if empty.
3. peek reads head; size uses n.

| Input | Expected | What it catches |
|---|---|---|
| `ops = ["LinkedListQueue", "push", "push", "peek", "pop", "size"], args = [[], [3], [7], [], [], []]` | `[None, None, None, 3, 3, 1]` | the ordinary case |
| `ops = ["LinkedListQueue", "pop", "peek", "isEmpty"], args = [[], [], [], []]` | `[None, -1, -1, True]` | empty |
| `ops = ["LinkedListQueue", "push", "pop", "push", "peek", "pop", "isEmpty"], args = [[], [1], [], [2], [], [], []]` | `[None, None, 1, None, 2, 2, True]` | tail reset |
| `ops = ["LinkedListQueue", "push", "push", "push", "pop", "pop", "pop"], args = [[], [1], [2], [3], [], [], []]` | `[None, None, None, None, 1, 2, 3]` | first in, first out |

**Common wrong turn here:** no tail-reset test.

## If you got stuck
- **At step 3:** a comprehension gap. Draw head and tail after each call of the third test.
- **At step 5:** the real algorithmic difficulty. What makes push O(1)?
- **At step 7:** an implementation problem. Reset tail when the queue empties.
