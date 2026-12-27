# 2286. Booking Concert Tickets in Groups: model 7-step loop

[LeetCode 2286](https://leetcode.com/problems/booking-concert-tickets-in-groups/) · Day 41, optional · Tools allowed: Days 1 to 41 (Fenwick and segment trees, Day 41)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 5 · 10^4 rows, m ≤ 10^9 seats, up to 5 · 10^4 calls [Likely].
- A segment tree with max and sum of free seats: O(log n) per gather, amortised O(log n) per scatter [Certain].

**Common wrong turn here:** scanning rows linearly on every call.

## 2. Contract
- **Input:** BookMyShow(n, m), gather(k, maxRow), scatter(k, maxRow).
- **Output:** gather: [row, first seat] in the lowest row ≤ maxRow with k consecutive free seats, else []; scatter: True and book the lowest seats if k seats exist in rows ≤ maxRow, else False [Certain].
- **Edge cases the output must handle:**
  - gather beyond maxRow ([]);
  - scatter exactly filling rows;
  - rows filled by gather before a scatter.

**Common wrong turn here:** letting scatter book when not enough seats exist (it must book nothing).

## 3. Brute force
Keep used seats per row and scan rows for each call. Time O(n) per call, space O(n) [Certain].

**Common wrong turn here:** booking partially in scatter before checking the total.

## 4. Target complexity
O(log n) per gather, amortised O(log n) per scatter [Certain].

**Common wrong turn here:** nothing much faster.

## 5. Redundancy
> Each scan rereads rows that cannot help, though a segment tree answers 'leftmost row with at least k free' by descending on max, and 'total free in rows ≤ maxRow' by a prefix sum; scatter fills rows from a pointer to the first non-full row.

**Common wrong turn here:** not naming max and sum per node.

## 6. Tool and invariant
> Leaves hold free seats per row; internal nodes hold max and sum of their children; rows before the scatter pointer are full.

**Common wrong turn here:** forgetting to check the found row against maxRow.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Build the tree with m free in every row.
2. gather: if root max < k → []; descend to the leftmost row with ≥ k; check maxRow; update.
3. scatter: if prefix sum < k → False; fill rows from the pointer.

| Input | Expected | What it catches |
|---|---|---|
| `ops = ["BookMyShow", "gather", "gather", "scatter", "scatter"], args = [[2, 5], [4, 0], [2, 0], [5, 1], [5, 1]]` | `[None, [0, 0], [], True, False]` | the ordinary case |
| `ops = ["BookMyShow", "gather", "gather"], args = [[3, 4], [3, 2], [3, 2]]` | `[None, [0, 0], [1, 0]]` | next row |
| `ops = ["BookMyShow", "scatter", "gather"], args = [[2, 3], [4, 1], [2, 1]]` | `[None, True, [1, 1]]` | scatter then gather |
| `ops = ["BookMyShow", "gather"], args = [[1, 2], [3, 0]]` | `[None, []]` | too large |

**Common wrong turn here:** no scatter-then-gather test.

## If you got stuck
- **At step 3:** a comprehension gap. Track each row's used seats in the first test.
- **At step 5:** the real algorithmic difficulty. Which row does gather need, and how do you find it fast?
- **At step 7:** an implementation problem. Check the total before booking in scatter.
