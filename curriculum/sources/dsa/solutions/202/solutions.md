# 202. Happy Number: solutions

[LeetCode 202](https://leetcode.com/problems/happy-number/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Run 1000 steps and check whether 1 appears.

**Complexity.** Time O(1000·d) with d digits, space O(1) [Certain]. Correct because after the first step every value is below 1000, so within 1000 further steps a value must repeat (pigeonhole), and a repeat without 1 means 1 never comes.

```python
class Solution:
    def isHappy(self, n: int) -> bool:
        for _ in range(1001):
            if n == 1:
                return True
            n = sum(int(d) ** 2 for d in str(n))
        return n == 1
```

## Approach 1: Hash set of seen values
**Idea.** Remember every value; stop at 1 (happy) or at a repeat (cycle). Sets are taught on Day 3.

**Why it works.** The sequence is deterministic: the value after x is always the same. So the first repeated value starts a cycle that repeats forever; if 1 is not reached before the repeat, it never is (1 maps to itself, so a cycle containing 1 would have stopped at 1) [Certain].

**Complexity.** Time O(log n) for the first step, then O(1) amortised (fewer than about 1000 values below 1000); space O(1) by the same bound [Certain].

```python
class Solution:
    def isHappy(self, n: int) -> bool:
        def nxt(x):
            s = 0
            while x:
                x, d = divmod(x, 10)
                s += d * d
            return s

        seen = set()
        while n != 1 and n not in seen:
            seen.add(n)
            n = nxt(n)
        return n == 1
```

## Approach 2: Fast and slow pointers (Floyd's cycle detection)
**Idea.** Treat the sequence as a linked list; advance `slow` by one step and `fast` by two. They meet inside the cycle; the number is happy exactly when that meeting point is 1. Fast and slow pointers are taught on Day 12.

**Why it works.** Once both pointers are in the cycle, the gap between them shrinks by one per round, so they meet. Every sequence ends in a cycle (1 → 1 counts as a cycle of length 1), and 1 is in the cycle exactly when the number is happy [Certain].

**Complexity.** Time O(log n), space O(1) with no set at all [Certain].

```python
class Solution:
    def isHappy(self, n: int) -> bool:
        def nxt(x):
            s = 0
            while x:
                x, d = divmod(x, 10)
                s += d * d
            return s

        slow, fast = n, nxt(n)
        while fast != 1 and slow != fast:
            slow = nxt(slow)
            fast = nxt(nxt(fast))
        return fast == 1
```

## Approach 3: The known unhappy cycle
**Idea.** Every unhappy number falls into the single cycle 4 → 16 → 37 → 58 → 89 → 145 → 42 → 20 → 4, so iterate until the value is 1 or 4.

**Why it works.** By exhaustive check of all values below 1000 (which every sequence enters after one step), the only cycles are {1} and the 8-cycle containing 4 [Certain: this problem's checker runs every start from 1 to 999 against the brute force]. Reaching 4 therefore proves unhappiness.

**Complexity.** Time O(log n), space O(1) [Certain]. Relies on a fact you must either know or verify; say so if you use it.

```python
class Solution:
    def isHappy(self, n: int) -> bool:
        while n != 1 and n != 4:
            n = sum(int(d) ** 2 for d in str(n))
        return n == 1
```

## Interview choice
Approach 1 first [Likely]: the set makes the "detect a repeat" idea explicit. When asked for O(1) space, give Approach 2 and connect it to linked-list cycle detection. Approach 3 is a curiosity; it shows you understand the structure but relies on an outside fact.
