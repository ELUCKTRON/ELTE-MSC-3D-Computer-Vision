# 03 - RANSAC and Robust Line Fitting

> Summary of lecture 03 of 3D Computer Vision. Not official material.

## The problem: fitting with outliers
Many tasks fit a geometric model to measured data: lines and circles in images, planes in Lidar scans, the epipolar geometry between two images, several moving objects at once. They can be sorted by how many model types and how many copies of each are present:

| Short | Meaning |
|---|---|
| SCSI | one model type, one instance, clean data |
| R-SCSI | one model, one instance, data with outliers |
| SCMI | one model type, several instances (e.g. many lines) |
| MCMI | several model types, several instances |

This lecture is about R-SCSI, with 2D line fitting as the running example.

## Line parametrisation and point-line distance
> **Definition (homogeneous line).** A 2D line is $ax + by + c = 0$. Scaling $(a,b,c)$ gives the same line, so fix $a^2 + b^2 = 1$; then $(a,b)$ is the unit normal.

> **Definition (radial / normal form).** With normal angle $\theta$ and distance $\rho$ from the origin: $x\cos\theta + y\sin\theta = \rho$. Same as above with $a = \cos\theta$, $b = \sin\theta$, $c = -\rho$.

> **Formula (signed distance).** With $a^2+b^2=1$, the signed distance of point $(x_i, y_i)$ from the line is $d_i = a x_i + b y_i + c$. It is $0$ on the line and its sign tells the side.

> **Example.** Line $0.6x + 0.8y - 2 = 0$ (normal already unit length). Point $(5, 5)$: $d = 3 + 4 - 2 = 5$. Point $(2, 1)$: $d = 1.2 + 0.8 - 2 = 0$, so it lies on the line.

## Linear fits on clean data
Two derivatives do most of the work: $\partial(\mathbf{x}^T\mathbf{a})/\partial\mathbf{x} = \mathbf{a}$ and $\partial(\mathbf{x}^T B\mathbf{x})/\partial\mathbf{x} = (B + B^T)\mathbf{x}$, which is $2B\mathbf{x}$ for symmetric $B$.

> **Formula (inhomogeneous system).** Minimising $`\|A\mathbf{x} - \mathbf{b}\|^2`$ gives the normal equation $A^TA\mathbf{x} = A^T\mathbf{b}$, so $\mathbf{x} = (A^TA)^{-1}A^T\mathbf{b}$. Used for $y = mx + b$ (rows $[x_i, 1]$) and $z = ax + by + c$ (rows $[x_i, y_i, 1]$).

> **Rule (homogeneous system, Lagrange multiplier).** To minimise $f(\mathbf{x})$ subject to $g(\mathbf{x}) = c$, set the gradient of $J = f - \lambda(g - c)$ to zero. For $`\|A\mathbf{x}\|^2`$ with $\mathbf{x}^T\mathbf{x} = 1$ this gives $A^TA\mathbf{x} = \lambda\mathbf{x}$, and the cost of such an $\mathbf{x}$ is $\lambda$ itself: take the eigenvector of the *smallest* eigenvalue.

> **Formula (circle and sphere).** Expanding $(x-x_0)^2 + (y-y_0)^2 = R^2$ makes it linear in $w = x_0^2 + y_0^2 - R^2$, $x_0$ and $y_0$: each point gives $w - 2x_i x_0 - 2y_i y_0 = -x_i^2 - y_i^2$. Solve by least squares, then $R = \sqrt{x_0^2 + y_0^2 - w}$. A sphere only adds the terms in $z$.

> **Example.** Points $(3,0), (-1,0), (1,2)$: $w - 6x_0 = -9$, $w + 2x_0 = -1$, $w - 2x_0 - 4y_0 = -5$. So $x_0 = 1$, $w = -3$, $y_0 = 0$ and $R = \sqrt{1 + 3} = 2$.

> **Formula (ellipse).** $Ax^2 + Bxy + Cy^2 + Dx + Ey + F = 0$ is an ellipse if $B^2 - 4AC < 0$. Stack rows $[x^2, xy, y^2, x, y, 1]$ into $M$, fix the scale by $B^2 - 4AC = -1$, written as $\mathbf{z}^TK\mathbf{z} = -1$, and use a Lagrange multiplier: $M^TM\mathbf{z} = -\lambda K\mathbf{z}$. Among the at most six solutions of this generalised eigenvalue problem keep the one with the smallest $\mathbf{z}^TM^TM\mathbf{z}$.

## Least squares and why it breaks
> **Formula (total least squares line).** Minimise $\sum_i (a x_i + b y_i + c)^2$ subject to $a^2+b^2=1$. Centre the data at its mean $(\bar x, \bar y)$; then $(a,b)$ is the singular vector of the centred $N \times 2$ matrix for the smallest singular value, and $c = -(a\bar x + b\bar y)$.

Squared error is the right choice when noise is Gaussian (it is the maximum-likelihood estimate), which is why it has been used since the early 1800s. Its weakness: the penalty grows without bound, so a single far-away point can pull the line arbitrarily far.

