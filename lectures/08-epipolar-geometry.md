# 08 - Epipolar Geometry and Stereo Vision

> Summary of lecture 08 of 3D Computer Vision. Not official material.

## Depth from images
One calibrated image fixes each pixel's ray, not its depth. Single-view cues (shading, texture, photometric stereo with several lights, parallel/perpendicular lines in buildings) give surface orientation at best. Most are fragile; photometric stereo is robust but can be ambiguous. So real depth needs **two or more calibrated views plus correspondences**, combined by **triangulation**.

> **Definition (baseline and disparity).** The *baseline* $b$ is the distance between the two camera centres. The *disparity* $d$ is how far the same scene point shifts between the two images.

- **Narrow baseline** (standard stereo rig): images look alike and matching is easy, but disparities are small, so depth is coarse and comes in discrete layers.
- **Wide baseline**: bigger disparities and better depth, but stronger viewpoint distortion, more occlusion and harder matching.

## Epipolar geometry
Searching a match over the whole second image is a 2D problem. Geometry reduces it to 1D.

> **Definition.** The *epipoles* $`\mathbf{e}_1, \mathbf{e}_2`$ are where the baseline $C_1C_2$ pierces each image plane. Any plane containing the baseline is an *epipolar plane*; it cuts the images in two corresponding *epipolar lines* $`\mathbf{l}_1, \mathbf{l}_2`$. All epipolar lines of an image pass through its epipole.

> **Rule (epipolar constraint).** The ray of $`\mathbf{u}_1`$, the baseline and the ray of $`\mathbf{u}_2`$ lie in one plane. Hence the match of $`\mathbf{u}_1`$ must lie on the epipolar line $`\mathbf{l}_2`$ in the second image.

## Essential matrix (calibrated cameras)
Use normalised coordinates $\mathbf{p} = K^{-1}\mathbf{u}$ and put camera 2 at rotation $R$, translation $\mathbf{t}$ relative to camera 1. Coplanarity of the two rays and $\mathbf{t}$ means $`\mathbf{p}_2 \cdot (\mathbf{t} \times R\mathbf{p}_1) = 0`$.

> **Formula (essential matrix).** $`\mathbf{p}_2^T E\, \mathbf{p}_1 = 0`$ with $`E = [\mathbf{t}]_\times R`$, where
>
> ```math
> [\mathbf{a}]_\times = \begin{bmatrix} 0 & -a_3 & a_2 \\ a_3 & 0 & -a_1 \\ -a_2 & a_1 & 0 \end{bmatrix}, \qquad [\mathbf{a}]_\times \mathbf{b} = \mathbf{a} \times \mathbf{b}.
> ```

> **Property (of $E$).** 5 DoF (3 rotation + 3 translation $-$ 1 for scale). Rank 2, with two equal non-zero singular values. It yields $R$ and $\mathbf{t}$ by SVD, but $\mathbf{t}$ only up to scale and sign.

> **Example (sideways motion).** $R = I$, $\mathbf{t} = (1,0,0)$. Then $`E\mathbf{p}_1 = \mathbf{t}\times\mathbf{p}_1 = (0, -1, y_1)`$ and the constraint becomes $y_1 - y_2 = 0$: matches lie on the same image row - exactly the standard stereo case.

## Fundamental matrix (uncalibrated cameras)
> **Formula.** In raw pixel coordinates $`\mathbf{u}_2^T F\,\mathbf{u}_1 = 0`$ with $F = K_2^{-T} E K_1^{-1}$.

> **Property (of $F$).** 7 DoF (9 entries $-$ scale $-$ the constraint $\det F = 0$). Rank 2, so it is singular and cannot be inverted. Epipolar lines: $`\mathbf{l}_2 = F\mathbf{u}_1`$, $`\mathbf{l}_1 = F^T\mathbf{u}_2`$. Epipoles are null vectors: $`F\mathbf{e}_1 = \mathbf{0}`$, $`F^T\mathbf{e}_2 = \mathbf{0}`$.

## Estimating F: normalised eight-point method
Each correspondence gives one linear equation in $\mathbf{f} = [f_{11}, f_{12}, \dots, f_{33}]^T$:

```math
[\,u_2u_1,\; u_2v_1,\; u_2,\; v_2u_1,\; v_2v_1,\; v_2,\; u_1,\; v_1,\; 1\,]\;\mathbf{f} = 0
```

