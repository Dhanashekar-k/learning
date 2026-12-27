# 127. Word Ladder: model 7-step loop

[LeetCode 127](https://leetcode.com/problems/word-ladder/) · Day 28, coverage set · Tools allowed: Days 1 to 28 (BFS over an implicit graph, Day 23; hashing, Day 3).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Word length up to 10; up to 5000 words, all distinct and of the same length; beginWord need not be in the list [Likely].
- Building neighbours by comparing all pairs is O(N^2·L) = 2.5·10^8: too slow. Generating neighbours by wildcard patterns is O(N·L^2) [Certain].

**Common wrong turn here:** DFS, which finds a ladder but not the shortest.

## 2. Contract
- **Input:** `beginWord`, `endWord`, `wordList`.
- **Output:** the number of words in the shortest sequence from beginWord to endWord, changing one letter at a time, where every word after the first is in the list; 0 if impossible [Certain].
- **Edge cases the output must handle:**
  - endWord not in the list (0);
  - beginWord one change from endWord (2);
  - beginWord itself in the list.

**Common wrong turn here:** counting transformations (edges) instead of words.

## 3. Brute force
BFS where the neighbours of a word are found by comparing it with every list word letter by letter. Time O(N^2·L), space O(N) [Certain].

**Common wrong turn here:** rebuilding the neighbour list for a word every time it is reached.

## 4. Target complexity
O(N·L^2) (each word has L patterns, each pattern costs O(L) to build) [Certain].

**Common wrong turn here:** trying all 26 letters at every position without a set of remaining words (fine, O(N·26·L^2), but say it).

## 5. Redundancy
> Comparing every pair of words rediscovers neighbours one pair at a time, though words that differ in one position share a wildcard pattern like `h*t`, so grouping words by pattern lists every neighbour directly.

**Common wrong turn here:** "pairs are many" without the pattern buckets.

## 6. Tool and invariant
> BFS from beginWord in levels; neighbours come from pattern buckets (`word[:i] + "*" + word[i+1:]`), and each bucket is emptied after use so no word is enqueued twice; the level at which endWord is dequeued is the answer.

**Common wrong turn here:** forgetting to mark words visited when enqueued.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. If endWord is not in the list, return 0; build pattern → words buckets.
2. BFS by levels from beginWord, starting at 1.
3. For each pattern of the current word, enqueue unvisited words in its bucket; return the level when endWord appears.

| Input | Expected | What it catches |
|---|---|---|
| `beginWord = "hit", endWord = "cog", wordList = ["hot", "dot", "dog", "lot", "log", "cog"]` | `5` | the ordinary case |
| `beginWord = "hit", endWord = "cog", wordList = ["hot", "dot", "dog", "lot", "log"]` | `0` | endWord missing |
| `beginWord = "a", endWord = "c", wordList = ["a", "b", "c"]` | `2` | one step |
| `beginWord = "hot", endWord = "dog", wordList = ["hot", "dog"]` | `0` | no bridge |
| `beginWord = "ab", endWord = "cd", wordList = ["ad", "cd"]` | `3` | two steps |

**Common wrong turn here:** no test where endWord is missing.

## If you got stuck
- **At step 3:** a comprehension gap. Write the ladder for the first test.
- **At step 5:** the real algorithmic difficulty. Group words by one-letter wildcards to find neighbours fast.
- **At step 7:** an implementation problem. Count words, not steps; mark on enqueue.
