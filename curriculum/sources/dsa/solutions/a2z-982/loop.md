# Count and say: model 7-step loop

[Count and Say (LeetCode 38, Striver A2Z item)](https://leetcode.com/problems/count-and-say/) · Day 3, optional · Tools allowed: Days 1 to 3 (hash maps, sets and counting, Day 3)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 30 [Likely].
- Term lengths grow by about 1.3× per step (Conway's constant), so term 30 has a few thousand characters [Likely].

**Common wrong turn here:** looking for a formula; each term is produced from the previous one.

## 2. Contract
- **Input:** n.
- **Output:** the n-th term of the sequence starting "1", where each term reads the previous one as (count, digit) runs [Certain].
- **Edge cases the output must handle:**
  - n = 1 ("1");
  - runs of length 3;
  - the largest n.

**Common wrong turn here:** reading digits one at a time instead of in runs.

## 3. Brute force
Recursive: term(n) = say(term(n − 1)), where say builds the result by repeated string concatenation. Time O(Σ term lengths) with extra copying, space O(n) stack [Certain].

**Common wrong turn here:** counting all occurrences of a digit instead of consecutive runs.

## 4. Target complexity
O(total length of all terms) [Certain].

**Common wrong turn here:** memoising terms (each is needed once).

## 5. Redundancy
> Concatenating strings piece by piece copies the growing term, though collecting run pieces in a list and joining once builds each term in linear time.

**Common wrong turn here:** not naming the join.

## 6. Tool and invariant
> To say a term, split it into maximal runs of equal digits and output len(run) followed by the digit for each run.

**Common wrong turn here:** forgetting to flush the final run.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. term = "1".
2. Repeat n − 1 times: replace term with its runs said aloud.
3. Return term.

| Input | Expected | What it catches |
|---|---|---|
| `n = 1` | `"1"` | first term |
| `n = 4` | `"1211"` | the ordinary case |
| `n = 5` | `"111221"` | a run of two |
| `n = 6` | `"312211"` | a run of three |

**Common wrong turn here:** no n = 1 test.

## If you got stuck
- **At step 3:** a comprehension gap. Say '1211' aloud as runs.
- **At step 5:** the real algorithmic difficulty. What does building with += cost in a loop?
- **At step 7:** an implementation problem. Flush the last run.
