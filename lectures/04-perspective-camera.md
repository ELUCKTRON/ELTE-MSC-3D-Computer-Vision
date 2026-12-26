# 04 - Perspective Camera, Homography and Calibration

> Summary of lecture 04 of 3D Computer Vision. Not official material.

## The pinhole (perspective) camera
A real lens is complicated, but geometrically it behaves almost like a pinhole: every scene point is joined to one centre $C$ by a straight ray, and the image is where that ray crosses the image plane. Colours/brightness and lens distortion are handled separately.

> **Definition (camera terms).** *Focal point* $C$: the centre of projection. *Optical axis*: the line through $C$ perpendicular to the image plane. *Focal length* $f$: distance from $C$ to the image plane. *Principal point* $(u_0, v_0)$: where the optical axis hits the image plane. *Optical ray*: line from $C$ through a scene point.

Three coordinate frames appear: world $\mathbf{X} = [X,Y,Z]^T$, camera $`\mathbf{X}_c = [X_c,Y_c,Z_c]^T`$, and image $\mathbf{u} = [u,v]^T$ (pixels). Homogeneous versions append a $1$.

> **Formula (world to camera).** $`\mathbf{X}_c = R(\mathbf{X} - \mathbf{t})`$, where $\mathbf{t}$ is the camera centre in world coordinates and $R$ its orientation. In homogeneous form $`\mathbf{X}_c = R\,[I \mid -\mathbf{t}]\,[\mathbf{X}^T, 1]^T`$.

> **Formula (projection to pixels).** $u = f k_u \dfrac{X_c}{Z_c} + u_0, \quad v = f k_v \dfrac{Y_c}{Z_c} + v_0$, with $k_u, k_v$ the pixel densities (pixels per unit length).

Division by depth $Z_c$ is what makes distant objects smaller.

> **Formula (intrinsic matrix and full projection).**
>
> ```math
> K = \begin{bmatrix} f k_u & s & u_0 \\ 0 & f k_v & v_0 \\ 0 & 0 & 1 \end{bmatrix}, \qquad \lambda \begin{bmatrix} u \\ v \\ 1 \end{bmatrix} = \underbrace{K R\,[I \mid -\mathbf{t}]}_{P} \begin{bmatrix} \mathbf{X} \\ 1 \end{bmatrix}
> ```
>
> $K$ is upper triangular; skew $s$ is normally $0$, leaving four realistic intrinsics. $P$ is $3\times 4$ with 11 DoF (5 in $K$, 3 in $R$, 3 in $\mathbf{t}$). $\lambda$ is an unknown scale (the depth).

> **Example.** $f k_u = f k_v = 800$, $(u_0,v_0) = (320, 240)$, point in camera frame $(0.5, 0.25, 2)$. Then $u = 800\cdot 0.25 + 320 = 520$ and $v = 800 \cdot 0.125 + 240 = 340$. Doubling the depth to $4$ moves it to $(420, 290)$, closer to the principal point.

The same 3D point lands at different pixels in different views; such matching pixel pairs are called *correspondences* and are the input of most later methods.

## Weak-perspective and affine cameras
If the object is far away compared with its own depth range, all its points have roughly the same depth $\bar Z_c$. Then the camera first projects the object orthogonally onto a plane at depth $\bar Z_c$ parallel to the image, and then scales it.

> **Formula (weak perspective).** With $q = f k / \bar Z_c$ and $`\mathbf{r}_1^T, \mathbf{r}_2^T`$ the first two rows of $R$:
>
> ```math
> u = q\,\mathbf{r}_1^T(\mathbf{X} - \mathbf{t}) + u_0, \qquad v = q\,\mathbf{r}_2^T(\mathbf{X} - \mathbf{t}) + v_0
> ```
>
> i.e. $\mathbf{u} = M\mathbf{X} + \mathbf{b}$ with a $2\times 3$ matrix $M$. The principal point no longer matters and is usually set to $0$.

> **Rule (when it is valid).** The error relative to true perspective is about $\Delta / \bar Z_c$ times the image coordinate, where $\Delta$ is a point's distance from the average depth plane. So weak perspective is fine when $\Delta \ll \bar Z_c$.

| Model | DoF | Note |
|---|---|---|
| general affine $\mathbf{u} = M_{2\times3}\mathbf{X} + \mathbf{t}$ | 8 | $M$ of rank 2 |
| weak perspective | 7 | ortho + scale, $k_u \ne k_v$ allowed |
| scaled orthographic | 6 | ortho + one isotropic scale |
| orthographic | 5 | $R$ and two translations only |
| perspective | 11 | full pinhole |

Weak perspective keeps the size change with distance but drops perspective distortion inside the object; orthographic drops both. Affine models have no projective scale, fewer parameters and closed-form solutions (e.g. factorisation), but are poor for close-up scenes.

## Back-projection
Inverting the projection gives a ray, not a point: depth is lost.

