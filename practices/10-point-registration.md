# 10 - Point Set Registration

> Summary of exercise sheet 10 of 3D Computer Vision. Not official material.

## What the lab asks
Two 3D point clouds $`P = \{\mathbf p_i\}`$ and $`Q = \{\mathbf q_i\}`$ describe the same object (a sphere) in different coordinate frames, and the $i$-th points correspond. Find the **similarity transform** (scale $s$, rotation $R$, translation $\mathbf t$) that best maps $P$ onto $Q$, apply it, and plot $P$, $Q$ and the mapped $P$ together.

> **Definition (registration problem).** $`\min_{s, R, \mathbf t} \sum_i \| s R\mathbf p_i + \mathbf t - \mathbf q_i \|^2`$ subject to $R^\top R = I$, $\det R = +1$, $s > 0$.

The problem has a closed-form solution (Arun / Kabsch / Umeyama): no iterations, just centroids and one SVD.

## Step 1: remove the translation
> **Rule.** At the optimum the centroids match: $\mathbf t = \bar{\mathbf q} - sR\bar{\mathbf p}$.

So subtract $\bar{\mathbf p}$ from every $\mathbf p_i$ and $\bar{\mathbf q}$ from every $\mathbf q_i$; afterwards only $s$ and $R$ remain, and $\mathbf t$ is put back at the end.

## Step 2: the rotation
For centred points, $`\|R\mathbf p_i - \mathbf q_i\|^2 = \|\mathbf p_i\|^2 + \|\mathbf q_i\|^2 - 2\,\mathbf q_i^\top R\mathbf p_i`$, since a rotation keeps lengths. The first two terms do not depend on $R$, so minimising the error means **maximising** $\sum_i \mathbf q_i^\top R\mathbf p_i = \mathrm{tr}(RH)$.

> **Formula (rotation by SVD).** $H = \sum_i \mathbf p_i \mathbf q_i^\top$ (a $3 \times 3$ matrix), $H = U S V^\top$, then $R = VU^\top$.

> **Rule (reflection fix).** If $\det(VU^\top) = -1$ the result is a mirror, not a rotation. Negate the column of $V$ that belongs to the smallest singular value (the last row of `Vt`) and recompute $R$.

## Step 3: the scale
With $R$ fixed the cost is a quadratic in $s$; setting its derivative to zero gives:

> **Formula (scale).** $`s = \dfrac{\sum_i (R\mathbf p_i)^\top \mathbf q_i}{\sum_i \|\mathbf p_i\|^2}`$ (centred points; $`\|R\mathbf p_i\| = \|\mathbf p_i\|`$).

## Full procedure
> **Method (similarity registration).**
> 1. Compute centroids $\bar{\mathbf p}$, $\bar{\mathbf q}$ and centre both clouds.
> 2. Build $H = \sum_i \mathbf p_i \mathbf q_i^\top$, take its SVD, set $R = VU^\top$, fix a reflection if needed.
> 3. Compute $s$ from the ratio above.
> 4. Set $\mathbf t = \bar{\mathbf q} - sR\bar{\mathbf p}$.
> 5. Map any point with $\mathbf p \mapsto sR\mathbf p + \mathbf t$, equivalently $sR(\mathbf p - \bar{\mathbf p}) + \bar{\mathbf q}$.

> **Example.** $P$: $(1,0,0)$, $(-1,0,0)$, $(0,1,0)$, $(0,-1,0)$ (centroid $\mathbf 0$). $Q$: $(5,2,0)$, $(5,-2,0)$, $(3,0,0)$, $(7,0,0)$, i.e. $P$ turned $90^\circ$ about $z$, doubled and shifted by $(5,0,0)$.
> - $\bar{\mathbf q} = (5,0,0)$; centred $Q$: $(0,2,0)$, $(0,-2,0)$, $(-2,0,0)$, $(2,0,0)$.
> - $H$ has $H_{12} = 2 + 2 = 4$, $H_{21} = -2 - 2 = -4$, all other entries 0; its singular values are $4, 4, 0$.
> - The SVD route gives $R$ with rows $(0,-1,0)$, $(1,0,0)$, $(0,0,1)$; then $RH = \mathrm{diag}(4,4,0)$ and $\mathrm{tr}(RH) = 8$, the largest possible value (sum of singular values).
> - Scale: each $(R\mathbf p_i)^\top \mathbf q_i = 2$, sum 8; $`\sum \|\mathbf p_i\|^2 = 4`$; so $s = 2$.
> - Translation: $`\mathbf t = (5,0,0) - 2R\,\mathbf 0 = (5,0,0)`$.

