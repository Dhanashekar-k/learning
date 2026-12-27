# Word ladder II: model 7-step loop

[Word Ladder II (LeetCode 126, Striver A2Z item)](https://leetcode.com/problems/word-ladder-ii/) · Day 23, optional · Tools allowed: Days 1 to 23 (BFS shortest paths, Day 23)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Words up to length 5, word list up to 500 (later raised to 1000) [Likely].
- BFS to find distances, then backtracking only along layer-to-next-layer edges keeps the work near the output size [Likely].

**Common wrong turn here:** storing whole paths in the BFS queue (memory explodes on many-path inputs).

## 2. Contract
- **Input:** beginWord, endWord, `wordList`.
- **Output:** every shortest transformation sequence, in any order [Certain].
- **Edge cases the output must handle:**
  - endWord not in the list ([]);
  - several shortest paths;
  - beginWord inside the list.

**Common wrong turn here:** returning only one path.

## 3. Brute force
DFS over all simple paths from beginWord, keeping the shortest ones found. Time exponential, space O(W) [Certain].

**Common wrong turn here:** pruning paths that are equal to the best length (that drops valid answers).

## 4. Target complexity
O(W · L · 26) for the BFS plus the output size for the backtracking [Likely].

**Common wrong turn here:** claiming polynomial total time (the output itself can be exponential).

## 5. Redundancy
> DFS explores paths that are longer than the shortest distance, though BFS layers give each word its distance and only edges from layer d to layer d + 1 can lie on a shortest path.

**Common wrong turn here:** not naming layer-to-next-layer edges.

## 6. Tool and invariant
> Words are removed from the pool when their layer is finished, so parents[w] lists exactly the words one layer closer to beginWord that are adjacent to w.

**Common wrong turn here:** removing a word as soon as it is first seen, which drops other parents in the same layer.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. BFS by layers, recording parents only from the previous layer; remove a layer's words after the layer.
2. Stop after the layer that contains endWord.
3. Backtrack from endWord to beginWord through parents.

| Input | Expected | What it catches |
|---|---|---|
| `beginWord = "hit", endWord = "cog", wordList = ["hot", "dot", "dog", "lot", "log", "cog"]` | `[["hit", "hot", "dot", "dog", "cog"], ["hit", "hot", "lot", "log", "cog"]]` | two shortest paths |
| `beginWord = "hit", endWord = "cog", wordList = ["hot", "dot", "dog", "lot", "log"]` | `[]` | end missing |
| `beginWord = "a", endWord = "c", wordList = ["a", "b", "c"]` | `[["a", "c"]]` | begin in the list |
| `beginWord = "ab", endWord = "ba", wordList = ["aa", "bb", "ba"]` | `[["ab", "aa", "ba"], ["ab", "bb", "ba"]]` | two parents in one layer |

**Common wrong turn here:** no test with two parents in the same layer.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the layers of the first test.
- **At step 5:** the real algorithmic difficulty. Which edges can lie on a shortest path?
- **At step 7:** an implementation problem. Remove words per layer, not per discovery.