> **Formula (ray in camera frame).** $`\mathbf{X}_c = Z_c\, K^{-1} [u, v, 1]^T`$ for any $Z_c > 0$.

> **Formula (ray in homogeneous world coordinates).** $\mathbf{X}(\lambda) = \lambda P^{+}\mathbf{u} + (1-\lambda)\mathbf{C}$, with $P^{+} = P^T(PP^T)^{-1}$ the pseudo-inverse and $\mathbf{C}$ the null vector of $P$ ($P\mathbf{C} = \mathbf{0}$).

> **Example.** With the $K$ above, pixel $(520, 340)$ back-projects to $`Z_c\,(0.25, 0.125, 1)`$: the point at depth $2$ is $(0.5, 0.25, 2)$, but $(1, 0.5, 4)$ projects to the same pixel.

Recovering the 3D point needs at least two calibrated views and a correspondence; intersecting the rays is called *triangulation*.

## Homography
> **Definition.** A homography is an invertible linear map of homogeneous coordinates, $\mathbf{u}' \simeq H\mathbf{u}$ ($H$ a non-singular $3\times 3$ matrix for the plane). It maps lines to lines. $H$ has 9 entries but 8 DoF because scale does not matter.

| Class | Form of $H$ | DoF |
|---|---|---|
| projective | any non-singular $H$ | 8 |
| affine | $`[A \; \mathbf{t};\ \mathbf{0}^T \; 1]`$ | 6 |
| similarity | $`[sR \; \mathbf{t};\ \mathbf{0}^T \; 1]`$, $s>0$ | 4 |
| Euclidean | $`[R \; \mathbf{t};\ \mathbf{0}^T \; 1]`$ | 3 |

Two situations give an exact homography between two images:
1. **A planar scene.** Put the plane at $Z = 0$; then the third column of each $P$ drops out, each camera becomes an invertible $3\times3$ map $\tilde P_k$, and $`\mathbf{u}_2 \simeq \tilde P_2 \tilde P_1^{-1}\mathbf{u}_1`$. Use: inverse perspective mapping, i.e. a bird's-eye view of the road for driver assistance.
2. **Pure rotation** (same centre). $`\mathbf{u}_2 \simeq K_2 R_2 R_1^T K_1^{-1} \mathbf{u}_1`$. Use: panorama stitching.

## Estimating a homography (DLT)
Write $`\mathbf{h}_i^T`$ for row $i$ of $H$. Then $`u' = \mathbf{h}_1^T\mathbf{u} / \mathbf{h}_3^T\mathbf{u}`$ and $`v' = \mathbf{h}_2^T\mathbf{u} / \mathbf{h}_3^T\mathbf{u}`$. Multiplying out the denominator gives two equations linear in $\mathbf{h} = [h_{11}, \dots, h_{33}]^T$:

> **Formula (two rows per correspondence).**
>
> ```math
> \begin{bmatrix} u & v & 1 & 0 & 0 & 0 & -u'u & -u'v & -u' \\ 0 & 0 & 0 & u & v & 1 & -v'u & -v'v & -v' \end{bmatrix}\mathbf{h} = \mathbf{0}
> ```
>
> Stack all points into $A\mathbf{h} = \mathbf{0}$; minimise $`\|A\mathbf{h}\|`$ subject to $`\|\mathbf{h}\| = 1`$: $\mathbf{h}$ is the eigenvector of $A^TA$ with the smallest eigenvalue (equivalently the last right singular vector of $A$).

At least 4 correspondences are needed (8 equations for 8 DoF); with exactly 4 noise-free points $A$ has rank 8 and the solution is exact.

> **Example.** Correspondence $(1,2) \to (3,5)$ contributes rows $[1, 2, 1, 0, 0, 0, -3, -6, -3]$ and $[0, 0, 0, 1, 2, 1, -5, -10, -5]$.

> **Rule (normalise first).** Move each point set's centroid to the origin and scale so the mean distance is $\sqrt2$ (transforms $T_1, T_2$). Estimate $H'$ on normalised data, then undo: $H = T_2^{-1} H' T_1$. Why: pixel values near $1000$ next to $1$ make $A$ badly conditioned.

> **Pitfall.** The linear method minimises an *algebraic* error with no geometric meaning and is not robust - one bad match can ruin it. Use it with RANSAC and as a starting point only.

**Non-linear refinement.** Starting from the linear result, minimise a geometric error with Levenberg-Marquardt: the transfer error $`\sum_i d(\mathbf{u}'_i, H\mathbf{u}_i)^2`$ (optionally symmetric, adding $`d(\mathbf{u}_i, H^{-1}\mathbf{u}'_i)^2`$), or the reprojection error, which also refines corrected points ($9 + 2m$ unknowns). More accurate and easy to robustify, but slower and prone to local minima.

## Camera calibration
Calibration estimates the intrinsics $K$ (and usually also the pose $R, \mathbf{t}$) from images of a known target. It is done before 3D reconstruction; better calibration directly means better 3D. (Self-calibration without a target exists but is harder and less accurate.)