> **Method (normalised 8-point).**
> 1. Normalise each image's points separately ($T_1$, $T_2$): centroid to origin, mean distance $\sqrt2$. Not optional - without it the result is unreliable.
> 2. Stack $N \ge 8$ rows into $A\mathbf{f} = \mathbf{0}$; take $\mathbf{f}$ as the last column of $V$ in $A = UDV^T$ (smallest singular value, $`\|\mathbf{f}\| = 1`$).
> 3. Enforce rank 2: with $`\hat F = U\,\mathrm{diag}(\sigma_1,\sigma_2,\sigma_3)V^T`$, replace it by $`U\,\mathrm{diag}(\sigma_1,\sigma_2,0)V^T`$, the nearest singular matrix in Frobenius norm.
> 4. Denormalise: $F = T_2^T \hat F T_1$.

> **Example (one row).** Match $(1,2) \to (3,4)$ gives the row $[3, 6, 3, 4, 8, 4, 1, 2, 1]$.

With noise $A$ has full rank 9, so we only minimise the algebraic error $`\|A\mathbf{f}\|`$. With exactly 8 clean points the rank is 8 and the null vector is exact.

> **Mistake (skipping step 3).** If $\det F \ne 0$, the epipolar lines do not all meet in one epipole, and everything built on them (rectification, reconstruction) gets worse.

> **Formula (epipoles from F).** SVD $F = UDV^T$: $`\mathbf{e}_1`$ is the last column of $V$, $`\mathbf{e}_2`$ the last column of $U$.

Like homography DLT it is fast but not robust: wrap it in RANSAC. The *seven-point method* imposes $\det F = 0$ on a mix of the two null vectors (up to 3 solutions), ideal for minimal samples. For best accuracy refine with a geometric error, e.g. point-to-epipolar-line distance $`|\mathbf{u}_2^T F\mathbf{u}_1| / \|(F\mathbf{u}_1)_{1:2}\|`$, or its symmetric sum over both images, by numerical optimisation.

## Standard stereo and depth precision
Two identical cameras, parallel optical axes, coplanar image planes, aligned rows. With focal length $f$, baseline $b$ and disparity $d = u_1 - u_2$:

> **Formula (standard stereo triangulation).** $Z = \dfrac{bf}{d}$, and $X$, $Y$ follow by scaling the image coordinates by $b/d$.

> **Rule (precision).** $\dfrac{|\Delta Z|}{Z} = \dfrac{|\Delta d|}{|d|}$: the relative depth error shrinks as disparity grows. Far points have tiny disparity, so poor depth; a longer baseline or higher resolution increases $d$ and helps.

> **Example.** $b = 0.1$ m, $f = 700$ px, $d = 14$ px gives $Z = 70/14 = 5$ m. A one-pixel matching error is $`1/14 \approx 7\%`$, about $0.36$ m.

## Rectification
Rectification warps both images with homographies so that the epipoles move to infinity and corresponding epipolar lines become the same image row. Then matching is a 1D search along rows and standard stereo formulas apply. Only $F$ is needed; knowing $K$ helps.

- The warp is not unique; pick the least distorting one. It must be very accurate, or rows drift apart.
- With wide baselines it distorts images heavily and changes their size and shape, which hurts feature matching.
- Not strictly necessary: with $F$ known one can search along epipolar lines in the original images and avoid resampling noise.

## 3D reconstruction from two views
| Type | Known | Result |
|---|---|---|
| fully calibrated | $K$, $R$, $\mathbf{t}$ | true 3D, true scale |
| metric | $K$ only, $\ge 8$ matches | up to a similarity (unknown scale) |
| projective | nothing, $\ge 8$ matches | up to a $4\times4$ projective transform |

### Triangulation
Rays from both cameras rarely intersect exactly because of noise. Work in camera 1's frame with normalised points $`\mathbf{p}_1, \mathbf{p}_2`$. In this section $\mathbf{t}$ is the *centre* of camera 2, i.e. $`\mathbf{X}_2 = R(\mathbf{X}_1 - \mathbf{t})`$, and its ray direction is $`R^T\mathbf{p}_2`$. With the convention of the essential matrix, $`\mathbf{X}_2 = R\mathbf{X}_1 + \mathbf{t}`$, the centre is $-R^T\mathbf{t}$ instead.

> **Method (midpoint).** Let $`\mathbf{w} = \mathbf{p}_1 \times R^T\mathbf{p}_2`$, perpendicular to both rays. Solve the $3\times3$ linear system $`a\,\mathbf{p}_1 + c\,\mathbf{w} = \mathbf{t} + b\,R^T\mathbf{p}_2`$ for $a, b, c$; the estimate is the midpoint of $`a\mathbf{p}_1`$ and $`\mathbf{t} + bR^T\mathbf{p}_2`$. Fails for parallel rays.

