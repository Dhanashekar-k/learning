# 721. Accounts Merge: model 7-step loop

[LeetCode 721](https://leetcode.com/problems/accounts-merge/) · Day 25, core · Tools allowed: Days 1 to 25 (union-find, Day 25; hashing, Day 3).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 1000 accounts, each with a name and up to 9 emails [Likely].
- Merging pairs of accounts until nothing changes is O(A^2 · E) per pass and may need many passes; union-find over emails is near-linear in the total number of emails [Certain].

**Common wrong turn here:** merging accounts by name.

## 2. Contract
- **Input:** `accounts`, each `[name, email, ...]`.
- **Output:** one entry per person: the name followed by that person's emails in sorted order; two accounts belong to the same person if they share an email, directly or through a chain; entries in any order [Certain].
- **Edge cases the output must handle:**
  - the same name for different people (separate entries);
  - a chain of accounts linked through different emails;
  - duplicate emails within one account.

**Common wrong turn here:** forgetting transitive merges (A shares with B, B with C).

## 3. Brute force
Keep a list of (name, email set); repeatedly merge any two entries whose sets intersect until a full pass merges nothing; sort each set. Time O(A^3 · E) worst case, space O(A · E) [Certain].

**Common wrong turn here:** merging only once, which misses chains.

## 4. Target complexity
O(N α(N) + N log N) for N emails (the log for sorting the output) [Certain].

**Common wrong turn here:** comparing every pair of accounts even once (O(A^2·E)).

## 5. Redundancy
> Pairwise comparison rediscovers shared emails again and again, though each email only needs to be linked once to the first account that listed it, so union-find on emails (or accounts) builds every chain in one pass.

**Common wrong turn here:** "pairs repeat" without making emails the nodes.

## 6. Tool and invariant
> Union-find over emails: within each account, union every email with the account's first email; afterwards emails with the same root belong to one person, and the name comes from any account containing the root.

**Common wrong turn here:** unioning emails of different accounts that merely share a name.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. For each account: record the name of each email; union each email with the first.
2. Group emails by root.
3. Output `[name] + sorted(group)` for each group.

| Input | Expected | What it catches |
|---|---|---|
| `accounts = [["John", "a@x", "b@x"], ["John", "c@x"], ["John", "b@x", "d@x"], ["Mary", "m@x"]]` | `[["John", "a@x", "b@x", "d@x"], ["John", "c@x"], ["Mary", "m@x"]]` | the ordinary case |
| `accounts = [["A", "x@y"]]` | `[["A", "x@y"]]` | one account |
| `accounts = [["A", "a@b", "a@b"]]` | `[["A", "a@b"]]` | duplicate email |
| `accounts = [["A", "1@x"], ["A", "2@x"], ["A", "1@x", "2@x"]]` | `[["A", "1@x", "2@x"]]` | a bridging account |
| `accounts = [["B", "z@x"], ["A", "y@x"]]` | `[["A", "y@x"], ["B", "z@x"]]` | distinct people |

**Common wrong turn here:** comparing entry order; the checker sorts entries.

## If you got stuck
- **At step 3:** a comprehension gap. Merge the fourth test by hand.
- **At step 5:** the real algorithmic difficulty. Make emails the nodes; accounts only tell you which emails to union.
- **At step 7:** an implementation problem. Union with the account's first email; sort each group's emails.
