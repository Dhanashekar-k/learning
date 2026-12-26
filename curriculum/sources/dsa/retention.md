# The retention method: 7 + 1 cycles

*New in December 2026. It sits on top of the DSA 40 method (the seven-step loop, the stuck ladder, attempt classification and modes all still apply) and replaces its schedule of checkpoints. Day numbers are the 7 + 1 schedule.*

## Why solved problems did not stick

You solved problems and a few weeks later could not solve them again. That is the normal result of how most people practise, not a personal failing. Four causes, in order of how much they probably cost you:

1. **Nothing asked for them again.** A problem you solved was finished. Memory that is never retrieved decays fast; the same amount of practice spread out with retrieval in between is retained far better than practice massed together (Cepeda et al., 2006, a review of over 250 studies). The original plan brought back only the problems you needed help on. Clean solves never returned.
2. **Practising in topic blocks hides the hardest step.** Ten two-pointer problems in a row tell you the tool before you read the statement. In an interview nobody tells you the topic, and choosing the tool is where most attempts fail. Mixing problem types makes practice feel harder and produces better selection of the method on a later test (Rohrer and Taylor, 2007; Kornell and Bjork, 2008).
3. **Re-reading a solution feels like knowing it.** Recognising a solution when you see it is not the same as producing it. Taking a test on material improves long-term retention more than studying it again for the same time, even with no feedback (Roediger and Karpicke, 2006).
4. **Storing code instead of the idea.** Code is a hundred tokens; the invariant is one sentence, and the code can be regenerated from it. If what you try to remember is code, a small change in the problem leaves you with nothing.

How sure this is: the four mechanisms are among the best-replicated findings in learning research (Dunlosky et al., 2013 rate practice testing and distributed practice as the two most useful techniques). Most of that evidence comes from school subjects, not interview problems, so the size of the effect for you is unknown. The tests measure it.

## What NeetCode 150 and Striver's sheet do, and what changes here

Both are good lists: organised by topic, each problem with a video or article, worked through in order. That gives coverage and topic-blocked practice. Neither schedules retrieval, separates recognising the tool from solving, or tests you in the formats interviews use.

This plan keeps their coverage and changes how you meet the material:

