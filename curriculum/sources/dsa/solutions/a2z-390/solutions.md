# Implement Stack using Arrays: solutions

[Implement Stack using Arrays (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/implement-stack-using-array/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Rebuild a tuple on every call.

**Complexity.** Time O(n) per call, space O(n) [Certain].

```python
class MyStack:
    def __init__(self):
        self.t = ()

    def push(self, x: int) -> None:
        self.t = self.t + (x,)

    def pop(self) -> int:
        if not self.t:
            return -1
        x = self.t[-1]
        self.t = self.t[:-1]
        return x
```

## Approach 1: Array with a top index
**Idea.** Write and read at one end only. Taught on Day 8.

**Why it works.** The invariant arr[0..top − 1] = stack contents holds after every push and pop, so pop returns the latest remaining push [Certain].

**Complexity.** Time O(1) amortised per call, space O(n) [Certain].

```python
class MyStack:
    def __init__(self):
        self.arr = []
        self.top = 0

    def push(self, x: int) -> None:
        if self.top == len(self.arr):
            self.arr.append(x)
        else:
            self.arr[self.top] = x
        self.top += 1

    def pop(self) -> int:
        if self.top == 0:
            return -1
        self.top -= 1
        return self.arr[self.top]
```

## Interview choice
Approach 1 [Likely]; mention a fixed capacity and overflow handling if the interviewer wants a bounded array.