> **Warning.** One gross outlier is enough to ruin a least-squares fit. Least squares has a breakdown point of zero.

The fix is a robust loss. Instead of $\rho(d) = d^2$ use a *truncated* loss that stops growing beyond a threshold $\sigma$:

```math
\rho(d) = \begin{cases} 0 & |d| \le \sigma \\ 1 & |d| > \sigma \end{cases}
```

Minimising this just means *maximising the number of points* within distance $\sigma$ - the inliers. This is exactly the cost RANSAC optimises.

## The RANSAC algorithm
RANSAC (random sample consensus) searches for the model with the most support by repeated guessing.

> **Method (RANSAC loop).**
> 1. **Sample:** pick $m$ points at random, the minimum needed for one model ($m = 2$ for a line).
> 2. **Fit:** compute the model from just these $m$ points.
> 3. **Score:** compute each point's residual; count points with $|d_i| \le \sigma$.
> 4. **Keep the best:** if this count beats the best so far, store the model and its inliers.
> 5. **Repeat** until enough samples were drawn; optionally refit the winner with least squares on its inliers.

> **Example (one iteration for a line).** Sample $(0,0)$ and $(4,3)$. Direction $(4,3)$, so the unit normal is $(-0.6, 0.8)$ and $c = 0$: line $-0.6x + 0.8y = 0$. A point $(8, 6.1)$ gives $d = -4.8 + 4.88 = 0.08$: an inlier for $\sigma = 0.1$. A point $(2, 5)$ gives $d = 2.8$: an outlier.

## How many iterations?
Let $N$ be the number of points, $Q$ the number of inliers and $\varepsilon = Q/N$ the inlier ratio.

> **Formula (all-inlier sample).** The chance that a random minimal sample is clean is roughly $P = \varepsilon^m$. On average one in $1/P$ samples is clean.

> **Formula (number of samples).** To draw at least one clean sample with confidence $\eta$ (e.g. $0.95$ or $0.99$):
> $$k \ge \frac{\log(1-\eta)}{\log(1-\varepsilon^m)}$$

Why: the chance that *all* $k$ samples are contaminated is $(1-\varepsilon^m)^k$; set it below $1-\eta$ and solve for $k$.

> **Example.** Line ($m=2$), $\varepsilon = 0.5$, $\eta = 0.99$: $k \ge \log 0.01 / \log 0.75 \approx 16.01$, so 17 samples. A sphere ($m=4$) with the same numbers needs $\log 0.01 / \log(1 - 0.0625) \approx 71.4$, so 72.

The minimal sample size grows with model complexity: line 2, plane 3, sphere 4, ellipse 5. Because $\varepsilon^m$ shrinks fast, the iteration count explodes when the inlier ratio is low or $m$ is large.

> **Tip (adaptive stopping).** The true $\varepsilon$ is unknown. Start with a pessimistic guess and, every time a better model is found, recompute $\varepsilon$ from its inlier count and lower $k$.

## Strengths and weaknesses
| Pros | Cons |
|---|---|
| very widely used, simple to implement | slow when the inlier ratio is low |
| no prior knowledge of the inlier ratio needed | in practice needs more iterations than theory says |
| works even with many outliers | the threshold $\sigma$ must be known |
| gives a probabilistic guarantee | a clean sample can still give a poor model |

> **Mistake.** Assuming the formula's $k$ is enough. A clean but noisy minimal sample can produce a slightly wrong model that misses many true inliers, so real runs need more samples than predicted.

## Improvements of plain RANSAC
| Weak point | Remedy (examples) |
|---|---|
| hard 0/1 cost | smoother costs: MSAC, MLESAC, Huber loss |
| unknown threshold $\sigma$ | LMedS, MINPRAN, MAGSAC |
| degenerate samples | DegenSAC |
| inaccurate minimal-sample fits | Locally Optimised RANSAC, Graph-Cut RANSAC |
| speed | sequential early rejection (SPRT / WaldSAC), guided sampling (PROSAC) |

## In one minute
- Clean data: normal equation for $A\mathbf{x} = \mathbf{b}$, smallest eigenvector of $A^TA$ for $A\mathbf{x} = \mathbf{0}$; circles and spheres become linear after expanding.
- Least squares is optimal for Gaussian noise but a single outlier can wreck it.
- Normalise the line as $ax+by+c=0$ with $a^2+b^2=1$; then $ax+by+c$ is the signed distance.
- RANSAC: sample a minimal set, fit, count inliers within $\sigma$, keep the best, repeat.
- Its cost is a truncated loss: maximise the number of inliers.
- Iterations: $k \ge \log(1-\eta)/\log(1-\varepsilon^m)$; minimal sizes are 2 (line), 3 (plane), 4 (sphere), 5 (ellipse).
- Low inlier ratio or large $m$ makes RANSAC slow; adaptive stopping helps.
- Refit the final model on all its inliers by least squares.
- Variants improve the cost (MSAC), threshold (MAGSAC), accuracy (LO-RANSAC) and speed (PROSAC, SPRT).
