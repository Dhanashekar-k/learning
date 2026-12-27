# Implement Queue using Stack: model 7-step loop

[Implement Queue using Stacks (LeetCode 232, Striver A2Z item)](https://leetcode.com/problems/implement-queue-using-stacks/) · Day 8, optional · Tools allowed: Days 1 to 8 (stacks, Day 8)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ x ≤ 9; at most 100 calls; pop and peek only on a non-empty queue [Likely].
- Two stacks give O(1) amortised per operation [Certain].

**Common wrong turn here:** moving everything back to the input stack after each pop.

## 2. Contract
- **Input:** `MyQueue()`, then push, pop, peek, empty calls.
- **Output:** queue behaviour using only stack operations [Certain].
- **Edge cases the output must handle:**
  - interleaved pushes and pops;
  - peek twice;
  - empty after draining.

**Common wrong turn here:** using list.pop(0).

## 3. Brute force
On every pop and peek, move all elements from stack A to stack B, read B's top, then move them all back. Time O(n) per pop and peek [Certain].

**Common wrong turn here:** forgetting to move them back, which breaks later pushes.

## 4. Target complexity
O(1) amortised per operation [Certain].

**Common wrong turn here:** expecting worst-case O(1) for every call.

## 5. Redundancy
> Moving everything back after each pop undoes work that the next pop will redo, though leaving the reversed elements in the output stack keeps them in queue order until it empties.

**Common wrong turn here:** not naming the output stack that is only refilled when empty.

## 6. Tool and invariant
> Queue order = output stack from top to bottom, then input stack from bottom to top; transfer only when the output stack is empty.

**Common wrong turn here:** transferring while the output stack still has elements, which breaks the order.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. inp, out = [], [].
2. push appends to inp.
3. pop/peek: if out is empty, move all of inp to out; then use out's top.

| Input | Expected | What it catches |
|---|---|---|
| `ops = ["MyQueue", "push", "push", "peek", "pop", "empty"], args = [[], [1], [2], [], [], []]` | `[None, None, None, 1, 1, False]` | the ordinary case |
| `ops = ["MyQueue", "push", "pop", "push", "push", "pop", "pop"], args = [[], [1], [], [2], [3], [], []]` | `[None, None, 1, None, None, 2, 3]` | interleaved |
| `ops = ["MyQueue", "push", "push", "pop", "push", "pop", "pop"], args = [[], [1], [2], [], [3], [], []]` | `[None, None, None, 1, None, 2, 3]` | push while out is non-empty |
| `ops = ["MyQueue", "empty"], args = [[], []]` | `[None, True]` | empty at start |

**Common wrong turn here:** no push-while-out-non-empty test.

## If you got stuck
- **At step 3:** a comprehension gap. Trace both stacks through the third test.
- **At step 5:** the real algorithmic difficulty. When is it safe to transfer?
- **At step 7:** an implementation problem. Transfer only when out is empty.
