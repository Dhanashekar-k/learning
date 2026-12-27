# 706. Design HashMap: solutions

[LeetCode 706](https://leetcode.com/problems/design-hashmap/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** A list of pairs, scanned every time.

**Complexity.** Time O(n) per call, space O(n) [Certain].

```python
class MyHashMap:
    def __init__(self):
        self.pairs = []

    def put(self, key: int, value: int) -> None:
        for p in self.pairs:
            if p[0] == key:
                p[1] = value
                return
        self.pairs.append([key, value])

    def get(self, key: int) -> int:
        for k, v in self.pairs:
            if k == key:
                return v
        return -1

    def remove(self, key: int) -> None:
        self.pairs = [p for p in self.pairs if p[0] != key]
```

## Approach 1: Separate chaining
**Idea.** A fixed array of buckets indexed by key % B. Hashing is taught on Day 3.

**Why it works.** Every operation on key touches only bucket key % B, and the invariant "each key appears at most once, in its own bucket" is kept by overwrite-or-append and by removal [Certain]. With B = 1009 and at most 10^4 keys the average bucket has about 10 entries [Likely].

**Complexity.** Time O(1 + n/B) per call on average, space O(n + B) [Certain].

```python
class MyHashMap:
    B = 1009

    def __init__(self):
        self.buckets = [[] for _ in range(self.B)]

    def put(self, key: int, value: int) -> None:
        bucket = self.buckets[key % self.B]
        for p in bucket:
            if p[0] == key:
                p[1] = value
                return
        bucket.append([key, value])

    def get(self, key: int) -> int:
        for k, v in self.buckets[key % self.B]:
            if k == key:
                return v
        return -1

    def remove(self, key: int) -> None:
        bucket = self.buckets[key % self.B]
        for i, p in enumerate(bucket):
            if p[0] == key:
                bucket[i] = bucket[-1]
                bucket.pop()
                return
```

## Approach 2: Direct addressing
**Idea.** Keys are bounded by 10^6, so an array of size 10^6 + 1 with −1 for "absent" works.

**Why it works.** Each key has its own slot [Certain].

**Complexity.** Time O(1) per call, space O(10^6) [Certain].

```python
class MyHashMap:
    def __init__(self):
        self.a = [-1] * (10 ** 6 + 1)

    def put(self, key: int, value: int) -> None:
        self.a[key] = value

    def get(self, key: int) -> int:
        return self.a[key]

    def remove(self, key: int) -> None:
        self.a[key] = -1
```

## Interview choice
Approach 1 [Likely]: it is what the question is testing; mention Approach 2 and its memory cost.
