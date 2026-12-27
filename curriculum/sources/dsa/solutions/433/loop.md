# 433. Minimum Genetic Mutation: model 7-step loop

[LeetCode 433](https://leetcode.com/problems/minimum-genetic-mutation/) · Day 23, optional · Tools allowed: Days 1 to 23 (BFS shortest paths, Day 23)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Genes have length 8 over A, C, G, T; bank has at most 10 entries [Likely].
- BFS over the bank is tiny: at most 10 states × 24 neighbours [Certain].

**Common wrong turn here:** greedily mutating toward the target letter by letter (a needed intermediate may not be in the bank).

## 2. Contract
- **Input:** startGene, endGene, `bank`.
- **Output:** the minimum number of single-letter mutations through bank genes, or −1 [Certain].
- **Edge cases the output must handle:**
  - endGene not in the bank (−1);
  - empty bank;
  - start equals end (0 here) [Unclear].

**Common wrong turn here:** requiring the start gene to be in the bank.

## 3. Brute force
DFS over all simple paths through the bank, keeping the shortest. Time O(b! · b · L) in the worst case, space O(b) [Certain].

**Common wrong turn here:** no visited set on the current path, which loops.

## 4. Target complexity
O(b · L · 4) with BFS [Certain].

**Common wrong turn here:** nothing needed beyond BFS at this size.

## 5. Redundancy
> DFS explores every path though only the first time a gene is reached matters for the minimum, which BFS guarantees by visiting genes in order of distance.

**Common wrong turn here:** not naming BFS order.

## 6. Tool and invariant
> BFS dequeues genes in nondecreasing distance from start; a gene is marked when enqueued, so its first distance is its shortest.

**Common wrong turn here:** marking on dequeue, which enqueues duplicates.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. valid = set(bank); queue (start, 0).
2. Try all 3 × 8 one-letter changes that are in valid and unseen.
3. Return the distance on reaching end, else −1.

| Input | Expected | What it catches |
|---|---|---|
| `startGene = "AACCGGTT", endGene = "AACCGGTA", bank = ["AACCGGTA"]` | `1` | one step |
| `startGene = "AACCGGTT", endGene = "AAACGGTA", bank = ["AACCGGTA", "AACCGCTA", "AAACGGTA"]` | `2` | two steps |
| `startGene = "AACCGGTT", endGene = "AACCGGTA", bank = []` | `-1` | empty bank |
| `startGene = "AAAACCCC", endGene = "AACCCCCC", bank = ["AAACCCCC", "AACCCCCC"]` | `2` | chain |

**Common wrong turn here:** no empty-bank test.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the bank genes as a graph for the second test.
- **At step 5:** the real algorithmic difficulty. Which search finds the fewest steps first?
- **At step 7:** an implementation problem. Mark genes when enqueued.
