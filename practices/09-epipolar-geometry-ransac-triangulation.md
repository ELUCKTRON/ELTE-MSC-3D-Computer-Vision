# 09 - Robust Epipolar Geometry, Pose Recovery and Triangulation

> Summary of exercise sheet 09 of 3D Computer Vision. Not official material.

## What the lab asks
Continue lab 08 all the way to a 3D point cloud: given two photos, about 1800 matches and $K$,

1. estimate $F$ **robustly** by wrapping the normalised eight-point algorithm in RANSAC,
2. draw epipolar lines for the inliers,
3. convert $F$ to the essential matrix $E$ and split $E$ into four candidate poses $(R, \mathbf t)$,
4. triangulate the inliers, pick the pose that puts the points in front of both cameras, and save the cloud as a PLY file.

> **Formula (recap).** $\mathbf x'^\top F\mathbf x = 0$, $`F = K'^{-\top}[\mathbf t]_\times RK^{-1}`$, $`E = K'^\top F K = [\mathbf t]_\times R`$.

## Step 1: RANSAC for $F$
> **Method (RANSAC with the eight-point solver).**
> 1. Normalise all points once ($T_1$, $T_2$, Hartley).
> 2. Repeat: draw 8 random matches, solve the eight-point system on their normalised coordinates, impose rank 2, denormalise with $F = T_2^\top F_n T_1$.
> 3. Score the candidate on **all** matches with the symmetric epipolar distance in pixels; matches below the threshold are inliers.
> 4. Keep the candidate with the most inliers.
> 5. Re-estimate $F$ with the eight-point algorithm on all inliers of the winner.

In the lab, 3000 iterations with a 3 px threshold give 1365 inliers out of 1817.

> **Example (iteration count for $s = 8$).** With $p = 0.99$: for $w = 0.75$ (as in the lab), $w^8 \approx 0.10$ and $N = \ln 0.01 / \ln 0.90 \approx 44$. For $w = 0.5$, $w^8 = 1/256$ and $N \approx 1177$. The large sample size is why minimal solvers with 7 or 5 points are preferred in practice.

## Step 2: epipolar lines
For each inlier pair draw $F\mathbf x$ in image 2 and $F^\top \mathbf x'$ in image 1, clipped to the image rectangle (intersect $au + bv + c = 0$ with the four borders and keep the points inside). All lines in one image pass through the **epipole**, the image of the other camera's centre.

## Step 3: from $E$ to four poses
First turn $E_{\text{raw}} = K^\top F K$ into a valid essential matrix by replacing its singular values with $(\bar\sigma, \bar\sigma, 0)$.

> **Formula (pose candidates).** With $`E = U\,\mathrm{diag}(1,1,0)\,V^\top`$ and $`W = \begin{bmatrix} 0 & -1 & 0 \\ 1 & 0 & 0 \\ 0 & 0 & 1 \end{bmatrix}`$:
> $`R \in \{UWV^\top,\ UW^\top V^\top\}`$, $\ \mathbf t = \pm \mathbf u_3$ (third column of $U$), giving 4 combinations.

Each $R$ must be a proper rotation: if $\det R = -1$, negate it. $\mathbf t$ is a unit vector: a pair of images cannot reveal the absolute scale of the scene.

## Step 4: triangulation and the cheirality check
> **Formula (linear triangulation).** With rows $\mathbf p_i^\top$ of $P$ and $\mathbf p_i'^\top$ of $P'$, the 3D point $\tilde{\mathbf X}$ solves
> $`(u\,\mathbf p_3^\top - \mathbf p_1^\top)\tilde{\mathbf X} = 0`$, $`(v\,\mathbf p_3^\top - \mathbf p_2^\top)\tilde{\mathbf X} = 0`$ and the same two rows for camera 2;
> take the last right singular vector of this $4 \times 4$ matrix and divide by its fourth entry.

Each row says "the projected point equals the observed pixel" with the fraction cleared, exactly as in the DLT.

