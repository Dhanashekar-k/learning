# Implement Queue using Arrays: solutions

[Implement Queue using Arrays (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/implement-queue-using-array/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** List with pop(0).

**Complexity.** Time O(n) per pop, space O(n) [Certain].

```python
class MyQueue:
    def __init__(self):
        self.a = []

    def push(self, x: int) -> None:
        self.a.append(x)

    def pop(self) -> int:
        return self.a.pop(0) if self.a else -1
```

## Approach 1: Array with a moving head
**Idea.** Advance a head index instead of shifting.

**Why it works.** The live queue is always arr[head:], in arrival order; compaction copies only live values and happens after at least as many pops, so it costs O(1) amortised [Certain].

**Complexity.** Time O(1) amortised per call, space O(live size) amortised [Certain].

```python
class MyQueue:
    def __init__(self):
        self.arr = []
        self.head = 0

    def push(self, x: int) -> None:
        self.arr.append(x)

    def pop(self) -> int:
        if self.head == len(self.arr):
            return -1
        x = self.arr[self.head]
        self.head += 1
        if self.head > 32 and self.head * 2 > len(self.arr):
            self.arr = self.arr[self.head:]
            self.head = 0
        return x
```

## Interview choice
Approach 1, or a fixed-size ring buffer if capacity is given [Likely].
