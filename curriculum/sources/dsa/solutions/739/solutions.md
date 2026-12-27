# 739. Daily Temperatures: solutions

[LeetCode 739](https://leetcode.com/problems/daily-temperatures/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** For each day, scan right for the first warmer day.

**Complexity.** Time O(n^2), space O(1) beyond the output [Certain].

```python
class Solution:
    def dailyTemperatures(self, temperatures: List[int]) -> List[int]:
        n = len(temperatures)
        ans = [0] * n
        for i in range(n):
            for j in range(i + 1, n):
                if temperatures[j] > temperatures[i]:
                    ans[i] = j - i
                    break
        return ans
```

## Approach 1: Monotonic stack of waiting days
**Idea.** Keep unanswered days on a stack; a warmer day answers them from the top. Taught on Day 9.

**Why it works.** Invariant: the stack holds, bottom to top, the days not yet answered, with non-increasing temperatures (a warmer day would have answered the ones below it). A new day i is the first warmer day for exactly the stack entries colder than it, and they sit at the top. Each index is pushed and popped at most once [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def dailyTemperatures(self, temperatures: List[int]) -> List[int]:
        ans = [0] * len(temperatures)
        st = []
        for i, t in enumerate(temperatures):
            while st and temperatures[st[-1]] < t:
                j = st.pop()
                ans[j] = i - j
            st.append(i)
        return ans
```

## Approach 2: Right to left, jumping along answers
**Idea.** Process days from the right; to find day i's answer, start at i + 1 and jump by the answers already computed (`j += ans[j]`) until a warmer day is found or a 0 answer ends the chain.

**Why it works.** If day j is not warmer than day i, no day between j and j + ans[j] is warmer than day j, hence none is warmer than day i, so jumping skips only impossible days. A 0 answer at a colder day means nothing to its right is warmer than it or than day i [Certain].

**Complexity.** Time O(n) amortised, space O(1) beyond the output [Certain]. No stack at all.

```python
class Solution:
    def dailyTemperatures(self, temperatures: List[int]) -> List[int]:
        n = len(temperatures)
        ans = [0] * n
        for i in range(n - 2, -1, -1):
            j = i + 1
            while temperatures[j] <= temperatures[i]:
                if ans[j] == 0:
                    j = -1
                    break
                j += ans[j]
            if j != -1:
                ans[i] = j - i
        return ans
```

## Approach 3: Next index of every temperature
**Idea.** Scan from the right keeping `nxt[t]`, the nearest index to the right with temperature t (only 71 values). Day i's answer is the minimum of `nxt[t]` over t above its temperature.

**Why it works.** The first warmer day is the nearest index among all temperatures greater than today's, and `nxt` holds exactly those nearest indices [Certain].

**Complexity.** Time O(71·n), space O(71) [Certain]. Uses the small value range; slower than Approach 1 in practice.

```python
class Solution:
    def dailyTemperatures(self, temperatures: List[int]) -> List[int]:
        n = len(temperatures)
        INF = n + 1
        nxt = [INF] * 102
        ans = [0] * n
        for i in range(n - 1, -1, -1):
            t = temperatures[i]
            best = min(nxt[t + 1:])
            if best != INF:
                ans[i] = best - i
            nxt[t] = i
        return ans
```

## Interview choice
Approach 1 [Likely]: it is the canonical "next greater element" stack, and the amortised argument (each index pushed and popped once) is what interviewers listen for. Approach 2 is a good follow-up answer for O(1) extra space.
