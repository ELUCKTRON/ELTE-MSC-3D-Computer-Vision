# 08 - Epipolar Geometry and the Eight-Point Algorithm

> Summary of exercise sheet 08 of 3D Computer Vision. Not official material.

## What the lab asks
Two photos of one scene and about 1800 matched pixel pairs are given, plus the intrinsic matrix $K$. The tasks:

> **Exercise A1.** Derive the epipolar constraint $\mathbf x'^\top F \mathbf x = 0$ from the two camera matrices, and evaluate its residual for a real match.

> **Exercise A2.** Implement Hartley normalisation, check its two properties, and explain why it does not by itself rule out the zero solution.

> **Exercise A3.** Relate the fundamental matrix $F$ and the essential matrix $E$; inspect the singular values of $E$.

> **Exercise B.** Estimate $F$ with the normalised eight-point algorithm, measure the fit in pixels and draw epipolar lines.

> **Notation.** $\mathbf x = (u, v, 1)^\top$ in image 1, $\mathbf x' = (u', v', 1)^\top$ in image 2. Camera 1 is the world frame; a point moves to camera 2's frame by $\mathbf X_2 = R\mathbf X_1 + \mathbf t$, so $P = K[I \mid \mathbf 0]$ and $P' = K'[R \mid \mathbf t]$.

## A1: deriving the constraint
> **Method (derivation in four moves).**
> 1. Back-project: $\mathbf X_1 = \lambda K^{-1}\mathbf x$ and $\mathbf X_2 = \lambda' K'^{-1}\mathbf x'$ with unknown depths $\lambda, \lambda' > 0$.
> 2. Insert into $\mathbf X_2 = R\mathbf X_1 + \mathbf t$: with $\mathbf a = RK^{-1}\mathbf x$ and $\mathbf b = K'^{-1}\mathbf x'$ this reads $\lambda'\mathbf b = \lambda \mathbf a + \mathbf t$. The vectors $\mathbf a$, $\mathbf b$, $\mathbf t$ all lie in one plane, the **epipolar plane**.
> 3. Dot both sides with the plane normal $\mathbf t \times \mathbf a$: the right side vanishes, so $\mathbf b^\top(\mathbf t \times \mathbf a) = 0$, and both depths are gone.
> 4. Write the cross product as a matrix, $`\mathbf t \times \mathbf a = [\mathbf t]_\times \mathbf a`$, and substitute $\mathbf a$, $\mathbf b$.

