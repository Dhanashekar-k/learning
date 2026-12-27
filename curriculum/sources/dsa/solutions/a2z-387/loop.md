# Implement Queue using Arrays: model 7-step loop

[Implement Queue using Arrays (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/implement-queue-using-array/1) · Day 8, optional · Tools allowed: Days 1 to 8 (stacks, Day 8); ring buffers are reviewed again on Day 45

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Interface chosen here: class `MyQueue` with `push(x)` and `pop()` returning the front value or −1 when empty [Unclear].

## 1. Constraints
- Up to 10^5 calls [Unclear].
- O(1) per operation with head and tail indices [Certain].

**Common wrong turn here:** list.pop(0), which shifts every element.

## 2. Contract
- **Input:** a sequence of push and pop calls.
- **Output:** pop returns the oldest value still present, or −1 [Certain].
- **Edge cases the output must handle:**
  - pop on empty;
  - interleaved pushes and pops;
  - emptying and refilling.

**Common wrong turn here:** popping from the back (that is a stack).

## 3. Brute force
Python list with pop(0). Time O(n) per pop, space O(n) [Certain].

**Common wrong turn here:** pushing at index 0 and popping at the end without noticing the cost.

## 4. Target complexity
O(1) amortised per operation [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> pop(0) shifts every remaining value one slot left, though a head index can simply move forward past the removed value.

**Common wrong turn here:** not naming the head index.

## 6. Tool and invariant
> arr[head..len − 1] holds the queue front to back; push appends; pop reads arr[head] and advances head (compacting occasionally to bound memory).

**Common wrong turn here:** never reclaiming the consumed prefix, which leaks memory on long runs.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. arr = [], head = 0.
2. push appends; pop returns −1 if head == len(arr), else arr[head] and head += 1.
3. Compact when head passes half the list.

| Input | Expected | What it catches |
|---|---|---|
| `ops = ["MyQueue", "push", "push", "pop", "push", "pop"], args = [[], [2], [3], [], [4], []]` | `[None, None, None, 2, None, 3]` | the ordinary case |
| `ops = ["MyQueue", "pop"], args = [[], []]` | `[None, -1]` | empty pop |
| `ops = ["MyQueue", "push", "pop", "pop", "push", "pop"], args = [[], [1], [], [], [5], []]` | `[None, None, 1, -1, None, 5]` | refill |
| `ops = ["MyQueue", "push", "push", "push", "pop", "pop", "pop"], args = [[], [7], [8], [9], [], [], []]` | `[None, None, None, None, 7, 8, 9]` | first in, first out |

**Common wrong turn here:** no refill test.

## If you got stuck
- **At step 3:** a comprehension gap. Trace the first test.
- **At step 5:** the real algorithmic difficulty. What does pop(0) cost and why?
- **At step 7:** an implementation problem. Compact so memory stays proportional to the live size.