> **Example.** $K = I$, $P = [I \mid \mathbf 0]$, $P' = [I \mid (-1, 0, 0)^\top]$ (second camera one unit to the right). The point $(0.5, 0, 2)$ is seen at $\mathbf x = (0.25, 0)$ and $\mathbf x' = (-0.25, 0)$.
> - Rows: $(-1, 0, 0.25, 0)$ and $(0, -1, 0, 0)$ from camera 1; $(-1, 0, -0.25, 1)$ and $(0, -1, 0, 0)$ from camera 2.
> - $\tilde{\mathbf X} = (0.5, 0, 2, 1)$ satisfies all four: e.g. $-0.5 - 0.5 + 1 = 0$.
> - Check with lab 01: disparity $0.25 - (-0.25) = 0.5$, so $Z = fB/d = 1 \cdot 1 / 0.5 = 2$.

> **Method (cheirality check).** For each of the 4 poses build $P = K[I \mid \mathbf 0]$, $P' = K[R \mid \mathbf t]$, triangulate all inliers, and count points with positive depth in camera 1 ($Z > 0$) and in camera 2 (third entry of $R\mathbf X + \mathbf t$ positive). Choose the pose with the highest count.

In the lab three poses get 0 points in front and one gets all 1365, so the choice is unambiguous. The chosen points are written as an ASCII PLY file (header with the vertex count, then one `x y z` line per point) for viewing in a 3D tool.

## Another way: midpoint triangulation
Two noisy rays do not meet. The midpoint method takes the shortest segment between them and returns its centre.

> **Formula (midpoint).** In camera 1's frame the rays are $\lambda_1\mathbf d_1$ with $\mathbf d_1 = K^{-1}\mathbf x$ and $\mathbf C_2 + \lambda_2\mathbf d_2$ with $\mathbf C_2 = -R^\top\mathbf t$, $\mathbf d_2 = R^\top K'^{-1}\mathbf x'$. With $\mathbf n = \mathbf d_1 \times \mathbf d_2$ solve the $3 \times 3$ system
>
> ```math
> \lambda_1\mathbf d_1 - \lambda_2\mathbf d_2 + \mu\,\mathbf n = \mathbf C_2, \qquad \mathbf X = \lambda_1\mathbf d_1 + \tfrac{\mu}{2}\mathbf n
> ```

$\lambda_1$ and $\lambda_2$ are the depths in the two cameras, so cheirality is just $\lambda_1, \lambda_2 > 0$. The gap $`|\mu|\,\|\mathbf n\|`$ tells how well the rays meet, but it cannot select the pose: it is small for all four candidates.

> **Example.** Same cameras and point as above: $\mathbf d_1 = (0.25, 0, 1)$, $\mathbf d_2 = (-0.25, 0, 1)$, $\mathbf C_2 = (1, 0, 0)$, $\mathbf n = (0, -0.5, 0)$. The solution $\lambda_1 = \lambda_2 = 2$, $\mu = 0$ gives $\mathbf X = (0.5, 0, 2)$.

It needs calibrated cameras and fails for parallel rays; the linear method works with any two projection matrices. For a reasonable baseline both give practically the same points.

> **Warning.** RANSAC only checks the distance *from* the epipolar line. A wrong match that happens to lie on the line passes the test and gets a wrong depth.

## Common mistakes
> **Mistake.** Calling the best 8-point sample the final result. Without the refit on all inliers, $F$ rests on just 8 noisy matches.

> **Mistake.** Normalising candidates by $F_{33}$; it can be close to zero. Use the Frobenius norm.

> **Pitfall.** Deciding the pose from a single point; noise near the cameras can put one point on the wrong side. Count over many points.

> **Warning.** The reconstruction is only defined up to a global scale (and up to the accuracy of $K$); real distances need a known length in the scene.

## Methods
- **RANSAC + normalised eight-point:** minimal samples of 8, score by symmetric epipolar distance, refit on the consensus set.
- **Epipolar line drawing:** clip each line to the image borders.
- **Essential matrix decomposition:** SVD with the matrix $W$, four $(R, \pm\mathbf t)$ candidates.
- **Linear triangulation:** two rows per view, smallest singular vector.
- **Midpoint triangulation:** centre of the shortest segment between the two rays.
- **Cheirality test:** keep the pose with the most points in front of both cameras.
- **Point-cloud export:** ASCII PLY file.
