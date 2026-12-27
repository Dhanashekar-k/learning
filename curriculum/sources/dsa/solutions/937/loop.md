# 937. Reorder Data in Log Files: model 7-step loop

[LeetCode 937](https://leetcode.com/problems/reorder-data-in-log-files/) · Test 2, online-assessment style · Best tool: sorting with a composite key and a stable sort, taught on Day 13.

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 100 logs, each up to 100 characters; each log is an identifier, a space, then words that are either all lowercase letters or all digits [Likely].
- Any O(n log n · L) or even O(n^2 · L) approach passes; the task is the ordering rule, not speed [Certain].

**Common wrong turn here:** optimising before pinning down the comparison rule exactly.

## 2. Contract
- **Input:** `logs`, a list of strings.
- **Output:** letter-logs first, sorted by content and then by identifier when contents tie; digit-logs after them in their original order [Certain].
- **Edge cases the output must handle:**
  - two letter-logs with identical content (identifier breaks the tie);
  - one content a prefix of another (`"a"` before `"a b"`);
  - only digit-logs (order unchanged);
  - identifiers that contain digits on a letter-log.

**Common wrong turn here:** classifying a log by its identifier instead of by the first character after it.

## 3. Brute force
Insertion sort with an explicit comparison function implementing the rule. Time O(n^2 · L), space O(n) [Certain].

**Common wrong turn here:** sorting digit-logs too, which breaks their original order.

## 4. Target complexity
O(n log n · L) [Certain].

**Common wrong turn here:** splitting each log on every comparison, repeating work a key function does once.

## 5. Redundancy
> The comparison sort re-parses each log on every comparison, though each log maps once to a key `(0, content, identifier)` for letter-logs or `(1,)` for digit-logs, and a stable sort by that key gives the required order.

**Common wrong turn here:** "sorting is needed" without saying why stability keeps the digit-logs in place.

## 6. Tool and invariant
> Sort by a key that puts every letter-log before every digit-log, orders letter-logs by (content, identifier), and gives all digit-logs the same key, so the stable sort leaves them in input order.

**Common wrong turn here:** giving digit-logs their index as part of the key and then forgetting it on one branch; equal keys plus stability is simpler.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. For each log: `ident, rest = log.split(" ", 1)`.
2. Key is `(0, rest, ident)` if `rest[0]` is a letter, else `(1,)`.
3. Return `sorted(logs, key=key)`.

| Input | Expected | What it catches |
|---|---|---|
| `logs = ["d7 4 0 2", "a1 cat dog", "z2 9 9", "b3 cat ant", "c4 bee"]` | `["c4 bee", "b3 cat ant", "a1 cat dog", "d7 4 0 2", "z2 9 9"]` | the ordinary case |
| `logs = ["b1 abc", "a1 abc"]` | `["a1 abc", "b1 abc"]` | tie on content |
| `logs = ["d2 5 5", "d1 3 3"]` | `["d2 5 5", "d1 3 3"]` | digit-logs keep order |
| `logs = ["x1 a b", "x2 a"]` | `["x2 a", "x1 a b"]` | prefix content sorts first |
| `logs = ["a 1", "b c"]` | `["b c", "a 1"]` | one-letter identifiers |

**Common wrong turn here:** testing without ties, where the identifier rule never fires.

## If you got stuck
- **At step 3:** a comprehension gap. Classify each log in the first test, then order the letter-logs by hand.
- **At step 5:** the real algorithmic difficulty here is small: encode the rule as a key and rely on stability.
- **At step 7:** an implementation problem. Split once on the first space, classify by `rest[0]`.