> **Formula (fundamental matrix).** $\mathbf x'^\top F \mathbf x = 0$ with $`F = K'^{-\top}[\mathbf t]_\times R K^{-1}`$, where $`[\mathbf t]_\times = \begin{bmatrix} 0 & -t_z & t_y \\ t_z & 0 & -t_x \\ -t_y & t_x & 0 \end{bmatrix}`$.

> **Rule.** $F$ has rank 2 ($`[\mathbf t]_\times`$ kills the direction of $\mathbf t$) and is defined only up to scale, so it has 7 degrees of freedom. The raw residual $\mathbf x'^\top F\mathbf x$ scales with $F$ and is not a pixel distance.

## Epipolar lines
$\boldsymbol\ell' = F\mathbf x = (a', b', c')$ is a line in image 2: the match of $\mathbf x$ must lie somewhere on $a'u' + b'v' + c' = 0$, but $F$ alone does not say where. Likewise $\boldsymbol\ell = F^\top \mathbf x'$ is a line in image 1.

> **Formula (point-to-line distances).** With $r = \mathbf x'^\top F \mathbf x$: $d_2 = \dfrac{|r|}{\sqrt{a'^2 + b'^2}}$ in image 2, $d_1 = \dfrac{|r|}{\sqrt{a^2 + b^2}}$ in image 1. The lab uses the mean $d_{\text{sym}} = (d_1 + d_2)/2$, in pixels and independent of the scale of $F$.

> **Example (sideways camera shift).** $K = K' = I$, $R = I$, $\mathbf t = (1, 0, 0)$. Then $`F = [\mathbf t]_\times`$ has rows $(0,0,0)$, $(0,0,-1)$, $(0,1,0)$, and $F\mathbf x = (0, -1, v)$. The constraint becomes $v' = v$: all epipolar lines are horizontal, exactly the rectified setting of lab 01. For $\mathbf x = (2, 3)$ and $\mathbf x' = (5, 3.5)$: $r = -3.5 + 3 = -0.5$ and $d_2 = 0.5/1 = 0.5$ px.

## A2: Hartley normalisation
Per image: move the centroid to the origin and scale so the **mean distance** from it is $\sqrt 2$, i.e. $s = \sqrt 2 / \bar d$ inside $`T = \begin{bmatrix} s & 0 & -s\bar u \\ 0 & s & -s\bar v \\ 0 & 0 & 1 \end{bmatrix}`$. If $F_n$ is estimated from $T_1\mathbf x$ and $T_2\mathbf x'$, substituting back gives:

> **Formula (denormalisation).** $F = T_2^\top F_n T_1$. (Compare homographies: $H = T_2^{-1}\tilde H T_1$.)

Normalisation only improves the conditioning of $A$ (otherwise entries like $u'u \sim 10^6$ sit next to $1$). Excluding $\mathbf f = \mathbf 0$ is the job of the separate constraint $`\|\mathbf f\| = 1`$.

## B: the normalised eight-point algorithm
Expanding $\mathbf x'^\top F\mathbf x = 0$ and reading the entries of $F$ row by row gives one row of $A\mathbf f = 0$ per match:

```math
\mathbf a = \mathbf x' \otimes \mathbf x = \big(u'\,\mathbf x^\top,\ \ v'\,\mathbf x^\top,\ \ 1\cdot\mathbf x^\top\big)^\top
```

> **Example (one row).** $(u, v) = (1, 2)$, $(u', v') = (3, 2)$ gives $(3, 6, 3, 2, 4, 2, 1, 2, 1)$. With the $F$ of the previous example, $\mathbf f = (0,0,0,0,0,-1,0,1,0)$, the product is $-2 + 2 = 0$, consistent with $v' = v$.

> **Method (eight-point).**
> 1. Normalise each image's points ($T_1$, $T_2$).
> 2. Build $A$ ($N \times 9$, $N \ge 8$) and take the last right singular vector of $A$ as $\mathbf f$ (minimises $`\|A\mathbf f\|`$ with $`\|\mathbf f\| = 1`$). For exactly 8 rows use the full SVD so the 9th vector exists.
> 3. Reshape to $3 \times 3$, take its SVD, set the smallest singular value to 0 (closest rank-2 matrix).
> 4. Denormalise $F = T_2^\top F_n T_1$ and scale it to unit Frobenius norm.
> 5. Compute $d_{\text{sym}}$ for every match and count those below a threshold (1.5 px).

In the lab about 1000 of 1817 matches fall below 1.5 px (median distance about 1.3 px). Because the fit used all matches, this threshold is only a diagnostic, not outlier removal.

## A3: from $F$ to $E$
With $\mathbf q = K^{-1}\mathbf x$ and $\mathbf q' = K'^{-1}\mathbf x'$ (calibrated viewing rays) the same derivation gives:

> **Formula (essential matrix).** $\mathbf q'^\top E\mathbf q = 0$ with $`E = [\mathbf t]_\times R = K'^\top F K`$.

> **Property.** An ideal $E$ has singular values $(\sigma, \sigma, 0)$: the cross product removes the $\mathbf t$ direction and stretches the two perpendicular directions equally, and $R$ preserves lengths. Projecting onto this form uses $`U\,\mathrm{diag}(\bar\sigma, \bar\sigma, 0)V^\top`$ with $\bar\sigma$ the mean of the first two values.

In the lab the raw ratio of the first two singular values is about 0.99, so the estimate is close to a valid essential matrix.

## Common mistakes
> **Mistake.** Reshaping $\mathbf f$ in a different order than the one used to build the rows of $A$; the coefficient order and the reshape must match.

> **Mistake.** Normalising $F$ by $F_{33}$: a valid $F$ can have $F_{33} = 0$. Use the Frobenius norm.

> **Pitfall.** Forcing $(\sigma, \sigma, 0)$ onto $E$ and then citing the equal singular values as evidence of a good estimate; inspect the raw values first.

> **Warning.** $E = K^\top F K$ silently assumes both images share one $K$; with two cameras use $K'^\top F K$.

## Methods
- **Epipolar constraint:** depth elimination via the epipolar-plane normal, $`F = K'^{-\top}[\mathbf t]_\times RK^{-1}`$.
- **Hartley normalisation:** zero centroid, mean distance $\sqrt 2$, denormalise with $T_2^\top F_n T_1$.
- **Eight-point algorithm:** SVD of $A$, then rank-2 projection by a second SVD.
- **Symmetric epipolar distance:** mean of the two point-to-line distances in pixels.
- **Essential matrix:** $E = K'^\top FK$, check and optionally impose singular values $(\sigma, \sigma, 0)$.
