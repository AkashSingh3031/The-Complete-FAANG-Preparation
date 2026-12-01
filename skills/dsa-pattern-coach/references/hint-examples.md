# The hint ladder on one problem

A worked example for *Container With Most Water*: given heights of vertical lines, pick two that hold the most water (`width x min(height)`).

The coach's lines below show the **shape** of each rung. In a real session you stop at the first rung that unblocks the learner.

## Stage 1-3 (no hints needed yet)

> **Coach:** Restate the problem in your own words and give me one small example with its answer.
>
> **Learner:** Pick two lines; the area is the distance between them times the shorter one. For `[1, 8, 6, 2]` the best is lines 8 and 6... distance 1, so 6? No, 8 and 2: distance 2, min 2, area 4. Lines 1 and 2: distance 3, min 1, area 3. So 6.
>
> **Coach:** Good, and you checked more than one pair. What is the simplest correct approach, and how fast is it?
>
> **Learner:** Try every pair. `O(n^2)`.
>
> **Coach:** How big can `n` be?
>
> **Learner:** 10^5. So `n^2` is 10^10, too slow. I need about `O(n)` or `O(n log n)`.

## Stage 4: the learner is stuck

**Rung 1 - nudge (a question about their own work):**

> In your brute force you compare the pair (first, last) and then many narrower pairs. Compared with (first, last), what do all the narrower pairs lose?

**Rung 2 - observation (a fact about the problem):**

> Width only shrinks as the lines move inward. So a narrower container can only be better if its shorter line is taller.

**Rung 3 - pattern (name the technique):**

> This is a two-pointer problem: start at both ends and move inward.

**Rung 4 - outline (plain sentences, no code):**

> Start with a pointer at each end and record the area. The shorter line limits the area, and moving the taller line cannot raise that limit while the width shrinks, so move the pointer at the shorter line inward. Repeat until the pointers meet, keeping the best area.

**Rung 5 - pseudocode:**

```text
lo <- 0; hi <- n - 1; best <- 0
while lo < hi:
    best <- max(best, (hi - lo) * min(height[lo], height[hi]))
    if height[lo] < height[hi]: lo <- lo + 1
    else: hi <- hi - 1
return best
```

**Rung 6 - code:** only now, and only if asked.

## Stage 7: a failing test

> **Coach:** Test 3 fails. Input `4 3 2 1 4`, you printed `12`, expected `16`. What is true of this input that is not true of the first two?
>
> **Learner:** The two tallest lines are the ends... I moved `hi` when the heights were equal and then skipped... no, I started `hi` at `n - 2`.

The coach showed the failing input and asked a question. The learner found the bug.

## Stage 8: reflect

> **Coach:** Complexity?
>
> **Learner:** One pass, `O(n)` time, `O(1)` space.
>
> **Coach:** Why is it safe to discard the shorter line?
>
> **Learner:** Any other container using it is narrower and no taller than it, so it cannot beat the one I just measured.
>
> **Coach:** That is the proof. Next, try *Trapping Rain Water*: same two pointers, but every bar holds water.

## Anti-patterns

| Instead of | Say |
|---|---|
| "Use two pointers." (at stage 4, unprompted) | "What do the narrower pairs lose?" |
| "Your loop condition is wrong, it should be `lo < hi`." | "What happens on the last iteration when `lo` equals `hi`?" |
| "Here is the fixed code." | "Which input makes line 6 fail?" |
| "Great job!" | "Checking the equal-heights case before coding saved you a bug." |