The lab uses the first 600 points of each file and finds $s \approx 0.987$ and a general 3D rotation; the mapped cloud lands on top of $Q$ in the plot.

## Wrong correspondences: RANSAC
A few wrong pairs ruin the least-squares fit. Sample 3 non-collinear pairs (9 equations, 7 unknowns), fit the closed form, count pairs with $`\|sR\mathbf p_i + \mathbf t - \mathbf q_i\|`$ below a threshold, keep the best model and refit it on all its inliers.

> **Example.** With 60% correct pairs and 99% confidence: $\ln 0.01 / \ln(1 - 0.6^3) \approx 18.9$, so 19 samples.

## No correspondences: ICP
> **Method (iterative closest point).** Start from an initial rigid pose and repeat until the error stops changing:
> 1. **Match:** pair every moved source point with its nearest target point (fast with a k-d tree).
> 2. **Fit:** compute the best $R, \mathbf t$ for these pairs with the closed form, $s = 1$.

Neither step can raise the cost, so ICP converges, but only to a *local* minimum. It needs overlapping clouds and a good start; in the lab's scans it is reliable up to about $30^\circ$. Larger rotations need a global method first, such as voting with point pair features.

- **Partial overlap:** points without a counterpart still get a neighbour and pull the result away. Reject pairs: keep the best fraction (*trimmed ICP*) or drop those above a robust threshold.
- **Point-to-plane ICP:** measure the distance to the tangent plane at $\mathbf q_i$ with normal $\mathbf n_i$, $\sum_i \big((R\mathbf p_i + \mathbf t - \mathbf q_i)^\top\mathbf n_i\big)^2$. Surfaces may slide along each other, so it needs far fewer iterations.

> **Formula (linearised point-to-plane step).** For a small rotation vector $\boldsymbol\omega$, $`R \approx I + [\boldsymbol\omega]_\times`$. Each pair gives one linear equation in 6 unknowns: $(\mathbf p_i \times \mathbf n_i)^\top\boldsymbol\omega + \mathbf n_i^\top\mathbf t = -(\mathbf p_i - \mathbf q_i)^\top\mathbf n_i$. Solve by least squares, update the pose, match again.

The normal of a point is the eigenvector with the smallest eigenvalue of the covariance matrix of its nearest neighbours.

## Common mistakes
> **Mistake.** Building $H$ from uncentred points; the translation then leaks into the rotation estimate.

> **Mistake.** Using $UV^\top$ instead of $VU^\top$ (that is the inverse rotation for $H = \sum \mathbf p_i \mathbf q_i^\top$). Swapping the roles of $P$ and $Q$ in $H$ swaps the formula too.

> **Pitfall.** Ignoring the determinant check; with noisy or nearly planar data the SVD can return a reflection.

> **Warning.** The method needs **known correspondences**. Without them (two raw scans) one alternates matching nearest neighbours and solving this closed form: the ICP algorithm. Collinear points leave the rotation about their line undetermined.

## Methods
- **Centering:** removes translation; $\mathbf t$ follows from the centroids.
- **Kabsch / Arun rotation:** SVD of the cross-covariance $H$, $R = VU^\top$ with reflection fix.
- **Closed-form scale:** ratio of projected dot products to the spread of $P$.
- **RANSAC:** 3-pair samples when some pairs are wrong.
- **ICP:** alternate nearest-neighbour matching and the closed form; point-to-plane converges faster.
- **Visual check:** plot $P$, $Q$ and $sRP + \mathbf t$ in one 3D figure.
