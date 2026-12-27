# 134. Gas Station: solutions

[LeetCode 134](https://leetcode.com/problems/gas-station/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

LeetCode guarantees a unique answer when one exists. The checker also feeds inputs with several valid starts and accepts any valid start there.

## Brute force
**Idea.** Simulate from every start.

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def canCompleteCircuit(self, gas: List[int], cost: List[int]) -> int:
        n = len(gas)
        for s in range(n):
            tank = 0
            for k in range(n):
                i = (s + k) % n
                tank += gas[i] - cost[i]
                if tank < 0:
                    break
            else:
                return s
        return -1
```

## Approach 1: One pass with restart
**Idea.** Restart after any station where the tank goes negative. Greedy is taught on Day 32.

**Why it works.** Let P[i] be the prefix sums of gas − cost, with P[−1] = 0. Invariant: tank = P[i] − P[start − 1], and P[start − 1] is the minimum of P over −1..i. The tank goes negative exactly when P[i] drops below that minimum, and then i becomes the new minimum and start = i + 1, so the invariant holds. At the end P[start − 1] is the global minimum, and Approach 2 shows that starting right after the global minimum works when the total is ≥ 0. (start never reaches n then: a reset at i = n − 1 would mean P[n − 1] < 0, a negative total.) [Certain]

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def canCompleteCircuit(self, gas: List[int], cost: List[int]) -> int:
        if sum(gas) < sum(cost):
            return -1
        start = tank = 0
        for i in range(len(gas)):
            tank += gas[i] - cost[i]
            if tank < 0:
                start, tank = i + 1, 0
        return start
```

## Approach 2: Start after the minimum prefix sum
**Idea.** Let P be the prefix sums of gas − cost; start just after the index where P is smallest.

**Why it works.** Starting at s, the tank after reaching station i is P[i] − P[s − 1] (with wrap-around adding the total). If P[s − 1] is the global minimum and the total is ≥ 0, every such value is ≥ 0, so the loop never runs dry [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def canCompleteCircuit(self, gas: List[int], cost: List[int]) -> int:
        total = low = 0
        start = 0
        for i in range(len(gas)):
            total += gas[i] - cost[i]
            if total < low:
                low, start = total, i + 1
        return start % len(gas) if total >= 0 else -1
```

## Interview choice
Approach 1 [Likely]; Approach 2's proof is cleaner, so use it to justify Approach 1 if pressed.
