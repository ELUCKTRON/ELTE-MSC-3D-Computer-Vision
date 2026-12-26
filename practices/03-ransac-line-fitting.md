# 03 - RANSAC Line Fitting

> Summary of exercise sheet 03 of 3D Computer Vision. Not official material.

## What the lab asks
Generate a 2D point cloud in which half the points lie near a line and the rest are random clutter, then recover the line robustly with RANSAC. The pieces to implement are: the data generator, a line through two points, the point-to-line distance, the adaptive iteration count and the RANSAC loop itself.

> **Definition (inlier / outlier).** An inlier is a point that agrees with the model up to noise (distance below a threshold); an outlier is a point that has nothing to do with the model. Ordinary least squares fails with outliers because a single far-away point can pull the fit arbitrarily.

## Synthetic data
- Inliers: pick a base point $\mathbf p$ and a unit direction $\mathbf d$, draw $t$ uniformly over about the image diagonal, take $\mathbf p + t\mathbf d$ and add Gaussian noise (standard deviation 10 px) to both coordinates.
- Outliers: uniform random points in the $640 \times 480$ image.
- The share of inliers is a parameter (0.5 in the lab, 1000 points in total).

## Line through two points
> **Formula (normalised line).** For $\mathbf p_1 = (x_1, y_1)$, $\mathbf p_2 = (x_2, y_2)$ with $\Delta x = x_2 - x_1$, $\Delta y = y_2 - y_1$ and $n = \sqrt{\Delta x^2 + \Delta y^2}$:
> $a = -\Delta y / n$, $\ b = \Delta x / n$, $\ c = -(a x_1 + b y_1)$, giving the line $ax + by + c = 0$ with $a^2 + b^2 = 1$.

$(a, b)$ is the unit normal: the direction vector rotated by $90^\circ$. If $n$ is (almost) zero the two samples coincide and the sample is skipped.

> **Formula (point-to-line distance).** $d = \dfrac{|ax_0 + by_0 + c|}{\sqrt{a^2+b^2}}$, which reduces to $|ax_0 + by_0 + c|$ for a normalised line.

Why: $ax_0 + by_0 + c$ is the dot product of the unit normal with the vector from any line point to $(x_0, y_0)$, i.e. the signed length of its projection onto the normal.

> **Example.** Samples $(0,0)$ and $(4,3)$: $n = 5$, so $a = -0.6$, $b = 0.8$, $c = 0$. Point $(5, 0)$: $d = |-3| = 3$. Point $(8, 6.5)$: $d = |-4.8 + 5.2| = 0.4$, an inlier for a threshold of 1.

## How many iterations?
> **Formula (RANSAC iteration count).** With inlier ratio $w$, sample size $s$ and desired confidence $p$:
> $k = \left\lceil \dfrac{\ln(1-p)}{\ln(1-w^s)} \right\rceil$.

Why: one sample is all-inlier with probability $w^s$; all $k$ samples fail with probability $(1-w^s)^k$; demanding this be at most $1-p$ and taking logarithms gives the bound.

> **Example.** Line ($s = 2$), $w = 0.5$, $p = 0.95$: $k = \lceil \ln 0.05 / \ln 0.75 \rceil = \lceil 10.4 \rceil = 11$. For $p = 0.99$: $\lceil 16.0 \rceil = 17$. A handful of iterations already suffices for a 2-point model.

Since $w$ is unknown at the start, the lab begins with a large maximum (2000) and recomputes $k$ from the best inlier count found so far, only ever lowering the limit. In the run, the limit dropped from 2000 to 256, 125 and finally 10 as better lines appeared.

## The RANSAC loop
> **Method (RANSAC for a line).**
> 1. Pick 2 distinct random points; build the normalised line (skip if degenerate).
> 2. Compute every point's distance to the line; those below the threshold $\sigma$ are inliers.
> 3. If this line has more inliers than the best so far, store it and its inliers, and update the maximum iteration count with the formula above.
> 4. Repeat until the (shrinking) iteration limit is reached.
> 5. Refit the line to all inliers of the best model.

For step 5 a total least-squares fit is the right choice: centre the inliers, take the eigenvector of their $2 \times 2$ covariance matrix with the smallest eigenvalue as the normal $(a, b)$, and set $c$ so that the line passes through the centroid.

In the lab, 517 of 1000 points ended up as inliers and the fitted line lay on top of the true one.

## Which least-squares fit? Algebraic and geometric error
A line can also be fitted by stacking rows $[x_i, y_i, 1]$ into $A$ and minimising $`\|A\mathbf l\|`$ with $a^2 + b^2 + c^2 = 1$. That looks similar, but it measures something else.

> **Property (bias of the homogeneous fit).** With $r_i$ the true distances for $a^2 + b^2 = 1$, this fit minimises the *algebraic* error $\sum_i r_i^2 / (1 + c^2)$. The denominator rewards a large $|c|$, so the line is pushed away from the origin, by about $\sigma_n^2 / D$ for noise $\sigma_n$ and origin distance $D$. For a line through the origin the fit fails completely.

> **Example.** Noise 10 px and a line 20 px from the origin: shift about $100/20 = 5$ px, although there is no outlier. A more accurate solver does not help, because the objective itself is wrong.

Two remedies give the same, unbiased line:
- **Total least squares:** constrain only the normal, $a^2 + b^2 = 1$. Then $c = -(a\bar x + b\bar y)$, and $(a, b)$ is the last right singular vector of the centred points.
- **Hartley normalisation:** move the centroid to the origin, scale to mean distance $\sqrt 2$ with a matrix $T$, solve the homogeneous system for $\tilde{\mathbf l}$ and go back with $\mathbf l = T^\top \tilde{\mathbf l}$. This also works for homographies and fundamental matrices.

> **Rule (SVD or eigenvectors).** The right singular vectors of $M$ are the eigenvectors of $M^\top M$, with $\lambda_i = \sigma_i^2$. Forming $M^\top M$ squares the condition number, so the SVD of $M$ is numerically safer; the thin SVD is enough.

## Common mistakes
> **Pitfall (threshold).** $\sigma$ must match the noise level: about 2 to 3 times the noise standard deviation. Too small rejects true inliers, too large swallows outliers near the line.

> **Mistake.** Using the non-normalised line $(a, b, c)$ with the short distance formula $|ax+by+c|$ gives distances in arbitrary units, so the threshold no longer means pixels.

> **Mistake.** Letting the iteration limit grow again when a worse model appears; only update it when the best model improves.

> **Warning.** Skipping the final refit leaves a line defined by just two noisy points; it is close but not the best estimate.

## Methods
- **Two-point line model:** unit normal from the rotated direction vector, $c$ from one sample point.
- **Normalised point-to-line distance:** $|ax+by+c|$ when $a^2+b^2=1$.
- **Adaptive iteration count:** $k = \ln(1-p)/\ln(1-w^s)$ with $w$ from the best consensus so far.
- **Total least squares:** centre the points, smallest singular vector is the normal; free of the bias of the homogeneous fit.
- **RANSAC:** random minimal samples, consensus counting, keep the largest consensus set, refit on its inliers.
