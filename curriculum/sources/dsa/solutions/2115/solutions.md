# 2115. Find All Possible Recipes from Given Supplies: solutions

[LeetCode 2115](https://leetcode.com/problems/find-all-possible-recipes-from-given-supplies/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Recipes may come in any order; the checker sorts them.

## Brute force
**Idea.** Fixed-point passes.

**Complexity.** Time O(R² · I) worst case, space O(R + S) [Certain].

```python
class Solution:
    def findAllRecipes(self, recipes: List[str], ingredients: List[List[str]], supplies: List[str]) -> List[str]:
        have = set(supplies)
        made, changed = [], True
        while changed:
            changed = False
            for r, ing in zip(recipes, ingredients):
                if r not in have and all(x in have for x in ing):
                    have.add(r)
                    made.append(r)
                    changed = True
        return made
```

## Approach 1: Kahn's algorithm on missing counts
**Idea.** Each item that becomes available unlocks its users. Topological order is taught on Day 24.

**Why it works.** A recipe's count reaches 0 exactly when all its ingredients have been made available, and an item is processed once, so every makeable recipe is found; recipes in or behind a cycle never reach 0 [Certain].

**Complexity.** Time O(R + I + S), space O(R + I) [Certain].

```python
from collections import defaultdict, deque

class Solution:
    def findAllRecipes(self, recipes: List[str], ingredients: List[List[str]], supplies: List[str]) -> List[str]:
        need = {}
        users = defaultdict(list)
        for r, ing in zip(recipes, ingredients):
            need[r] = len(ing)
            for x in ing:
                users[x].append(r)
        q = deque(supplies)
        out = []
        while q:
            x = q.popleft()
            for r in users[x]:
                need[r] -= 1
                if need[r] == 0:
                    out.append(r)
                    q.append(r)
        return out
```

## Interview choice
Approach 1 [Likely].
