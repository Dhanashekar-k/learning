# 355. Design Twitter: model 7-step loop

[LeetCode 355](https://leetcode.com/problems/design-twitter/) · Day 28, coverage set · Tools allowed: Days 1 to 28 (hash maps, Day 3; heaps and k-way merge, Days 18 and 21).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- User and tweet ids up to 10^4 (tweet ids unique); up to 3·10^4 calls [Likely].
- Scanning every tweet ever posted for each feed request is O(T) per call: up to about 10^9 in total. Merging the followees' recent tweets is O(F log F) per feed [Certain].

**Common wrong turn here:** keeping one global list and filtering it for every feed request.

## 2. Contract
- **Input:** calls `postTweet(userId, tweetId)`, `getNewsFeed(userId)`, `follow(followerId, followeeId)`, `unfollow(followerId, followeeId)`.
- **Output:** `getNewsFeed` returns up to 10 most recent tweet ids posted by the user or anyone they follow, newest first [Certain].
- **Edge cases the output must handle:**
  - a user following themselves (no duplicates);
  - unfollowing someone not followed (no effect);
  - more than 10 tweets;
  - a user with no tweets and no followees.

**Common wrong turn here:** showing the user's own tweets twice after a self-follow.

## 3. Brute force
Keep one global list of `(time, user, tweet)`; for a feed, scan it from the newest and collect the first 10 tweets whose author is the user or a followee. Time O(T) per feed, O(1) otherwise; space O(T + follows) [Certain].

**Common wrong turn here:** using tweet ids as timestamps (they are not ordered by time).

## 4. Target complexity
O(F log F + 10 log F) per feed for F authors, O(1) for the other calls [Certain].

**Common wrong turn here:** sorting all tweets of all followees per feed.

## 5. Redundancy
> The global scan reads tweets from users the requester does not follow, though each followee's own tweets are already in time order, so only the newest few of each author need merging.

**Common wrong turn here:** "scanning is slow" without per-user lists.

## 6. Tool and invariant
> Per-user tweet lists with a global timestamp; a feed merges the authors' lists from their newest ends with a max-heap of `(−time, author, index)`, popping up to 10 times.

**Common wrong turn here:** pushing all tweets of every author into the heap instead of one cursor per author.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `postTweet`: append `(time, tweetId)` to the user's list; `time += 1`.
2. `getNewsFeed`: authors = followees ∪ {user}; seed the heap with each author's newest tweet; pop and push that author's previous tweet, up to 10 times.
3. `follow`/`unfollow`: set add/discard.

| Input | Expected | What it catches |
|---|---|---|
| `ops = ["Twitter", "postTweet", "getNewsFeed", "follow", "postTweet", "getNewsFeed", "unfollow", "getNewsFeed"], args = [[], [1, 5], [1], [1, 2], [2, 6], [1], [1, 2], [1]]` | `[None, None, [5], None, None, [6, 5], None, [5]]` | the ordinary case |
| `ops = ["Twitter", "getNewsFeed"], args = [[], [1]]` | `[None, []]` | nothing posted |
| `ops = ["Twitter", "postTweet", "postTweet", "follow", "follow", "getNewsFeed"], args = [[], [1, 1], [2, 2], [1, 1], [1, 2], [1]]` | `[None, None, None, None, None, [2, 1]]` | self-follow |
| `ops = ["Twitter", "unfollow", "getNewsFeed"], args = [[], [1, 2], [1]]` | `[None, None, []]` | unfollow without follow |
| `ops = ["Twitter", "postTweet", "postTweet", "postTweet", "postTweet", "postTweet", "postTweet", "postTweet", "postTweet", "postTweet", "postTweet", "postTweet", "getNewsFeed"], args = [[], [1, 0], [1, 1], [1, 2], [1, 3], [1, 4], [1, 5], [1, 6], [1, 7], [1, 8], [1, 9], [1, 10], [1]]` | `[None, None, None, None, None, None, None, None, None, None, None, None, [10, 9, 8, 7, 6, 5, 4, 3, 2, 1]]` | more than 10 tweets |

**Common wrong turn here:** no self-follow test.

## If you got stuck
- **At step 3:** a comprehension gap. Track the first test's feeds by hand.
- **At step 5:** the real algorithmic difficulty. A feed is a k-way merge of sorted per-user lists, limited to 10 items.
- **At step 7:** an implementation problem. Use a set for followees (handles self-follow) and a global clock.
