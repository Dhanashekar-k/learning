# Implement Stack using Arrays: model 7-step loop

[Implement Stack using Arrays (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/implement-stack-using-array/1) · Day 8, optional · Tools allowed: Days 1 to 8 (stacks, Day 8)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Interface chosen here: class `MyStack` with `push(x)` and `pop()` returning the top value or −1 when empty [Unclear].

## 1. Constraints
- Up to 10^5 calls [Unclear].
- O(1) per operation with a top index [Certain].

**Common wrong turn here:** inserting at index 0 of a list, which is O(n) per push.

## 2. Contract
- **Input:** a sequence of push and pop calls.
- **Output:** pop returns the most recently pushed value still present, or −1 [Certain].
- **Edge cases the output must handle:**
  - pop on empty;
  - push after emptying;
  - many pushes then many pops.

**Common wrong turn here:** returning None instead of −1 on an empty pop.

## 3. Brute force
Keep values in an immutable tuple and rebuild it on every push and pop. Time O(n) per operation, space O(n) [Certain].

**Common wrong turn here:** pushing at the front and popping at the back.

## 4. Target complexity
O(1) amortised per operation [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> Rebuilding the container copies every stored value on each call, though a stack only touches its top, so an array with a top index changes one slot per call.

**Common wrong turn here:** not naming the top index.

## 6. Tool and invariant
> arr[0..top − 1] holds the stack bottom to top; push writes at top and increments; pop decrements and reads.

**Common wrong turn here:** decrementing top when it is already 0.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. arr = [], top = 0 (Python list grows on demand).
2. push: write or append at top; top += 1.
3. pop: if top == 0 return −1; top −= 1; return arr[top].

| Input | Expected | What it catches |
|---|---|---|
| `ops = ["MyStack", "push", "push", "pop", "push", "pop", "pop"], args = [[], [2], [3], [], [4], [], []]` | `[None, None, None, 3, None, 4, 2]` | the ordinary case |
| `ops = ["MyStack", "pop"], args = [[], []]` | `[None, -1]` | empty pop |
| `ops = ["MyStack", "push", "pop", "pop", "push", "pop"], args = [[], [1], [], [], [5], []]` | `[None, None, 1, -1, None, 5]` | reuse after empty |
| `ops = ["MyStack", "push", "push", "push", "pop", "pop", "pop"], args = [[], [7], [8], [9], [], [], []]` | `[None, None, None, None, 9, 8, 7]` | last in, first out |

**Common wrong turn here:** no reuse-after-empty test.

## If you got stuck
- **At step 3:** a comprehension gap. Trace the first test.
- **At step 5:** the real algorithmic difficulty. Which end does a stack use?
- **At step 7:** an implementation problem. Guard the empty pop.
