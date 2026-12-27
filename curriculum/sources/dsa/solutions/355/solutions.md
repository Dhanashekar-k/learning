# 355. Design Twitter: solutions

[LeetCode 355](https://leetcode.com/problems/design-twitter/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** One global list scanned from the newest on each feed request.

**Complexity.** Time O(T) per feed, O(1) otherwise; space O(T + follows) [Certain].

```python
from collections import defaultdict

class Twitter:
    def __init__(self):
        self.tweets = []                          # (user, tweetId), oldest first
        self.follows = defaultdict(set)

    def postTweet(self, userId: int, tweetId: int) -> None:
        self.tweets.append((userId, tweetId))

    def getNewsFeed(self, userId: int) -> List[int]:
        authors = self.follows[userId] | {userId}
        out = []
        for user, tid in reversed(self.tweets):
            if user in authors:
                out.append(tid)
                if len(out) == 10:
                    break
        return out

    def follow(self, followerId: int, followeeId: int) -> None:
        self.follows[followerId].add(followeeId)

    def unfollow(self, followerId: int, followeeId: int) -> None:
        self.follows[followerId].discard(followeeId)
```

## Approach 1: Per-user lists merged with a heap
**Idea.** Each user's tweets are in time order; merge the authors' lists from the newest end, stopping after 10. Heaps and k-way merge are taught on Days 18 and 21.

**Why it works.** The heap always holds each author's newest not-yet-taken tweet, so each pop is the newest remaining tweet overall [Certain].

**Complexity.** Time O(F + 10 log F) per feed (heapify then 10 pops), O(1) per post, follow and unfollow; space O(T + follows) [Certain].

```python
import heapq
from collections import defaultdict

class Twitter:
    def __init__(self):
        self.time = 0
        self.tweets = defaultdict(list)           # user -> [(time, tweetId)]
        self.follows = defaultdict(set)

    def postTweet(self, userId: int, tweetId: int) -> None:
        self.tweets[userId].append((self.time, tweetId))
        self.time += 1

    def getNewsFeed(self, userId: int) -> List[int]:
        heap = []
        for a in self.follows[userId] | {userId}:
            lst = self.tweets.get(a)
            if lst:
                t, tid = lst[-1]
                heap.append((-t, tid, a, len(lst) - 1))
        heapq.heapify(heap)
        out = []
        while heap and len(out) < 10:
            _, tid, a, i = heapq.heappop(heap)
            out.append(tid)
            if i:
                t, tid2 = self.tweets[a][i - 1]
                heapq.heappush(heap, (-t, tid2, a, i - 1))
        return out

    def follow(self, followerId: int, followeeId: int) -> None:
        self.follows[followerId].add(followeeId)

    def unfollow(self, followerId: int, followeeId: int) -> None:
        self.follows[followerId].discard(followeeId)
```

## Approach 2: Per-user lists, take the last 10 of each and sort
**Idea.** Only an author's 10 newest tweets can appear; gather them from every author and sort by time.

**Why it works.** Any tweet in the top 10 overall is among its author's top 10 [Certain].

**Complexity.** Time O(10F log(10F)) per feed, space O(10F) per call [Certain]. Simpler than the heap and fine at these sizes.

```python
from collections import defaultdict

class Twitter:
    def __init__(self):
        self.time = 0
        self.tweets = defaultdict(list)
        self.follows = defaultdict(set)

    def postTweet(self, userId: int, tweetId: int) -> None:
        self.tweets[userId].append((self.time, tweetId))
        self.time += 1

    def getNewsFeed(self, userId: int) -> List[int]:
        pool = []
        for a in self.follows[userId] | {userId}:
            pool.extend(self.tweets[a][-10:])
        pool.sort(reverse=True)
        return [tid for _, tid in pool[:10]]

    def follow(self, followerId: int, followeeId: int) -> None:
        self.follows[followerId].add(followeeId)

    def unfollow(self, followerId: int, followeeId: int) -> None:
        self.follows[followerId].discard(followeeId)
```

## Interview choice
Approach 1 [Likely]; it is the k-way merge pattern interviewers look for. Approach 2 is a pragmatic alternative to mention.
