# 721. Accounts Merge: solutions

[LeetCode 721](https://leetcode.com/problems/accounts-merge/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Entries may be in any order; the checker sorts them. Emails inside an entry must be sorted.

## Brute force
**Idea.** Merge any two entries with a shared email, repeatedly, until stable.

**Complexity.** Time O(A^3 · E) worst case, space O(A · E) [Certain].

```python
class Solution:
    def accountsMerge(self, accounts: List[List[str]]) -> List[List[str]]:
        groups = [(acc[0], set(acc[1:])) for acc in accounts]
        merged = True
        while merged:
            merged = False
            for i in range(len(groups)):
                for j in range(i + 1, len(groups)):
                    if groups[i][1] & groups[j][1]:
                        groups[i][1].update(groups[j][1])
                        groups.pop(j)
                        merged = True
                        break
                if merged:
                    break
        return [[name] + sorted(emails) for name, emails in groups]
```

## Approach 1: Union-find over emails
**Idea.** Union each account's emails together; group by root. Union-find is taught on Day 25.

**Why it works.** Two emails end in the same set exactly when a chain of accounts links them, which is the definition of one person [Certain].

**Complexity.** Time O(N α(N) + N log N), space O(N) for N emails [Certain].

```python
from collections import defaultdict

class Solution:
    def accountsMerge(self, accounts: List[List[str]]) -> List[List[str]]:
        parent, owner = {}, {}

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        for acc in accounts:
            name, first = acc[0], acc[1]
            for email in acc[1:]:
                if email not in parent:
                    parent[email] = email
                owner[email] = name
                ra, rb = find(email), find(first)
                if ra != rb:
                    parent[ra] = rb
        groups = defaultdict(list)
        for email in parent:
            groups[find(email)].append(email)
        return [[owner[root]] + sorted(emails) for root, emails in groups.items()]
```

## Approach 2: Graph of emails plus DFS
**Idea.** Connect each account's first email with each of its other emails; each connected component is a person. Graph traversal is taught on Days 22 to 24.

**Why it works.** Same component structure as Approach 1 [Certain].

**Complexity.** Time O(N log N), space O(N) [Certain].

```python
from collections import defaultdict

class Solution:
    def accountsMerge(self, accounts: List[List[str]]) -> List[List[str]]:
        adj, owner = defaultdict(set), {}
        for acc in accounts:
            first = acc[1]
            for email in acc[1:]:
                adj[first].add(email)
                adj[email].add(first)
                owner[email] = acc[0]
        seen, out = set(), []
        for email in adj:
            if email in seen:
                continue
            seen.add(email)
            stack, comp = [email], []
            while stack:
                x = stack.pop()
                comp.append(x)
                for y in adj[x]:
                    if y not in seen:
                        seen.add(y)
                        stack.append(y)
            out.append([owner[email]] + sorted(comp))
        return out
```

## Interview choice
Approach 1 [Likely]; Approach 2 is equally good if you are more fluent with DFS.
