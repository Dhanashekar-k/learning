# 1436. Destination City: model 7-step loop

[LeetCode 1436](https://leetcode.com/problems/destination-city/) · Day 48 (live mock warm-up) · Tools allowed: Days 1 to 48 (hash sets, Day 3).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ len(paths) ≤ 100; city names up to 10 characters; the paths form a single line with no loops [Likely].
- A set of sources makes it O(n) [Certain].

**Common wrong turn here:** following the chain from an arbitrary start, which needs the start city first.

## 2. Contract
- **Input:** `paths[i] = [from, to]`.
- **Output:** the city with no outgoing path (guaranteed unique) [Certain].
- **Edge cases the output must handle:**
  - one path;
  - paths given out of order;
  - names that are prefixes of each other.

**Common wrong turn here:** returning the last pair's destination.

## 3. Brute force
For each destination, scan all paths to check it never appears as a source. Time O(n^2), space O(1) [Certain].

**Common wrong turn here:** checking destinations against destinations.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** sorting the paths.

## 5. Redundancy
> Scanning all paths for each destination repeats the same source lookups, though a set of all sources answers "is this a source?" in O(1).

**Common wrong turn here:** "scans repeat" without naming the set of sources.

## 6. Tool and invariant
> The destination is the unique `to` value that is not in the set of `from` values.

**Common wrong turn here:** building the set from `to` values.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `sources = {a for a, _ in paths}`.
2. Return the first `b` not in sources.
3. (Guaranteed to exist.)

| Input | Expected | What it catches |
|---|---|---|
| `paths = [["London", "New York"], ["New York", "Lima"], ["Lima", "Sao Paulo"]]` | `"Sao Paulo"` | the ordinary case |
| `paths = [["B", "C"], ["D", "B"], ["C", "A"]]` | `"A"` | out of order |
| `paths = [["A", "Z"]]` | `"Z"` | one path |
| `paths = [["ab", "a"], ["abc", "ab"]]` | `"a"` | prefix names |
| `paths = [["x", "y"], ["y", "z"], ["w", "x"]]` | `"z"` | start listed last |

**Common wrong turn here:** no out-of-order test.

## If you got stuck
- **At step 3:** a comprehension gap. Which city in the first test has no outgoing path?
- **At step 5:** the real algorithmic difficulty here is small: a set of sources.
- **At step 7:** an implementation problem. Build the set from the first element of each pair.
