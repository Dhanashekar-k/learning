# Celebrity Problem: model 7-step loop

[Find the Celebrity (LeetCode 277, Striver A2Z item)](https://leetcode.com/problems/find-the-celebrity/) · Day 9, optional · Tools allowed: Days 1 to 9 (monotonic stack and deque, Day 9); elimination with a stack or two indices

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

LeetCode 277 is a premium problem; its limits were not checked [Unclear]. The judge provides `knows(a, b)`; here it is a function the checker defines over a matrix.

## 1. Constraints
- 2 ≤ n ≤ 100 [Unclear].
- Asking every pair is n^2 calls; elimination uses about 3n calls [Certain].

**Common wrong turn here:** assuming a celebrity always exists.

## 2. Contract
- **Input:** n and the API `knows(a, b)`.
- **Output:** the celebrity (known by everyone, knows nobody), or −1 [Certain].
- **Edge cases the output must handle:**
  - no celebrity (−1);
  - the celebrity is person 0;
  - the candidate fails verification.

**Common wrong turn here:** skipping the final verification.

## 3. Brute force
For each person, check all others with knows in both directions. Time O(n^2) calls, space O(1) [Certain].

**Common wrong turn here:** checking only one direction.

## 4. Target complexity
O(n) knows calls [Certain].

**Common wrong turn here:** nothing faster: every person must be checked.

## 5. Redundancy
> Checking every candidate fully asks n^2 questions, though one knows(a, b) call eliminates someone (a if a knows b, else b), so n − 1 calls leave a single candidate to verify.

**Common wrong turn here:** not naming the elimination step.

## 6. Tool and invariant
> Candidate c beats everyone examined so far: if knows(c, i) then c is not a celebrity and i becomes the candidate; otherwise i is not a celebrity.

**Common wrong turn here:** returning the candidate without verifying both conditions.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. c = 0; for i in 1..n − 1, if knows(c, i): c = i.
2. Verify: for all i ≠ c, knows(i, c) and not knows(c, i).
3. Return c or −1.

| Input | Expected | What it catches |
|---|---|---|
| `M = [[0, 1, 0], [0, 0, 0], [0, 1, 0]]` | `1` | the ordinary case |
| `M = [[0, 1], [1, 0]]` | `-1` | mutual knowledge |
| `M = [[0, 0], [1, 0]]` | `0` | person 0 |
| `M = [[0, 1, 0], [0, 0, 1], [0, 0, 0]]` | `-1` | candidate fails verification |

**Common wrong turn here:** no verification-failure test.

## If you got stuck
- **At step 3:** a comprehension gap. Who is the celebrity in the first test?
- **At step 5:** the real algorithmic difficulty. What does one knows() call rule out?
- **At step 7:** an implementation problem. Verify both directions at the end.