### With a 3D calibration object
Known 3D points $`\mathbf{X}_i`$ and their pixels $`\mathbf{u}_i`$ give, exactly like the homography case, two equations per point in the 12 entries of $P$:

```math
\begin{bmatrix} \mathbf{X}_i^T & 1 & \mathbf{0}^T & 0 & -u_i\mathbf{X}_i^T & -u_i \\ \mathbf{0}^T & 0 & \mathbf{X}_i^T & 1 & -v_i\mathbf{X}_i^T & -v_i \end{bmatrix}\mathbf{p} = \mathbf{0}
```

$P$ has 11 DoF, so at least 6 points are needed; solve by SVD with $`\|\mathbf{p}\| = 1`$ (after normalising 2D and 3D points). A box needs only one image but is hard to build precisely.

> **Method (decompose $P$).** The left $3\times3$ block equals $KR$: split it by RQ decomposition into upper-triangular $K$ and orthonormal $R$. The last column is $`\mathbf{p}_4 = -KR\mathbf{t}`$, so $`\mathbf{t} = -R^T K^{-1}\mathbf{p}_4`$.

### With a chessboard (Zhang's method)
A printed chessboard is cheap and its corners are easy to detect with sub-pixel accuracy. Several images with different board orientations are needed.

1. Fix the world frame on the board ($Z = 0$). Then $`\mathbf{u} \simeq K[\mathbf{r}_1\; \mathbf{r}_2\; \mathbf{t}]\,[X, Y, 1]^T`$, so each image gives a homography $`H = [\mathbf{h}_1\, \mathbf{h}_2\, \mathbf{h}_3] \simeq K[\mathbf{r}_1\; \mathbf{r}_2\; \mathbf{t}]`$.
2. Because $`\mathbf{r}_1, \mathbf{r}_2`$ are orthonormal, with $S = K^{-T}K^{-1}$:

> **Formula (Zhang constraints).** $`\mathbf{h}_1^T S \mathbf{h}_2 = 0`$ and $`\mathbf{h}_1^T S \mathbf{h}_1 = \mathbf{h}_2^T S \mathbf{h}_2`$.

3. These are linear in the entries of the symmetric $S$ (5 unknowns up to scale). Two equations per image, so at least 3 images; more for accuracy and robustness.
4. Recover $K$ from $S$ in closed form (e.g. Cholesky of $S$ gives $K^{-1}$).
5. Pose per image: $`[\mathbf{r}_1\; \mathbf{r}_2\; \mathbf{t}] \simeq K^{-1}H`$ (scale so $`\|\mathbf{r}_1\| = 1`$) and $`\mathbf{r}_3 = \mathbf{r}_1 \times \mathbf{r}_2`$.
6. Refine everything, including distortion, by non-linear optimisation.

### Lens distortion
Cheap and wide-angle lenses bend straight lines: *barrel* (bulging outward, more common with short focal lengths) or *pincushion* (pinched inward).

> **Formula (radial distortion).** $`\hat{\mathbf{u}} = \mathbf{u}_c + L(r)(\mathbf{u} - \mathbf{u}_c)`$ with $L(r) = 1 + \kappa_1 r^2 + \kappa_2 r^4 + \kappa_3 r^6$, $`r = \|\mathbf{u} - \mathbf{u}_c\|`$. Here $\mathbf{u}$ is the measured and $\hat{\mathbf{u}}$ the corrected point; centre $`\mathbf{u}_c`$ usually the principal point; $\kappa_i$ are small.

> **Example.** $\kappa_1 = -0.1$, others $0$, normalised point at $r = 0.5$: $L = 1 - 0.025 = 0.975$, so the correction moves the point $`2.5\%`$ toward the centre.

OpenCV adds *tangential* terms $p_1, p_2$ (lens not parallel to the sensor), e.g. $\hat x = x L + 2p_1 xy + p_2(r^2 + 2x^2)$. They complement radial distortion; they do not replace it. OpenCV applies its model in the other direction, from the ideal normalised point $(x, y)$ to the distorted one, so there barrel distortion means a negative first coefficient.

## In one minute
- Pinhole model: $\lambda\mathbf{u} = KR[I \mid -\mathbf{t}]\mathbf{X}$; $P$ is $3\times 4$ with 11 DoF; $K$ holds $fk_u, fk_v, u_0, v_0$, $R, \mathbf{t}$ the pose.
- Weak perspective replaces the per-point depth by an average one: linear, no scale ambiguity, valid only for distant shallow scenes.
- A pixel back-projects to a ray; 3D points need two views (triangulation).
- Planar scenes and pure rotations give homographies; estimate with normalised DLT (4+ points), then refine geometrically.
- Calibrate with a 3D object (DLT for $P$, then RQ split) or with a chessboard (homographies, $S = K^{-T}K^{-1}$, 3+ images).
- Model radial (and tangential) distortion inside the final non-linear refinement.
