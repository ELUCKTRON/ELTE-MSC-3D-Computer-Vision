# 06 - Homography Estimation

> Summary of exercise sheet 06 of 3D Computer Vision. Not official material.

## What the lab asks
Given matching pixel pairs between two images (8 pairs from a feature file), estimate the homography $H$ that maps one image onto the other and use it to stitch the two photos into a panorama. The written tasks:

> **Exercise 1a.** Turn $\mathbf u' \sim H\mathbf u$ into a homogeneous linear system $A\mathbf h = 0$.

> **Exercise 1b.** Find a non-trivial optimal solution of that system.

> **Exercise 2.** Build the normalisation matrix $T$ for a set of points.

> **Exercise 3.** Given $T_1$, $T_2$ and the homography $H$ estimated in normalised coordinates, recover the homography in pixel coordinates.

> **Definition (homography).** An invertible $3 \times 3$ matrix $H$ acting on homogeneous pixel coordinates, $`\omega\,(u, v, 1)^\top = H\,(x, y, 1)^\top`$. It describes how a plane, or a scene seen from a purely rotating camera, appears in two views. It has 8 degrees of freedom (9 entries, overall scale irrelevant).

## 1a: the linear system
The third row gives the scale, $\omega = h_{31}x + h_{32}y + h_{33}$. Substituting it into the first two rows and multiplying out removes the fraction:

```math
u\,(h_{31}x + h_{32}y + h_{33}) = h_{11}x + h_{12}y + h_{13}
```

and the same for $v$ with the second row. Moving everything to one side yields two equations per pair, linear in $\mathbf h = (h_{11}, \dots, h_{33})^\top$:

```math
\begin{bmatrix} x & y & 1 & 0 & 0 & 0 & -ux & -uy & -u \\ 0 & 0 & 0 & x & y & 1 & -vx & -vy & -v \end{bmatrix}\mathbf h = \mathbf 0
```

> **Rule.** Each correspondence adds 2 rows; 8 unknowns up to scale need rank 8, so at least **4 pairs**, no three of them collinear.

> **Example.** The unit square $(0,0), (1,0), (1,1), (0,1)$ mapped to $(0,0), (2,0), (2,2), (0,2)$. The pair $(1,1) \to (2,2)$ gives the rows $[1, 1, 1, 0, 0, 0, -2, -2, -2]$ and $[0, 0, 0, 1, 1, 1, -2, -2, -2]$. The answer $H = \mathrm{diag}(2, 2, 1)$, i.e. $\mathbf h = (2,0,0,0,2,0,0,0,1)$, gives $2 - 2 = 0$ in both rows, as it should.

## 1b: solving $A\mathbf h = 0$
$\mathbf h = 0$ always solves it, so fix the scale with $`\|\mathbf h\| = 1`$ and minimise the algebraic error:

```math
\min_{\mathbf h} \|A\mathbf h\|^2 \quad \text{s.t.} \quad \mathbf h^\top \mathbf h = 1
```

With a Lagrange multiplier, $L = \mathbf h^\top A^\top A \mathbf h - \lambda(\mathbf h^\top \mathbf h - 1)$; setting the gradient to zero gives $`A^\top A\,\mathbf h = \lambda \mathbf h`$. So $\mathbf h$ is an eigenvector of $A^\top A$, and its cost equals the eigenvalue: $\mathbf h^\top A^\top A \mathbf h = \lambda$.

> **Rule.** The optimal $\mathbf h$ is the eigenvector of $A^\top A$ with the **smallest** eigenvalue, equivalently the last right singular vector of $A$ (last row of `Vt` from the SVD).

Finally reshape $\mathbf h$ row-wise to $3 \times 3$ and, if convenient, divide by $h_{33}$.

## 2: normalisation matrix
Pixel coordinates in the hundreds make the entries of $A$ (products like $ux$) differ by orders of magnitude, which hurts accuracy. So each point set is shifted to zero mean and scaled to unit-order size first.

> **Formula (normalisation).** With centroid $(\bar u, \bar v)$ and scale $s$:
> $`T = \begin{bmatrix} s & 0 & -s\bar u \\ 0 & s & -s\bar v \\ 0 & 0 & 1 \end{bmatrix}`$, which maps $(u, v)$ to $(s(u-\bar u),\ s(v-\bar v))$.

The lab chooses $s = \sqrt 2 / \sigma$ with $\sigma$ the mean of the standard deviations of the $u$ and $v$ coordinates. (The classic Hartley choice uses the mean distance from the centroid instead, so that this distance becomes $\sqrt 2$; both work.)