> **Method (linear / DLT).** From $\lambda\mathbf{u} = P\mathbf{X}$ eliminate $\lambda$: $`u\,\mathbf{p}^{3T}\mathbf{X} = \mathbf{p}^{1T}\mathbf{X}`$ and $`v\,\mathbf{p}^{3T}\mathbf{X} = \mathbf{p}^{2T}\mathbf{X}`$ ($\mathbf{p}^{iT}$ = row $i$ of $P$). Two cameras give 4 equations in homogeneous $\mathbf{X}$; solve by SVD and divide by the last coordinate.

Afterwards refine all points $`\mathbf{X}_i`$ and the pose $R, \mathbf{t}$ by minimising reprojection error (intrinsics fixed), initialised by linear triangulation and the decomposed $E$.

### Pose from the essential matrix
Get $E = K_2^T F K_1$, fix $P_1 = [I \mid \mathbf{0}]$ and the baseline length to 1.

> **Formula (four candidates).** $`E = U\,\mathrm{diag}(1,1,0)V^T`$,
>
> ```math
> W = \begin{bmatrix} 0 & -1 & 0 \\ 1 & 0 & 0 \\ 0 & 0 & 1 \end{bmatrix}, \quad R \in \{UWV^T,\; UW^TV^T\}, \quad \mathbf{t} = \pm\,\mathbf{u}_3
> ```
>
> ($`\mathbf{u}_3`$ = last column of $U$). Flip the sign of $R$ if $\det R < 0$.

The four combinations are: cameras swapped, and the configuration mirrored through the baseline. **Only one puts the triangulated points in front of both cameras** (cheirality check) - test a few points and keep that one.

### Projective reconstruction
Without $K$, if $P_k$ and $\mathbf{X}$ explain the images, so do $P_kH$ and $H^{-1}\mathbf{X}$ for any invertible $4\times4$ $H$. One picks the canonical $P_1 = [I \mid \mathbf{0}]$ and builds $P_2$ from $F$. Upgrading to metric needs extra knowledge: either 5 points with known 3D positions (estimate $H$ directly), or a *stratified* path projective $\to$ affine $\to$ metric using parallel and perpendicular lines in the scene.

## Planar motion (vehicle camera)
A car moves on a flat road: it rotates about the vertical $Y$ axis by $\theta$ and translates in the $XZ$ plane in direction $\varphi$, so $\mathbf{t} = (\cos\varphi, 0, \sin\varphi)$. Two video frames form a stereo pair with only 2 unknowns.

> **Formula (planar-motion essential matrix).**
>
> ```math
> E \simeq \begin{bmatrix} 0 & -\sin\varphi & 0 \\ \sin(\theta+\varphi) & 0 & -\cos(\theta+\varphi) \\ 0 & \cos\varphi & 0 \end{bmatrix}
> ```
>
> Only 4 entries are non-zero. With $K = \mathrm{diag}(f,f,1)$ (semi-calibrated) $F = K^{-T}EK^{-1}$ has the same pattern.

- Calibrated: 2 correspondences suffice; semi-calibrated: 3. Tiny minimal samples make RANSAC very fast.
- Each match gives one linear equation in $`\mathbf{v}_1 = (\cos\varphi, \sin\varphi)`$ and $`\mathbf{v}_2 = (\cos(\theta+\varphi), \sin(\theta+\varphi))`$: $`A_1\mathbf{v}_1 + A_2\mathbf{v}_2 = \mathbf{0}`$.
- Eliminate $`\mathbf{v}_1`$ and use $`\|\mathbf{v}_1\| = \|\mathbf{v}_2\| = 1`$: $`\mathbf{v}_2`$ lies on both the unit circle and an ellipse $`\mathbf{v}_2^T B\mathbf{v}_2 = 1`$. Diagonalising $B$ turns this into a $2\times2$ linear system in the squared coordinates, giving up to four candidates (as in general stereo).

> **Example (sanity check).** $\theta = 0$, $\varphi = 0$ (pure sideways move): $E$ has only the entries $-1$ at $(2,3)$ and $1$ at $(3,2)$, the same matrix as the sideways-motion example above.

## In one minute
- Depth needs two views: correspondences plus triangulation; baseline trades accuracy against matching difficulty.
- Epipolar constraint: a match lies on the epipolar line (1D search).
- Calibrated: $`\mathbf{p}_2^TE\mathbf{p}_1 = 0`$, $`E = [\mathbf{t}]_\times R`$, 5 DoF. Uncalibrated: $`\mathbf{u}_2^TF\mathbf{u}_1 = 0`$, $F = K_2^{-T}EK_1^{-1}$, 7 DoF, rank 2.
- Normalised 8-point: normalise, SVD, force rank 2, denormalise; add RANSAC for outliers.
- Standard stereo: $Z = bf/d$; relative depth error equals relative disparity error.
- Decomposing $E$ gives four poses; keep the one with points in front of both cameras. Planar vehicle motion leaves 2 unknowns (2-3 matches per sample).
