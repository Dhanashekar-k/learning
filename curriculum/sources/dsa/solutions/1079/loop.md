# 1079. Letter Tile Possibilities: model 7-step loop

[LeetCode 1079](https://leetcode.com/problems/letter-tile-possibilities/) · Test 3, cold · Best tool: backtracking over letter counts, taught on Day 19.

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 to 7 uppercase tiles [Likely].
- All arrangements of all subsets of 7 tiles number at most about 13700 (Σ 7!/(7−r)!); generating them into a set passes, but counting by letter counts avoids duplicates entirely [Certain].

**Common wrong turn here:** permuting tile positions, which counts `AA` twice when two `A`s swap.

## 2. Contract
- **Input:** `tiles`.
- **Output:** the number of distinct non-empty sequences that can be spelled using each tile at most once [Certain].
- **Edge cases the output must handle:**
  - one tile;
  - all tiles equal;
  - all tiles distinct.

**Common wrong turn here:** counting the empty sequence.

## 3. Brute force
Generate every arrangement of every non-empty subset of tile positions, put the strings in a set, return its size. Time O(Σ n!/(n−r)! · n), space likewise [Certain].

**Common wrong turn here:** forgetting to deduplicate.

## 4. Target complexity
Proportional to the number of distinct sequences (the answer) [Certain].

**Common wrong turn here:** expecting a polynomial bound; the answer itself can be thousands.

## 5. Redundancy
> The brute force builds the same string from different copies of a letter, though a sequence is determined by which letter comes next at each step, so branching on distinct letters with remaining counts builds each sequence once.

**Common wrong turn here:** "duplicates appear" without branching on letters instead of tiles.

## 6. Tool and invariant
> DFS over a count table of letters: at each step, for each letter with a positive count, count one new sequence, decrement it, recurse, restore; each distinct sequence corresponds to exactly one path.

**Common wrong turn here:** counting at the leaves only, which misses shorter sequences.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `cnt = Counter(tiles)`.
2. `dfs()`: `total = 0`; for each letter with `cnt > 0`: `cnt −= 1`, `total += 1 + dfs()`, `cnt += 1`.
3. Return `dfs()`.

| Input | Expected | What it catches |
|---|---|---|
| `tiles = "AAB"` | `8` | the ordinary case |
| `tiles = "AAABBC"` | `188` | larger counts |
| `tiles = "V"` | `1` | one tile |
| `tiles = "AB"` | `4` | distinct tiles |
| `tiles = "AAAA"` | `4` | all equal |

**Common wrong turn here:** no all-equal test, where position-based permutation overcounts most.

## If you got stuck
- **At step 3:** a comprehension gap. List the sequences for `"AAB"` by hand.
- **At step 5:** the real algorithmic difficulty. Branch on distinct letters, not tile positions.
- **At step 7:** an implementation problem. Add 1 for the sequence ending at each step, then recurse.
