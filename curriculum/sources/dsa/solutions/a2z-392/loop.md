# Implement Stack using Queue: model 7-step loop

[Implement Stack using Queues (LeetCode 225, Striver A2Z item)](https://leetcode.com/problems/implement-stack-using-queues/) · Day 8, optional · Tools allowed: Days 1 to 8 (stacks, Day 8); deques from the Python fluency course, used only as queues

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ x ≤ 9; at most 100 calls; pop and top are only called on a non-empty stack [Likely].
- Rotating the queue on push makes push O(n) and the rest O(1) [Certain].

**Common wrong turn here:** using deque.pop() from the right, which is not a queue operation.

## 2. Contract
- **Input:** `MyStack()`, then push, pop, top, empty calls.
- **Output:** stack behaviour using only queue operations (push back, pop front, peek front, size, empty) [Certain].
- **Edge cases the output must handle:**
  - push then pop immediately;
  - top after several pushes;
  - empty after popping everything.

**Common wrong turn here:** using stack-like operations on the queue.

## 3. Brute force
Two queues: on pop, move all but the last element to the other queue, return the last, swap queues. Time O(n) per pop and top, O(1) per push [Certain].

**Common wrong turn here:** forgetting to put the moved elements back for top.

## 4. Target complexity
O(n) push and O(1) pop/top with one queue, or the reverse [Certain].

**Common wrong turn here:** expecting O(1) for every operation (not possible with queue operations alone).

## 5. Redundancy
> The two-queue pop moves n − 1 elements every time pop or top is called, though rotating once at push time keeps the newest element at the front so pop and top become O(1).

**Common wrong turn here:** not saying which operation pays the O(n).

## 6. Tool and invariant
> The single queue's front-to-back order equals the stack's top-to-bottom order; push appends x and rotates the previous n elements behind it.

**Common wrong turn here:** rotating n times instead of n − 1, which undoes the push.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. q = deque().
2. push: append x, then move the old size elements from front to back.
3. pop: popleft; top: q[0]; empty: not q.

| Input | Expected | What it catches |
|---|---|---|
| `ops = ["MyStack", "push", "push", "top", "pop", "empty"], args = [[], [1], [2], [], [], []]` | `[None, None, None, 2, 2, False]` | the ordinary case |
| `ops = ["MyStack", "push", "pop", "empty"], args = [[], [5], [], []]` | `[None, None, 5, True]` | push then pop |
| `ops = ["MyStack", "push", "push", "push", "pop", "top"], args = [[], [1], [2], [3], [], []]` | `[None, None, None, None, 3, 2]` | top after a pop |
| `ops = ["MyStack", "empty"], args = [[], []]` | `[None, True]` | empty at start |

**Common wrong turn here:** no 'top after pop' test.

## If you got stuck
- **At step 3:** a comprehension gap. Trace the queue contents after each push in the third test.
- **At step 5:** the real algorithmic difficulty. Which operation should pay for reordering?
- **At step 7:** an implementation problem. Rotate exactly the old size.
