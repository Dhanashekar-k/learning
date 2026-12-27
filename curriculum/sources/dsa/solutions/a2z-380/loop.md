# Factorial of a Given Number: model 7-step loop

[Factorial of a Given Number (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/factorial-of-a-given-number-ii?category=basic-recursion&source=strivers-a2z-dsa-sheet) · Day 15, optional · Tools allowed: Days 1 to 15 (recursion, Day 15; sorting, Day 13)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: return all factorials 1!, 2!, … that are ≤ n, which is how I recall this 'II' variant; signature `factorialNumbers(self, n)` [Unclear]. The plain n! version is the Day 2 item.

## 1. Constraints
- 1 ≤ n ≤ 10^18 [Unclear].
- At most about 20 factorials are ≤ 10^18 [Certain].

**Common wrong turn here:** computing n! (that is a different problem).

## 2. Contract
- **Input:** n.
- **Output:** the list [1, 2, 6, 24, …] of factorials ≤ n [Certain].
- **Edge cases the output must handle:**
  - n = 1 ([1]);
  - n exactly a factorial;
  - n just below a factorial.

**Common wrong turn here:** including 0! = 1 twice.

## 3. Brute force
For k = 1, 2, …, compute k! from scratch by recursion and stop when it exceeds n. Time O(K^2), space O(K) [Certain].

**Common wrong turn here:** no stopping condition.

## 4. Target complexity
O(K) with K ≈ 20 [Certain].

**Common wrong turn here:** nothing to improve.

## 5. Redundancy
> Recomputing each k! from scratch repeats the previous multiplications, though k! = (k − 1)! · k reuses the last value.

**Common wrong turn here:** not naming the running product.

## 6. Tool and invariant
> fact holds k! before the check; append while fact ≤ n, then multiply by k + 1.

**Common wrong turn here:** appending after multiplying, which adds one too many.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. fact, k = 1, 1; out = [].
2. While fact ≤ n: append; k += 1; fact *= k.
3. Return out.

| Input | Expected | What it catches |
|---|---|---|
| `n = 3` | `[1, 2]` | the ordinary case |
| `n = 6` | `[1, 2, 6]` | exact factorial |
| `n = 1` | `[1]` | n = 1 |
| `n = 23` | `[1, 2, 6]` | just below 24 |

**Common wrong turn here:** no exact-factorial test.

## If you got stuck
- **At step 3:** a comprehension gap. List the factorials up to 30.
- **At step 5:** the real algorithmic difficulty. How is k! built from (k − 1)!?
- **At step 7:** an implementation problem. Check before multiplying further.