| | NeetCode 150 / Striver A2Z, as usually used | DSA 50 with 7 + 1 cycles |
|---|---|---|
| Coverage | One list each | Every NeetCode 150 problem is in the plan and required (the ones that were optional or missing are on each block's coverage day); every Striver A2Z topic is taught (see the coverage map); A2Z problems not already in the plan are an optional bank on the matching day |
| Order | Topic by topic | Topic by topic for learning; mixed on every coverage day, every test and in the daily mixed problem |
| First contact | Watch or read the solution | Attempt first, then the lesson card (productive failure: Kapur, 2008) |
| What you keep | The code | Two sentences per problem: the redundancy and the invariant |
| Solved problems | Done | Return on a schedule: 1, 3, 7, 15 and 30 learning days later |
| Testing | Solve more problems | A test after every seven learning days, in interview formats, with key items carried forward |
| Misses | Re-watch | Return until cleared: the review queue for problems, the still-open list for test items |

## The five mechanisms

**1. Derive, do not recall.** The DSA 40 loop is unchanged: constraints, contract, brute force, target complexity, the redundancy sentence, the tool and its invariant, then code from the invariant. What you are building in memory is the two sentences, not the code.

**2. Spaced re-derivation, every learning day.** Each learning day lists up to five problems you have already solved, one from each of 1, 3, 7, 15 and 30 learning days back, chosen so that each day's core problems come round in turn. About a minute each, without opening anything: the cue in the statement, the brute force and its cost, the redundancy, the invariant, the complexity. Then check. Re-solve only the ones you could not say in full. Saying the derivation is the retrieval; re-typing a remembered solution is not.

**3. Recognition, separately from solving.** Each test opens its written part with eight statements you have not practised. Name the tool, the words that give it away, the invariant and the target complexity, with no code. It takes two minutes each, so you get many repetitions of the step that fails most in interviews.

**4. A test after every seven learning days.** The plan is 50 learning days plus 7 test days. The learning days come in blocks of six lesson days and one coverage day; Tests 1 to 6 follow Days 7, 14, 21, 28, 35 and 42, and Test 7, the final test, follows Day 50 (fifty days are seven weeks and one day, so the last block has eight). Tests are not among the 50 days, so no lesson or problem gave up its place. Tests 1 to 6 keep the cold set (and simulation) of the checkpoint they replace and Test 7 keeps the original final cold set, compared with Day 1; the last block's new cold set opens Day 50, so its misses are repaired before Test 7. The cold set sets your mode for the next block, and each adds a written test in the formats coding interviews use:

| Format | What it tests | What it looks like |
|---|---|---|
| Recognise the pattern | Choosing the tool | A statement; name the tool, the cue, the invariant, the complexity |
| Follow-up ladder | Adapting, not reciting | The interviewer changes one constraint at a time: sorted input, a stream, k instead of 2, too big for memory |
| Find the bug | Reading code critically | Plausible code that is wrong; give the line, a failing input, the fix |
| Complexity | Knowing what code costs | Time and space, including what Python does underneath |
| Prove it | Understanding | "Why is moving this pointer safe?", "why is greedy optimal here?" |
| Trace it | Mechanics | Run the algorithm by hand and give the state |
| Edge cases | Testing your own code | The inputs you would try before submitting |
| Explain it aloud | Communication | Two minutes, out loud, as to an interviewer |

**5. Carry forward.** Each test marks three or more items as key. A key item from Test k is asked again, as a fresh copy, on Tests k + 1, k + 2 and k + 4, and Test 7, the final test, asks one key item from every test. On top of that, everything you mark *Missed* or *Partly* on any test is listed at the top of every later test until a later copy is marked *Got it*. Cold problems you did not solve independently stay in the review queue, as before.

## A day, now

**Learning day:** review queue, spaced re-derivation, the before-the-lesson task, the lesson card, core problems with the full loop, the variation drill, one mixed problem, debrief.

**Coverage day:** review queue, spaced re-derivation, any coverage lesson, then the block's NeetCode 150 problems in mixed order: before each, name the tool and why the next-closest one fails.

**Test:** your still-open list, the cold set under exam conditions, the simulation if there is one, the written test, the carried-forward items, marking and post-mortem, then read your gate.

## Grading yourself without fooling yourself

- *Got it* only if you wrote the answer before opening the model answer and it contains the model answer's key point. *Partly* if you had the tool but not the reason, or the reason but a wrong detail.
- A re-derivation counts only if you said all five parts. If you needed to open the problem first, re-solve it from a blank editor and log it as a re-solve.
- A solve you remembered is logged as remembered, not independent, exactly as before. Remembering is not the failure; pretending it was a derivation is.

## How you will know it is working

The outcome that matters is the share of cold problems solved independently inside the limit, test by test (Progress, under Tests). If it has not risen by Test 3, the method is not working for you yet: look at where attempts break (the step tags) and at your still-open list, and change what you do on learning days rather than adding more problems.

## References

- Cepeda, N. J., Pashler, H., Vul, E., Wixted, J. T., and Rohrer, D. (2006). Distributed practice in verbal recall tasks: a review and quantitative synthesis. *Psychological Bulletin*, 132(3), 354–380.
- Dunlosky, J., Rawson, K. A., Marsh, E. J., Nathan, M. J., and Willingham, D. T. (2013). Improving students' learning with effective learning techniques. *Psychological Science in the Public Interest*, 14(1), 4–58.
- Kapur, M. (2008). Productive failure. *Cognition and Instruction*, 26(3), 379–424.
- Kornell, N., and Bjork, R. A. (2008). Learning concepts and categories: is spacing the "enemy of induction"? *Psychological Science*, 19(6), 585–592.
- Roediger, H. L., and Karpicke, J. D. (2006). Test-enhanced learning: taking memory tests improves long-term retention. *Psychological Science*, 17(3), 249–255.
- Rohrer, D., and Taylor, K. (2007). The shuffling of mathematics problems improves learning. *Instructional Science*, 35(6), 481–498.
