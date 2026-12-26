# 07 - Camera Calibration

> Summary of exercise sheet 07 of 3D Computer Vision. Not official material.

## What the lab asks
Recover a real camera's parameters from photos of checkerboards, in two ways:

1. **3D target + DLT:** one photo of two perpendicular checkerboard faces; estimate the full $3 \times 4$ projection matrix $P$ and split it into $K$, $R$, $\mathbf t$.
2. **Planar target (Zhang's method):** many photos of one flat checkerboard; estimate a homography per photo and get $K$ from all of them.

> **Formula (projection model).** $\tilde{\mathbf u} \sim P\tilde{\mathbf X}$ with $P = K[R \mid \mathbf t]$, $`K = \begin{bmatrix} f_x & \gamma & c_x \\ 0 & f_y & c_y \\ 0 & 0 & 1 \end{bmatrix}`$ ($\gamma$ = skew, usually near 0).

## Getting point correspondences
- Detect the inner corners of the checkerboard (`findChessboardCorners`) and refine them to sub-pixel accuracy (`cornerSubPix`).
- Assign each corner its world coordinates: grid index times the square size (0.1 m in the lab). On the 3D target one face lies in the plane $z = 0$, the other in $x = 0$.

> **Pitfall.** The detector returns corners in its own row order. The world-coordinate list must follow exactly the same order, otherwise every equation pairs the wrong points. Plotting both lists with index labels is a quick check.

## Part 1: DLT with a 3D target
Writing out $u = (\mathbf p_1^\top \tilde{\mathbf X})/(\mathbf p_3^\top \tilde{\mathbf X})$ and the same for $v$, then clearing the fraction, gives two linear equations per point in the 12 entries of $P$:

```math
\begin{bmatrix} \tilde{\mathbf X}^\top & \mathbf 0^\top & -u\,\tilde{\mathbf X}^\top \\ \mathbf 0^\top & \tilde{\mathbf X}^\top & -v\,\tilde{\mathbf X}^\top \end{bmatrix} \mathbf p = \mathbf 0, \qquad \tilde{\mathbf X} = (x, y, z, 1)^\top
```

> **Rule.** 11 unknowns up to scale, so at least 6 points, and they must **not** all lie in one plane (a planar target makes the system degenerate for $P$).

Solve as in the homography lab: minimise $`\|A\mathbf p\|`$ with $`\|\mathbf p\| = 1`$, i.e. take the eigenvector of $A^\top A$ with the smallest eigenvalue, reshape to $3 \times 4$, and fix the scale (e.g. $P_{34} = 1$). Check by re-projecting all world points and comparing with the detected corners (the lab gets errors of about 1 to 2 px).

### Decomposing $P$
> **Method.**
> 1. Left $3 \times 3$ block $M = KR$: upper-triangular times orthogonal, so an **RQ decomposition** gives $K$ and $R$.
> 2. Last column $\mathbf p_4 = K\mathbf t$, so $\mathbf t = K^{-1}\mathbf p_4$.
> 3. Clean up: divide $K$ by $K_{33}$; if a diagonal entry of $K$ is negative, flip the sign of that column of $K$ and the matching row of $R$; make sure $\det R = +1$ (otherwise negate $P$ and redo).

> **Example.** $K$ with $f_x = f_y = 500$, $(c_x, c_y) = (250, 200)$, $R = I$, $\mathbf t = (0, 0, 2)$. Then $P$ has rows $(500, 0, 250, 500)$, $(0, 500, 200, 400)$, $(0, 0, 1, 2)$.
> - Point $(1, 1, 0)$: $P\tilde{\mathbf X} = (1000, 900, 2)$, pixel $(500, 450)$.
> - Decomposition: $M = K$, so RQ returns $K$ and $R = I$; $\mathbf t = K^{-1}(500, 400, 2)^\top = (0, 0, 2)$.

## Part 2: Zhang's method with a planar target
Put the board in the plane $Z = 0$. The third column of $R$ then drops out:

```math
\tilde{\mathbf u} \sim K[\mathbf r_1\ \mathbf r_2\ \mathbf t]\,(X, Y, 1)^\top
```

so each view is a homography $H = [\mathbf h_1\ \mathbf h_2\ \mathbf h_3] = \lambda K[\mathbf r_1\ \mathbf r_2\ \mathbf t]$, estimated from 9-unknown DLT exactly like in lab 06.

Because $\mathbf r_1, \mathbf r_2$ are orthonormal, with $B = K^{-\top}K^{-1}$ (symmetric, 6 unknowns):

> **Formula (Zhang's constraints per view).** $`\mathbf h_1^\top B\, \mathbf h_2 = 0`$ and $`\mathbf h_1^\top B\, \mathbf h_1 = \mathbf h_2^\top B\, \mathbf h_2`$.

Both are linear in the 6 entries of $B$, so every view gives 2 rows of a system $V\mathbf b = 0$.

> **Rule.** $B$ has 5 degrees of freedom (6 entries up to scale), so at least **3 views** in different orientations are needed (2 if the skew is fixed to zero). The lab uses 20.

> **Method (Zhang).**
> 1. Per image: detect corners, estimate $H_i$.
> 2. Stack 2 rows per $H_i$ into $V$; solve $V\mathbf b = 0$ by SVD (last right singular vector).
> 3. Read $c_y$, $\lambda$, $f_x$, $f_y$, $\gamma$, $c_x$ from $\mathbf b$ with the closed-form expressions (or factor $B$ by Cholesky).
> 4. Per view: $`\lambda = 1/\|K^{-1}\mathbf h_1\|`$, $\mathbf r_1 = \lambda K^{-1}\mathbf h_1$, $\mathbf r_2 = \lambda K^{-1}\mathbf h_2$, $\mathbf r_3 = \mathbf r_1 \times \mathbf r_2$, $\mathbf t = \lambda K^{-1}\mathbf h_3$.

In the lab the result is $f_x \approx 744$, $f_y \approx 756$, principal point $\approx (520, 299)$ and a skew near zero.

## Lens distortion and full calibration
Wide-angle lenses bend straight lines, so no homography fits the board and the closed form fails. The model needs a distortion step between projection and $K$.

> **Formula (distortion model of OpenCV).** With $x = X_c/Z_c$, $y = Y_c/Z_c$, $r^2 = x^2 + y^2$ and $L = 1 + k_1r^2 + k_2r^4 + k_3r^6$:
> $$x_d = xL + 2p_1xy + p_2(r^2 + 2x^2), \qquad y_d = yL + p_1(r^2 + 2y^2) + 2p_2xy$$
> then $u = f_x x_d + c_x$, $v = f_y y_d + c_y$. $k_i$ are radial ($k_1 < 0$: barrel, $k_1 > 0$: pincushion), $p_i$ tangential coefficients.

> **Example.** $k_1 = -0.2$, all others $0$, point $(0.5, 0)$: $L = 1 - 0.2 \cdot 0.25 = 0.95$, so $x_d = 0.475$. With $f_x = 600$ the pixel moves $15$ px towards the principal point.

> **Method (`calibrateCamera`).**
> 1. Start from the closed-form $K$ and the pose of each view.
> 2. Minimise the sum of squared re-projection errors over all views with Levenberg-Marquardt: 4 intrinsics, 5 distortion coefficients and 6 pose parameters per view, $9 + 6n$ unknowns.
> 3. Judge the result by the RMS error, best on views that were *not* used for the fit: more parameters always lower the error on the used ones.

**Undistorting** is an inverse warp: for each pixel of the ideal image go to normalised coordinates, apply the distortion, multiply by $K$ and interpolate the photo there. Afterwards straight lines are straight and all pinhole methods apply again.

> **Tip.** Use 10 to 20 views, tilt the board in different directions (parallel views all give the same equations) and let it reach the image borders, where distortion is largest.

## Common mistakes
> **Mistake.** Skipping the scale $\lambda$ in step 4: the columns of $K^{-1}H$ then are not unit vectors (the lab's $\mathbf r_1$ has length about 0.55), so $R$ is not a rotation and $\mathbf t$ has the wrong size.

> **Mistake.** Accepting the raw RQ output: it may contain negative focal lengths and a reflection; the sign fix of step 3 is required.

> **Warning.** The DLT minimises an algebraic error and ignores lens distortion. Real calibration refines all parameters (including distortion) by non-linear least squares on the pixel re-projection error.

## Methods
- **Corner detection:** chessboard detector plus sub-pixel refinement; world points from grid indices.
- **DLT for $P$:** 2 rows per 3D-2D pair, smallest eigenvector, needs non-coplanar points.
- **RQ decomposition:** $P \to K, R, \mathbf t$ with sign and scale clean-up.
- **Zhang's method:** one homography per view, two linear constraints on $B = K^{-\top}K^{-1}$, then intrinsics and per-view extrinsics.
- **Distortion:** radial and tangential terms, refined together with $K$ and all poses on the pixel error.
- **Re-projection check:** project world points with the estimate and compare with detections.
