# Implement stack using Linkedlist: model 7-step loop

[Implement stack using Linkedlist (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/implement-stack-using-linkedlist?category=implementation&source=strivers-a2z-dsa-sheet) · Day 8, optional · Tools allowed: Days 1 to 8 (stacks, Day 8); linked nodes preview Day 12

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Interface chosen here: class `LinkedListStack` with `push(x)`, `pop()` and `top()` returning −1 when empty, `isEmpty()` and `size()` [Unclear].

## 1. Constraints
- Up to 10^5 calls [Unclear].
- Head insertion and removal are O(1) [Certain].

**Common wrong turn here:** adding at the tail of a singly linked list, which makes pop O(n).

## 2. Contract
- **Input:** a sequence of stack calls.
- **Output:** stack behaviour [Certain].
- **Edge cases the output must handle:**
  - pop and top on empty (−1);
  - size after mixed calls;
  - push after emptying.

**Common wrong turn here:** returning None for empty pops.

## 3. Brute force
A singly linked list with push at the tail; pop walks to the node before the tail. Time O(n) per pop, space O(n) [Certain].

**Common wrong turn here:** losing the tail when the list has one node.

## 4. Target complexity
O(1) per call [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> Walking to the tail on every pop repeats a traversal, though pushing and popping at the head touches one node per call.

**Common wrong turn here:** not naming the head as the stack top.

## 6. Tool and invariant
> head points to the top; each node's next is the element below it; a counter tracks size.

**Common wrong turn here:** forgetting to decrement the size counter.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. head = None, n = 0.
2. push: new node before head; pop: unlink head.
3. top reads head; isEmpty and size use n.

| Input | Expected | What it catches |
|---|---|---|
| `ops = ["LinkedListStack", "push", "push", "top", "pop", "size", "isEmpty"], args = [[], [3], [7], [], [], [], []]` | `[None, None, None, 7, 7, 1, False]` | the ordinary case |
| `ops = ["LinkedListStack", "pop", "top", "isEmpty"], args = [[], [], [], []]` | `[None, -1, -1, True]` | empty |
| `ops = ["LinkedListStack", "push", "pop", "push", "top", "size"], args = [[], [1], [], [2], [], []]` | `[None, None, 1, None, 2, 1]` | reuse |
| `ops = ["LinkedListStack", "push", "push", "push", "size"], args = [[], [1], [2], [3], []]` | `[None, None, None, None, 3]` | size |

**Common wrong turn here:** no empty-stack test.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the nodes after each call of the first test.
- **At step 5:** the real algorithmic difficulty. Which end makes both push and pop O(1)?
- **At step 7:** an implementation problem. Keep a size counter.
