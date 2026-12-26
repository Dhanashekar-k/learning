# Coverage lesson: implementing stacks and queues

*New (Dec 2026). Covers Striver A2Z step 11, "Implementation". Attempt each "Before you read" box first.*

Python gives you `list` (a stack) and `collections.deque` (a queue). Interviews still ask you to build them, because building one exposes whether you know its invariant and its costs.

## 1. A stack on an array

> **Before you read.** A fixed-capacity array and an integer `top`. Write push, pop and peek, and say what `top` means.

**Invariant:** `top` is the number of elements; they occupy `a[0..top-1]`, the most recent at `a[top-1]`.

```python
class ArrayStack:
    def __init__(self, cap):
        self.a = [None] * cap
        self.top = 0                      # number of elements
    def push(self, x):
        if self.top == len(self.a):
            raise OverflowError("stack full")
        self.a[self.top] = x
        self.top += 1
    def pop(self):
        if self.top == 0:
            raise IndexError("pop from empty stack")
        self.top -= 1
        x, self.a[self.top] = self.a[self.top], None
        return x
    def peek(self):
        if self.top == 0:
            raise IndexError("peek at empty stack")
        return self.a[self.top - 1]
```

All operations O(1). A growable version doubles the array when full; each element is copied O(1) times on average, so push is amortised O(1) (that is what `list.append` does).

## 2. A queue on an array (circular buffer)

> **Before you read.** Why is "append at the end, delete at index 0" a bad queue? Fix it with two indices and wrap-around.

Deleting at index 0 shifts every element, O(n). Instead keep `head` (the front) and `size`; the back is at `(head + size) % cap`.

**Invariant:** the elements are `a[head], a[head+1], ..., a[head+size-1]`, indices taken modulo the capacity.

```python
class ArrayQueue:
    def __init__(self, cap):
        self.a = [None] * cap
        self.head = 0
        self.size = 0
    def push(self, x):
        if self.size == len(self.a):
            raise OverflowError("queue full")
        self.a[(self.head + self.size) % len(self.a)] = x
        self.size += 1
    def pop(self):
        if self.size == 0:
            raise IndexError("pop from empty queue")
        x, self.a[self.head] = self.a[self.head], None
        self.head = (self.head + 1) % len(self.a)
        self.size -= 1
        return x
```

Keeping `size` (rather than only `head` and `tail`) avoids the classic ambiguity where `head == tail` could mean empty or full.

## 3. On linked nodes

A stack is a singly linked list where you push and pop at the head. A queue needs both ends: push at the tail, pop at the head, so keep a `tail` pointer. The trap is the last element: popping it must also reset `tail`.

```python
class Node:
    __slots__ = ("val", "next")
    def __init__(self, val, next=None):
        self.val, self.next = val, next

class LinkedQueue:
    def __init__(self):
        self.head = self.tail = None
    def push(self, x):
        node = Node(x)
        if self.tail is None:
            self.head = self.tail = node
        else:
            self.tail.next = node
            self.tail = node
    def pop(self):
        if self.head is None:
            raise IndexError("pop from empty queue")
        node = self.head
        self.head = node.next
        if self.head is None:
            self.tail = None              # the queue is empty again
        return node.val
```

## 4. A queue from two stacks (LeetCode 232)

> **Before you read.** You have two stacks and nothing else. Make a queue whose operations are O(1) on average.

`inbox` receives pushes. `outbox` serves pops in reverse order of `inbox`. Move everything from `inbox` to `outbox` only when `outbox` is empty.

**Invariant:** the queue, front to back, is `reversed(outbox) + inbox`.

```python
class TwoStackQueue:
    def __init__(self):
        self.inbox, self.outbox = [], []
    def push(self, x):
        self.inbox.append(x)
    def pop(self):
        if not self.outbox:
            while self.inbox:
                self.outbox.append(self.inbox.pop())
        return self.outbox.pop()
    def peek(self):
        if not self.outbox:
            while self.inbox:
                self.outbox.append(self.inbox.pop())
        return self.outbox[-1]
```

**Why amortised O(1):** each element is pushed onto `inbox` once, moved once and popped from `outbox` once, so n operations cost O(n) in total even though a single pop can cost O(n). Say "amortised", and say which operation is occasionally slow.

## 5. A stack from queues (LeetCode 225)

With one queue: after pushing x, rotate the queue `size - 1` times (pop from the front, push to the back) so that x is at the front. Push is O(n), pop is O(1). There is no amortised trick here; say which operation you chose to make expensive and why.

## Traps

- Forgetting to reset `tail` when a linked queue becomes empty: the next push links onto a node that is no longer in the queue.
- In the two-stack queue, moving elements on every pop instead of only when `outbox` is empty: that breaks the order and the amortised bound.
- Calling `list.pop(0)` a queue: it is O(n). Use `deque.popleft()`.

## Practice

Today's Striver A2Z bank (implement stack using arrays, queue using arrays, stack and queue using linked lists). Then, from a blank editor, LeetCode 232 and 225, stating the invariant first.
