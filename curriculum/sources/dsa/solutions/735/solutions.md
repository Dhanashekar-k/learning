# 735. Asteroid Collision: solutions

[LeetCode 735](https://leetcode.com/problems/asteroid-collision/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Find the first adjacent pair (right-mover, left-mover), resolve it, repeat until none is left.

**Complexity.** Time O(n^2): up to n passes of O(n), plus O(n) list deletions; space O(n) [Certain].

```python
class Solution:
    def asteroidCollision(self, asteroids: List[int]) -> List[int]:
        a = list(asteroids)
        changed = True
        while changed:
            changed = False
            for i in range(len(a) - 1):
                if a[i] > 0 > a[i + 1]:
                    if a[i] > -a[i + 1]:
                        del a[i + 1]
                    elif a[i] < -a[i + 1]:
                        del a[i]
                    else:
                        del a[i:i + 2]
                    changed = True
                    break
        return a
```

## Approach 1: Stack of survivors
**Idea.** Process left to right; the stack is the current state of everything processed. A right-mover is pushed. A left-mover pops smaller right-movers off the top, then ties, dies, or is pushed. Stacks are taught on Day 8.

**Why it works.** Invariant: the stack never contains a right-mover followed (higher up) by a left-mover, so nothing inside it will collide. A new left-mover meets the right-movers nearest to it first, which are exactly the top of the stack, in the order they would really collide. A new right-mover cannot meet anything already processed (all of it is to its left and either moves left or moves right at the same speed) [Certain].

**Complexity.** Time O(n): each asteroid is pushed at most once and popped at most once. Space O(n) for the stack [Certain].

```python
class Solution:
    def asteroidCollision(self, asteroids: List[int]) -> List[int]:
        st = []
        for a in asteroids:
            if a > 0:
                st.append(a)
                continue
            while st and 0 < st[-1] < -a:
                st.pop()
            if st and st[-1] == -a:
                st.pop()
            elif not st or st[-1] < 0:
                st.append(a)
        return st
```

## Approach 2: The input list as the stack
**Idea.** Same algorithm, but the stack lives in the first `top` slots of a copy of the input (a write pointer), so no second list grows. Read and write pointers are taught on Day 4.

**Why it works.** The write region `a[:top]` plays the stack's role and has the same invariant; `top` never passes the read index, so unread asteroids are never overwritten [Certain].

**Complexity.** Time O(n), extra space O(1) beyond the copy (on an in-place-allowed variant, no copy at all) [Certain]. Mostly useful to show you understand that the stack is just a prefix.

```python
class Solution:
    def asteroidCollision(self, asteroids: List[int]) -> List[int]:
        a = list(asteroids)
        top = 0
        for x in a:
            alive = True
            while alive and x < 0 and top > 0 and a[top - 1] > 0:
                if a[top - 1] < -x:
                    top -= 1
                    continue
                if a[top - 1] == -x:
                    top -= 1
                alive = False
            if alive:
                a[top] = x
                top += 1
        return a[:top]
```

## Interview choice
Approach 1 [Likely]. The stack is the expected tool, and the amortised argument ("each asteroid is pushed once and popped at most once, so O(n) despite the inner loop") is what the interviewer listens for. Mention Approach 2 only if asked about memory.
