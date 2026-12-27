# Book Allocation Problem: model 7-step loop

[Book Allocation Problem (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/book-allocation-problem?category=faqs&source=strivers-a2z-dsa-sheet) · Day 11, optional · Tools allowed: Days 1 to 11 (binary search on the answer, Day 11)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: give each of m students a contiguous, non-empty block of books (page counts in order) so that every book is given out; minimise the maximum pages any student gets; return −1 if m > n; signature `findPages(self, nums, m)` [Unclear].

## 1. Constraints
- 1 ≤ n, m ≤ 10^4; pages up to 10^5 [Unclear].
- Binary search with a greedy check is O(n log Σ) [Certain].

**Common wrong turn here:** allowing a student to get no book.

## 2. Contract
- **Input:** `nums` (pages), m.
- **Output:** the minimum possible maximum pages, or −1 if m > n [Certain].
- **Edge cases the output must handle:**
  - m > n (−1);
  - m = n (the largest book);
  - m = 1 (the total).

**Common wrong turn here:** returning 0 when m > n.

## 3. Brute force
Try every placement of m − 1 cuts. Time O(C(n − 1, m − 1) · n), space O(m) [Certain].

**Common wrong turn here:** cuts that leave a student empty.

## 4. Target complexity
O(n log Σ) [Certain].

**Common wrong turn here:** DP.

## 5. Redundancy
> Enumerating cuts ignores that 'every student gets at most P pages' is monotone in P and checkable greedily, exactly as in Split Array Largest Sum.

**Common wrong turn here:** not naming the greedy check.

## 6. Tool and invariant
> students(P) = blocks needed by greedy packing with cap P; with m ≤ n, the answer is the smallest P in [max, sum] with students(P) ≤ m (extra students can always take one book each from larger blocks).

**Common wrong turn here:** requiring students(P) == m exactly, which may skip the optimum.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. If m > n return −1.
2. Binary search P in [max, sum] with the greedy count.
3. Return lo.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [12, 34, 67, 90], m = 2` | `113` | the ordinary case |
| `nums = [25, 46, 28, 49, 24], m = 4` | `71` | four students |
| `nums = [15, 17, 20], m = 5` | `-1` | too many students |
| `nums = [5, 5, 5], m = 3` | `5` | m = n |

**Common wrong turn here:** no 'too many students' test.

## If you got stuck
- **At step 3:** a comprehension gap. Split [12, 34, 67, 90] between two students.
- **At step 5:** the real algorithmic difficulty. How do you check a page cap?
- **At step 7:** an implementation problem. Why is at most m blocks enough?
