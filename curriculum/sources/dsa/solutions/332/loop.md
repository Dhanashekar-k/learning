# 332. Reconstruct Itinerary: model 7-step loop

[LeetCode 332](https://leetcode.com/problems/reconstruct-itinerary/) · Day 42, coverage set · Tools allowed: Days 1 to 42 (Eulerian paths with Hierholzer's algorithm, Day 40 coverage).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ tickets ≤ 300; airports are three uppercase letters; at least one valid itinerary from "JFK" uses every ticket [Likely].
- Backtracking can be exponential on adversarial inputs; Hierholzer's algorithm is O(E log E) [Certain].

**Common wrong turn here:** greedily taking the smallest destination and never backtracking, which can strand unused tickets.

## 2. Contract
- **Input:** `tickets = [from, to]`.
- **Output:** the itinerary starting at "JFK" that uses every ticket exactly once and is lexicographically smallest as a list of airports [Certain].
- **Edge cases the output must handle:**
  - a dead end reached early by the smallest choice;
  - duplicate tickets;
  - one ticket.

**Common wrong turn here:** dropping duplicate tickets.

## 3. Brute force
DFS from "JFK" trying destinations in sorted order, using each ticket once, undoing on failure; the first complete path is the answer. Time exponential in the worst case, space O(E) [Certain].

**Common wrong turn here:** marking airports visited instead of tickets.

## 4. Target complexity
O(E log E) [Certain].

**Common wrong turn here:** generating all permutations of tickets.

## 5. Redundancy
> Backtracking undoes and retries dead ends, though in an Eulerian path the only dead end is the final airport, so walking smallest-first and appending airports when they run out of tickets (post-order) builds the reversed answer without undoing anything.

**Common wrong turn here:** "backtracking repeats" without the post-order insight.

## 6. Tool and invariant
> Hierholzer: from the current airport, repeatedly take its smallest unused ticket; when an airport has no tickets left, append it to the route; the reversed route is the smallest Eulerian path.

**Common wrong turn here:** appending airports when entering them instead of when leaving.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Adjacency lists sorted in reverse (so `pop()` gives the smallest).
2. Iterative stack from "JFK": while the top has tickets, push its smallest destination; else pop it into the route.
3. Return the reversed route.

| Input | Expected | What it catches |
|---|---|---|
| `tickets = [["MUC", "LHR"], ["JFK", "MUC"], ["SFO", "SJC"], ["LHR", "SFO"]]` | `["JFK", "MUC", "LHR", "SFO", "SJC"]` | a single chain |
| `tickets = [["JFK", "SFO"], ["JFK", "ATL"], ["SFO", "ATL"], ["ATL", "JFK"], ["ATL", "SFO"]]` | `["JFK", "ATL", "JFK", "SFO", "ATL", "SFO"]` | the ordinary case |
| `tickets = [["JFK", "KUL"], ["JFK", "NRT"], ["NRT", "JFK"]]` | `["JFK", "NRT", "JFK", "KUL"]` | the smallest choice is a dead end |
| `tickets = [["JFK", "AAA"]]` | `["JFK", "AAA"]` | one ticket |
| `tickets = [["JFK", "BBB"], ["BBB", "JFK"], ["JFK", "BBB"]]` | `["JFK", "BBB", "JFK", "BBB"]` | duplicate tickets |

**Common wrong turn here:** no dead-end test.

## If you got stuck
- **At step 3:** a comprehension gap. Why can't the third test start JFK → KUL?
- **At step 5:** the real algorithmic difficulty. Build the route in post-order so dead ends land at the end.
- **At step 7:** an implementation problem. Reverse-sorted lists and pop; reverse the route at the end.
