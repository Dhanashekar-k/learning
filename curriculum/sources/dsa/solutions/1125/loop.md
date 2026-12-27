# 1125. Smallest Sufficient Team: model 7-step loop

[LeetCode 1125](https://leetcode.com/problems/smallest-sufficient-team/) · Day 43, optional · Tools allowed: Days 1 to 43 (interval and bitmask DP, Day 43)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 16 skills and 60 people; a team always exists [Likely].
- DP over skill masks: 2^16 · 60 ≈ 4 · 10^6 steps [Certain].

**Common wrong turn here:** greedy set cover (it can pick an extra person).

## 2. Contract
- **Input:** `req_skills`, `people` (skill lists).
- **Output:** any team of minimum size covering all skills, as indices [Certain].
- **Edge cases the output must handle:**
  - one person covers all;
  - a person with no skills;
  - duplicate skill sets.

**Common wrong turn here:** returning names instead of indices.

## 3. Brute force
Try teams by increasing size until one covers every skill. Time O(Σ C(P, k) · k · S), space O(P) [Certain].

**Common wrong turn here:** stopping at the first cover found in input order regardless of size.

## 4. Target complexity
O(2^S · P) [Certain].

**Common wrong turn here:** nothing much faster in general (set cover is NP-hard).

## 5. Redundancy
> Teams with the same combined skills are interchangeable for the rest of the search, so a table over skill masks keeping the smallest team for each replaces enumerating teams.

**Common wrong turn here:** not naming the skill-mask state.

## 6. Tool and invariant
> size[mask] = smallest team whose skills are exactly mask (processed in increasing mask order, which is final when reached because OR never decreases a mask); prev and who rebuild the team.

**Common wrong turn here:** storing whole team lists per mask (slow copies).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Encode each person's skills as a bitmask.
2. For masks in increasing order, try adding each person.
3. Walk prev/who back from the full mask.

| Input | Expected | What it catches |
|---|---|---|
| `req_skills = ["java", "nodejs", "reactjs"], people = [["java"], ["nodejs"], ["nodejs", "reactjs"]]` | `[0, 2]` | the ordinary case (any smallest team) |
| `req_skills = ["algorithms", "math", "java", "reactjs", "csharp", "aws"], people = [["algorithms", "math", "java"], ["algorithms", "math", "reactjs"], ["java", "csharp", "aws"], ["reactjs", "csharp"], ["csharp", "math"], ["aws", "java"]]` | `[1, 2]` | larger |
| `req_skills = ["a"], people = [["a"]]` | `[0]` | one person |
| `req_skills = ["a", "b"], people = [["a"], ["b"], ["a", "b"]]` | `[2]` | one person covers all |

**Common wrong turn here:** no single-cover test.

## If you got stuck
- **At step 3:** a comprehension gap. Which two people cover the first test?
- **At step 5:** the real algorithmic difficulty. When are two partial teams interchangeable?
- **At step 7:** an implementation problem. Process masks in increasing order.
