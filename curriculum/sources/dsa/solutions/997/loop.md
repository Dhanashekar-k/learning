# 997. Find the Town Judge: model 7-step loop

[LeetCode 997](https://leetcode.com/problems/find-the-town-judge/) · Day 24, optional · Tools allowed: Days 1 to 24 (adjacency lists, cycle detection and topological order, Day 24)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 1000, trust pairs up to 10^4, all pairs distinct [Likely].
- One pass over the pairs, O(n + t) [Certain].

**Common wrong turn here:** checking only in-degree (the judge must also trust nobody).

## 2. Contract
- **Input:** n, `trust` pairs [a, b] meaning a trusts b.
- **Output:** the judge's label or −1 [Certain].
- **Edge cases the output must handle:**
  - n = 1 with no pairs (1);
  - the candidate trusts someone (−1);
  - two people with high in-degree.

**Common wrong turn here:** returning 0 when there is no judge.

## 3. Brute force
For each person c, check that c trusts nobody and that everyone else trusts c. Time O(n² · t) as written, space O(1) [Certain].

**Common wrong turn here:** including c when checking 'everyone else'.

## 4. Target complexity
O(n + t) [Certain].

**Common wrong turn here:** nothing faster: every pair is read.

## 5. Redundancy
> Each candidate check rescans all pairs, though in-degree minus out-degree per person summarises the pairs once, and only the judge reaches n − 1.

**Common wrong turn here:** not naming the score.

## 6. Tool and invariant
> score[p] = in-degree − out-degree; the judge has score n − 1, and nobody else can, because that needs n − 1 trusters and no outgoing trust.

**Common wrong turn here:** tracking in-degree alone.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. score = [0] · (n + 1).
2. For each [a, b]: score[a] −= 1, score[b] += 1.
3. Return the p with score n − 1, else −1.

| Input | Expected | What it catches |
|---|---|---|
| `n = 2, trust = [[1, 2]]` | `2` | the ordinary case |
| `n = 3, trust = [[1, 3], [2, 3]]` | `3` | two trusters |
| `n = 3, trust = [[1, 3], [2, 3], [3, 1]]` | `-1` | judge trusts someone |
| `n = 1, trust = []` | `1` | one person |

**Common wrong turn here:** no n = 1 test.

## If you got stuck
- **At step 3:** a comprehension gap. Count in and out degrees in the third test.
- **At step 5:** the real algorithmic difficulty. What single number separates the judge?
- **At step 7:** an implementation problem. Watch the n = 1 case.
