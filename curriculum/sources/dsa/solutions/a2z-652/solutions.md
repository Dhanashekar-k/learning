# Prime factorisation of a Number: solutions

[Prime factorisation of a Number (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/prime-factorisation-of-a-number?category=sieve-of-eratosthenes&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Trial division per query.

**Complexity.** Time O(q · √v), space O(log v) [Certain].

```python
class Solution:
    def primeFactors(self, queries: List[int]) -> List[List[int]]:
        out = []
        for v in queries:
            fs, d = [], 2
            while d * d <= v:
                while v % d == 0:
                    fs.append(d)
                    v //= d
                d += 1
            if v > 1:
                fs.append(v)
            out.append(fs)
        return out
```

## Approach 1: Smallest-prime-factor sieve
**Idea.** Precompute spf, then divide. Taught on Day 36.

**Why it works.** spf[v] divides v, and v / spf[v] has no prime factor smaller than spf[v], so repeated division lists the factors in order [Certain].

**Complexity.** Time O(V log log V + q log V), space O(V) [Certain].

```python
class Solution:
    def primeFactors(self, queries: List[int]) -> List[List[int]]:
        V = max(queries)
        spf = list(range(V + 1))
        p = 2
        while p * p <= V:
            if spf[p] == p:
                for m in range(p * p, V + 1, p):
                    if spf[m] == m:
                        spf[m] = p
            p += 1
        out = []
        for v in queries:
            fs = []
            while v > 1:
                fs.append(spf[v])
                v //= spf[v]
            out.append(fs)
        return out
```

## Interview choice
Approach 1 when there are many queries [Likely].
