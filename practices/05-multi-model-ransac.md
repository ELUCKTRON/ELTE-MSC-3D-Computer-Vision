# 05 - Multi-Model RANSAC

> Summary of exercise sheet 05 of 3D Computer Vision. Not official material.

## What the lab asks
Extend RANSAC from one line to **several lines at once**. The data contain $L$ noisy lines plus random clutter, and the algorithm must return $L$ lines and the points belonging to each. The lab writes a generator for such data, the iteration-count formula and a joint multi-line RANSAC.

## Synthetic data
For each of the $L$ lines:

1. pick a random centre $\mathbf c$ inside the image and a random angle $\alpha \in [0, \pi)$, giving the direction $\mathbf v = (\cos\alpha, \sin\alpha)$;
2. create points $\mathbf c + t\mathbf v$ with $t$ uniform in $[-\text{diag}/2, \text{diag}/2]$;
3. add noise, here *uniform* in $[-\text{noise}, \text{noise}]$ per coordinate.

Then append uniformly scattered outliers. The lab run uses 3 lines with 100 points each, 300 outliers, noise 15 and a $600 \times 600$ canvas.

## Recap: the iteration count
> **Formula.** $N \ge \dfrac{\log(1-p)}{\log(1-w^s)}$, where $w$ is the inlier ratio, $s$ the sample size and $p$ the confidence.

Reason: a sample of $s$ points is clean with probability $w^s$; $N$ samples all fail with probability $(1-w^s)^N$, which must stay below $1-p$.

## Joint multi-line RANSAC
> **Method (one iteration).**
> 1. Draw $2L$ distinct random points and pair them up: points $2i$ and $2i+1$ define line $i$.
> 2. For each pair build the normalised line $ax + by + c = 0$ with unit normal $(a, b)$ (the direction rotated by $90^\circ$).
> 3. Go through the lines in order. Each point not yet claimed by an earlier line is assigned to the current line if $|ax+by+c| < \text{threshold}$.
> 4. The score is the total number of claimed points.
> 5. If the score beats the best so far, keep these $L$ lines and their inlier lists, and lower the iteration limit using $w$ = score / number of points and $s = 2L$.

Points are counted at most once (a mask records which line owns them), so two copies of the same line do not get double credit. Because the lines are normalised, the distance needs no division by $\sqrt{a^2+b^2}$.

> **Example (scoring).** Two candidate lines $y = 0$ (i.e. $a=0, b=1, c=0$) and $x = 0$, threshold 1, points $(5, 0.5)$, $(0.3, 7)$, $(0.2, 0.4)$, $(4, 4)$.
> - Line 1 claims $(5, 0.5)$ and $(0.2, 0.4)$.
> - Line 2 would accept $(0.3, 7)$ and $(0.2, 0.4)$, but the latter is already taken, so it claims only $(0.3, 7)$.
> - $(4,4)$ is an outlier. Score = 3.

## Why the joint search gets expensive
The lab plugs the covered ratio into $w^{2L}$. That is optimistic: a sample is only useful if every pair comes from the *same* line and the pairs cover *different* lines.

> **Example (3 lines, each holding 1/6 of the points).** Probability that the first pair lies on one common line: $3 \cdot (1/6)^2 = 1/12$; the second pair on one of the other two lines: $2/36$; the third on the last line: $1/36$. Together $1/7776$, so for $p = 0.99$ about $\ln 100 \cdot 7776 \approx 35{,}800$ iterations are needed. The formula with $w = 0.5$, $s = 6$ gives only about 293.

> **Method (sequential RANSAC, the usual alternative).** Run ordinary single-line RANSAC, remove the inliers of the line found, and repeat $L$ times. With the numbers above the three runs need about 164, 113 and 72 iterations ($w$ = 1/6, 1/5, 1/4 with $s = 2$), roughly 350 in total.

The joint version has the advantage of choosing all lines together (no early greedy mistake), but its cost grows exponentially with $L$.

> **Formula (good joint sample).** If line $i$ holds the fraction $w_i$ of all points, $`P_{\text{good}} = L!\,\prod_{i=1}^{L} w_i^2`$ and $N = \left\lceil \dfrac{\ln(1-p)}{\ln(1-P_{\text{good}})} \right\rceil$. During the search, estimate each $w_i$ from the points assigned to line $i$. Check with the example: $6 \cdot (1/6)^6 = 1/7776$.

## Stopping, refining and choosing
- **Stopping (sequential):** quit when the best line has fewer inliers than a minimum. RANSAC always returns *some* line, even in pure clutter, so the minimum must lie well above what a random strip of width $2\cdot\text{threshold}$ collects. The number of lines need not be known.
- **Better assignment (joint):** give each point to its *closest* line instead of the first one that accepts it.
- **Refinement:** alternate assigning points to the closest line and refitting every line by total least squares, much like $k$-means.

> **Example (greedy failure).** Two parallel lines 16 px apart, threshold 10 px. The line halfway between them is 8 px from both and collects more points than either true line, so sequential RANSAC picks this phantom line and the leftovers give shifted lines. The joint search with $L = 2$ finds the true pair.

| | sequential | joint |
|---|---|---|
| number of lines | found by the stopping rule | must be given |
| cost | small, grows slowly | explodes with $L$ |
| decisions | greedy, never revised | all lines together |

## Common mistakes
> **Mistake.** Treating $w^{2L}$ as the success probability of a joint sample; it ignores that each pair must come from one line and the pairs from different lines, so it underestimates the needed iterations.

> **Pitfall.** Greedy assignment depends on the line order: points near an intersection always go to the line checked first.

> **Pitfall.** Rounding the iteration count down (integer cast) instead of up can stop one iteration too early; use the ceiling.

> **Warning.** If two sampled points coincide the direction vector has zero length and normalising it divides by zero; reject such samples.

## Methods
- **Synthetic multi-line data:** random centre and angle per line, uniform noise, uniform outliers.
- **Joint multi-model RANSAC:** sample $2L$ points, build $L$ lines, count exclusive inliers, keep the best set of lines.
- **Adaptive stopping rule:** $N = \log(1-p)/\log(1-w^s)$ updated from the best score; for a joint sample replace $w^s$ by $L!\prod w_i^2$.
- **Sequential RANSAC:** find one model, remove its inliers, repeat; much cheaper for many models.