> **Example.** Points $(0,0), (2,0), (0,2), (2,2)$: centroid $(1,1)$, both standard deviations 1, so $s = \sqrt 2$ and $T$ sends $(2,2)$ to $(\sqrt 2, \sqrt 2)$.

## 3: denormalisation
Normalise both sides: $\tilde{\mathbf u} = T_1 \mathbf u$ (source) and $\tilde{\mathbf u}' = T_2 \mathbf u'$ (target), and estimate $\tilde H$ from $\tilde{\mathbf u}' \sim \tilde H \tilde{\mathbf u}$. Substituting gives $T_2 \mathbf u' \sim \tilde H T_1 \mathbf u$, and multiplying by $T_2^{-1}$:

> **Formula (denormalisation).** $`H = T_2^{-1}\, \tilde H\, T_1`$.

## Stitching
> **Method (normalised DLT and panorama).**
> 1. Compute $T_1$, $T_2$ and the normalised points.
> 2. Build $A$ from the normalised pairs and take the smallest eigenvector, giving $\tilde H$.
> 3. Denormalise to $H$.
> 4. Warp one image with `warpPerspective` onto a canvas wide enough for both, then paste the other image into its own region.

## What the last row does
For $H$ with last row $(h_{31}, h_{32}, h_{33})$ the divisor $w = h_{31}x + h_{32}y + h_{33}$ changes over the image: parts with large $w$ shrink, parts with small $w$ grow.

> **Property (vanishing points).** The direction $(d_x, d_y)$ is the point at infinity $(d_x, d_y, 0)$. An affine map keeps it at infinity, so parallels stay parallel. A homography with $h_{31}d_x + h_{32}d_y \neq 0$ sends it to a finite *vanishing point*, where all lines of this direction meet. All vanishing points lie on the *horizon*, the last row of $H^{-1}$ read as a line.

> **Example.** Identity with $h_{31} = 0.001$: horizontal lines, direction $(1, 0, 0)$, are mapped to $(1, 0, 0.001)$, the pixel $(1000, 0)$.

A camera looking at a flat poster ($Z = 0$) gives $H = K[\mathbf r_1\ \mathbf r_2\ \mathbf t]$, and $w$ is the depth of the poster point. Mapping the four corners of a photographed document back to a rectangle undoes this view (rectification).

> **Rule (when two photos fit one homography).** Either the scene is a plane, or the camera only turns about its centre: $H = KRK^{-1}$, whatever the depth. If the camera also moves by $\mathbf c$, near objects shift by about $`f\|\mathbf c\|/Z`$ pixels (parallax) and one $H$ is no longer enough.

## Automatic matches with RANSAC
> **Method.**
> 1. Detect keypoints with descriptors (SIFT) in both photos and match each to its nearest neighbour.
> 2. Ratio test: keep a match only if it is clearly better than the second best, $`d_1 < 0.75\,d_2`$.
> 3. RANSAC with samples of 4 pairs; an inlier has a transfer error $`\|\mathbf u' - H(\mathbf u)\|`$ below about 3 px.
> 4. Refit the normalised DLT on all inliers.

> **Example.** For $p = 0.99$, an inlier ratio of $0.25$ needs $\ln 0.01/\ln(1 - 0.25^4) \approx 1177$ samples, a ratio of $0.9$ only 5. This is why the ratio test pays off.

For the panorama canvas, map the corners of the warped photo first and shift everything so that no coordinate is negative. Averaging the overlap softens the visible seam; a smooth weight (feathering) removes it.

## Common mistakes
> **Mistake.** Computing normalised points but feeding the raw pixels to the solver (or forgetting step 3). Normalisation only helps if the whole chain normalise, solve, denormalise is used.

> **Pitfall.** Direction: if $H$ maps image-1 pixels to image-2 pixels, warping image 2 into the frame of image 1 needs $H^{-1}$. A swapped direction produces an obviously wrong panorama.

> **Warning.** The algebraic error $`\|A\mathbf h\|`$ is not a distance in pixels; with outliers in the matches the plain DLT breaks down, so in practice it is wrapped in RANSAC.

## Methods
- **DLT:** two linear equations per correspondence, stacked into $A\mathbf h = 0$.
- **Constrained least squares:** smallest eigenvector of $A^\top A$ (or SVD of $A$).
- **Point normalisation:** shift to centroid, scale to unit order, via $T$.
- **Denormalisation:** $H = T_2^{-1}\tilde H T_1$.
- **Robust estimation:** feature matches, ratio test, RANSAC with 4 pairs, refit.
- **Image stitching:** warp one image by $H$ onto a larger canvas and overlay the other.
