# 11 - Tomasi-Kanade Factorization

> Summary of exercise sheet 11 of 3D Computer Vision. Not official material.

## What the lab asks
A text file holds the tracked image points of a small cat figure: 2383 points, followed through many frames. Rebuild the 3D shape and the camera motion with the Tomasi-Kanade factorization, save the points as an `.xyz` file and look at them in an interactive 3D plot. The camera model is orthogonal projection. Bundle adjustment is not part of the lab.

> **Definition (input).** The matrix $W$ has the size $2F \times P$: rows $2f$ and $2f+1$ are the $x$ and $y$ coordinates of all $P$ points in frame $f$ (counted from 0).

## Step 1: centre every frame
Subtract from each row its own mean. This removes the translation of the camera, and $W = MS$ holds without an offset.

> **Mistake.** Subtracting one mean of the whole matrix. Each frame has its own translation, so each row needs its own mean.

## Step 2: affine factorization
A full SVD of $W$ would also build a $P \times P$ matrix, which is large and not needed. The lab uses a shortcut.

> **Method (small eigenvalue problem).**
> 1. Build $C = WW^T$, only $2F \times 2F$.
> 2. Its eigenvectors are the left singular vectors of $W$. `eigh` sorts the eigenvalues from small to large, so take the **last** three columns: this is $M_{\mathrm{aff}}$.
> 3. The structure is the least-squares solution $S_{\mathrm{aff}} = (M_{\mathrm{aff}}^TM_{\mathrm{aff}})^{-1}M_{\mathrm{aff}}^TW$.

> **Tip.** The three columns are orthonormal, so the inverse is the identity matrix and $S_{\mathrm{aff}} = M_{\mathrm{aff}}^TW$ gives the same result.

## Step 3: metric constraints
Any invertible $Q$ can be put between the factors: $W = (M_{\mathrm{aff}}Q)(Q^{-1}S_{\mathrm{aff}})$. The right $Q$ makes the two rows of every frame unit vectors at a right angle. With the symmetric matrix $L = QQ^T$ this becomes linear.

> **Formula (one row of the system).** For $\mathbf{a}^TL\mathbf{b}$ with $\mathbf{a} = (a_1,a_2,a_3)$, $\mathbf{b} = (b_1,b_2,b_3)$ and the unknowns $l_1, \dots, l_6$ (upper triangle of $L$, row by row) the coefficients are
>
> ```math
> [\,a_1b_1,\; a_1b_2 + a_2b_1,\; a_1b_3 + a_3b_1,\; a_2b_2,\; a_2b_3 + a_3b_2,\; a_3b_3\,]
> ```

Each frame gives three rows: first row with itself (right side $1$), second row with itself ($1$), first with second ($0$). All frames together are an over-determined system for six unknowns, solved with `lstsq`.

## Step 4: metric upgrade
Put the six numbers back into the symmetric $L$, compute $L = U\Sigma U^T$ and set $Q = U\sqrt{\Sigma}$. The final matrices are $M = M_{\mathrm{aff}}Q$ and $S = Q^{-1}S_{\mathrm{aff}}$. The columns of $S$ are the 3D points.

> **Example.** Three frames with the affine rows
> - frame 1: $(2,0,0)$ and $(0,1,0)$
> - frame 2: $(0,0,0.5)$ and $(0,1,0)$
> - frame 3: $(1.2,0,0.4)$ and $(0,1,0)$
>
> Frame 1 gives $4l_1 = 1$, $l_4 = 1$, $2l_2 = 0$. Frame 2 gives $`0.25\,l_6 = 1`$ and $`0.5\,l_5 = 0`$. So $l_1 = 0.25$, $l_4 = 1$, $l_6 = 4$, $l_2 = l_5 = 0$, but $l_3$ is still open. Frame 3 closes the gap: $`1.44\,l_1 + 0.96\,l_3 + 0.16\,l_6 = 1`$, so $l_3 = 0$.
> - $L = \mathrm{diag}(0.25, 1, 4)$ and $Q = \mathrm{diag}(0.5, 1, 2)$.
> - Frame 3 becomes $(0.6, 0, 0.8)$ and $(0,1,0)$: unit length and perpendicular.
> - The affine point $(0.5, 1, 4)$ becomes $Q^{-1}(0.5, 1, 4) = (1, 1, 2)$.

The example also shows why two frames are not enough.

## Checking the result
- $MS$ must reproduce the centred $W$; the difference is the noise that was cut away.
- The fourth singular value of $W$ should be much smaller than the third. If not, the tracks contain errors or the perspective effect is strong.
- Every pair of rows of $M$ should have a length near $1$ and a dot product near $0$.
- The 3D plot may show the object turned or mirrored. This is allowed, since the images cannot tell the difference.

## Common mistakes
> **Mistake.** Taking the first three columns after `eigh`. They belong to the smallest eigenvalues and contain only noise.

> **Pitfall.** With bad tracks $L$ can get a negative eigenvalue. Then no real $Q$ exists; an SVD hides this because it returns only positive numbers. Look at the eigenvalues of $L$ first.

> **Warning.** If the size of the object changes between frames (zoom, or the camera comes closer), unit lengths are wrong. Use the weak-perspective constraints: equal lengths and a right angle.

## Methods
- **Centring:** subtract the mean of each row, no translation is left.
- **Rank-3 factorization:** three largest eigenvectors of $WW^T$, structure by least squares.
- **Metric constraints:** three linear equations per frame for the symmetric $L = QQ^T$.
- **Metric upgrade:** $Q = U\sqrt{\Sigma}$ turns the affine result into the real shape and motion.
- **Export:** save the points as `.xyz`, look at them in a 3D scatter plot.
