# 11 - Bundle Adjustment and Tomasi-Kanade Factorization

> Summary of lecture 11 of 3D Computer Vision. Not official material.

## Three ways to use many images
| Way | Good | Bad |
|---|---|---|
| join stereo pairs | every step is known from two views | small errors add up along the chain |
| solve all views together | most accurate | non-linear, needs a start value |
| simpler camera model | linear, one SVD | only for objects that are far away |

In practice they work together: a chain or a factorization gives the start value, bundle adjustment makes it accurate. Direct multi-view methods for perspective cameras also exist (trifocal tensor for three views, perspective factorization), but they are complicated and rarely used.

## Numerical optimisation
Many costs in 3D vision have no closed-form minimum. We start at $`\mathbf{x}_0`$ and go down step by step. All methods use the Taylor approximation $`J(\mathbf{x}_0 + \Delta) \approx J(\mathbf{x}_0) + \nabla J^T\Delta + \frac{1}{2}\Delta^T H \Delta`$ with the gradient $\nabla J$ and the symmetric matrix of second derivatives $H$ (Hessian).

> **Formula (steps).** For a least-squares cost $J = \mathbf{f}^T\mathbf{f}$ with the Jacobian $F = \partial\mathbf{f}/\partial\mathbf{x}$:
> - Gradient descent: $\Delta = -\alpha\nabla J$
> - Newton: $\Delta = -H^{-1}\nabla J$
> - Gauss-Newton: $\Delta = -(F^TF)^{-1}F^T\mathbf{f}$
> - Levenberg-Marquardt (LM): $\Delta = -(F^TF + \lambda I)^{-1}F^T\mathbf{f}$

- **Gradient descent** is simple and safe but slow, and $\alpha$ has to be tuned by hand.
- **Newton** jumps to the minimum of the local parabola. It is fast near the solution but needs second derivatives.
- **Gauss-Newton** drops the part of $H$ that contains second derivatives, so $H \approx 2F^TF$. This is good when the residuals are small.
- **LM** blends both: $\lambda = 0$ is Gauss-Newton, a large $\lambda$ is a short gradient step. Usual rule: if the cost falls, accept the step and make $\lambda$ smaller; if not, reject it and make $\lambda$ larger.

> **Example (one unknown).** $`\mathbf{f}(x) = (x^2 - 9,\; 2x - 6)`$ has its minimum at $x = 3$. Start at $x = 4$: $\mathbf{f} = (7, 2)$, $F = (8, 2)$, $F^TF = 68$, $F^T\mathbf{f} = 60$.
> - Gauss-Newton: $\Delta = -60/68 = -0.88$, so $x = 3.12$; one more step gives $3.002$.
> - LM with $\lambda = 32$: $\Delta = -60/100 = -0.6$, so $x = 3.4$: more careful.

> **Pitfall.** All these methods find the nearest minimum only. A bad start value ends in a local minimum.

## Tomasi-Kanade factorization
### Model
With orthogonal projection each image coordinate is a dot product with a row of the rotation. If the origin is the centre of gravity of the points, the translation is gone: $`u = \mathbf{r}_1^T\mathbf{s}`$ and $`v = \mathbf{r}_2^T\mathbf{s}`$.

> **Definition (measurement matrix).** Track $P$ points through $F$ frames and write all coordinates in $W$ ($2F \times P$): two rows per frame, one column per point. Then $W = MS$ with the motion $M$ ($2F \times 3$) and the structure $S$ ($3 \times P$).

> **Theorem (rank).** Without noise the centred $W$ has rank at most $3$, no matter how many frames and points there are.

> **Example.** Points $(1,0,0)$, $(0,1,0)$, $(0,0,1)$, $(-1,-1,-1)$; camera rows $(1,0,0)$, $(0,1,0)$ in frame 1 and $(0,0,1)$, $(0,1,0)$ in frame 2 (turned by $90^\circ$ about $y$). Then
>
> ```math
> W = \begin{bmatrix} 1 & 0 & 0 & -1 \\ 0 & 1 & 0 & -1 \\ 0 & 0 & 1 & -1 \\ 0 & 1 & 0 & -1 \end{bmatrix}
> ```
>
> Four rows, but only three are independent.

### Affine solution and its ambiguity
Noise raises the rank, so we take the SVD $W = U\Sigma V^T$ and keep only the three largest singular values: $M_{\mathrm{aff}} = U\sqrt{\Sigma'}$ and $S_{\mathrm{aff}} = \sqrt{\Sigma'}V^T$. This is not yet the real shape: for every invertible $3 \times 3$ matrix $Q$, the pair $M_{\mathrm{aff}}Q$ and $Q^{-1}S_{\mathrm{aff}}$ explains the images equally well.

### Metric upgrade
The rows of a real camera are unit vectors at a right angle. With $L = QQ^T$ and the affine rows $`\mathbf{m}_{i1}, \mathbf{m}_{i2}`$ of frame $i$:

> **Formula (metric constraints).** $`\mathbf{m}_{i1}^TL\mathbf{m}_{i1} = 1`$, $`\;\mathbf{m}_{i2}^TL\mathbf{m}_{i2} = 1`$, $`\;\mathbf{m}_{i1}^TL\mathbf{m}_{i2} = 0`$.

They are linear in the six different entries of the symmetric $L$, so a least-squares solver finds $L$. Then $L = U\Sigma U^T$ gives $Q = U\sqrt{\Sigma}$.

> **Rule (weak perspective).** Each frame has its own unknown scale, so the lengths are equal but not $1$: $`\mathbf{m}_{i1}^TL\mathbf{m}_{i1} = \mathbf{m}_{i2}^TL\mathbf{m}_{i2}`$ and $`\mathbf{m}_{i1}^TL\mathbf{m}_{i2} = 0`$. The system is homogeneous: solve it by SVD with $`\|\mathbf{l}\| = 1`$.

> **Method (Tomasi-Kanade).**
> 1. Stack the tracked points in $W$.
> 2. Subtract the centre of gravity in every frame.
> 3. SVD, keep three singular values, get $M_{\mathrm{aff}}$ and $S_{\mathrm{aff}}$.
> 4. Solve the metric constraints for $L$, split it into $Q$.
> 5. $M = M_{\mathrm{aff}}Q$ and $S = Q^{-1}S_{\mathrm{aff}}$.

At least three frames are needed. The scene can still be turned or mirrored.

## Joining stereo reconstructions
For calibrated cameras each image pair gives the relative pose (from the essential matrix) and a point cloud (triangulation), but in its own coordinate system and scale. Points seen in both pairs connect the clouds: $`\mathbf{q}_i = sR\mathbf{p}_i + \mathbf{t}`$, solved in closed form by point registration (lecture 10). Repeating this along the sequence builds the whole model, and also collects the error of every step.

## Bundle adjustment
> **Definition.** Bundle adjustment (BA) refines **all** cameras and **all** 3D points at once by minimising the reprojection error $`\sum_{ij} \| \mathbf{u}_{ij} - \pi(\mathrm{cam}_i, \mathbf{X}_j) \|^2`$ over all observations, with a sparse LM method.

The name refers to the bundles of rays between camera centres and points. A point that is not visible in an image simply has no term in the sum, so missing data is no problem.

**Why "sparse".** With 20 cameras of 11 parameters and 1000 points there are $20 \cdot 11 + 3 \cdot 1000 = 3220$ unknowns, and one LM step would solve a $3220 \times 3220$ system. But one observation depends on one camera and one point only, so in its two rows of the Jacobian at most $14$ of $3220$ entries are not zero. Sort the unknowns into cameras ($\mathbf{m}$) and points ($\mathbf{s}$):

```math
\begin{bmatrix} U & X \\ X^T & V \end{bmatrix} \begin{bmatrix} \Delta\mathbf{m} \\ \Delta\mathbf{s} \end{bmatrix} = \begin{bmatrix} \boldsymbol{\varepsilon}_m \\ \boldsymbol{\varepsilon}_s \end{bmatrix}
```

$U$ has one small block per camera, $V$ one $3 \times 3$ block per point.

> **Formula (solve the cameras first).**
>
> ```math
> \left(U - XV^{-1}X^T\right)\Delta\mathbf{m} = \boldsymbol{\varepsilon}_m - XV^{-1}\boldsymbol{\varepsilon}_s, \qquad \Delta\mathbf{s} = V^{-1}\left(\boldsymbol{\varepsilon}_s - X^T\Delta\mathbf{m}\right)
> ```

$V^{-1}$ is cheap, since every $3 \times 3$ block is inverted alone. In the example only one $220 \times 220$ system is left instead of $3220 \times 3220$.

> **Warning.** BA needs good start values and no wrong matches. Fix the first camera, otherwise the whole scene can drift without changing the error.

## Factorization with missing data
The SVD needs a full $W$, but tracked points get hidden. Then motion and structure are estimated in turns. Without centring the model is $`W = [M \mid \mathbf{b}]\,[S;\ \mathbf{1}^T]`$, a rank-4 problem.

> **Method (alternation).**
> 1. **Start:** factorize full parts (three frames each: 1-3, 2-4, 3-5, ...) and join them by point registration.
> 2. **M-step:** camera $j$ from its visible points, as a 3D-3D registration with scale $q_j$, rotation $R_j$ and offset $`\mathbf{b}_j`$.
> 3. **S-step:** point $i$ from its visible frames, linear: $`\mathbf{X}_i = (M^TM)^{-1}M^T(\mathbf{w}_i - \mathbf{b})`$.
> 4. **Completion** after each step: compute the missing third coordinate $`w = q_j\,\mathbf{r}_3^T\mathbf{X}_i`$ with $`\mathbf{r}_3 = \mathbf{r}_1 \times \mathbf{r}_2`$.
> 5. Repeat 2-4 until nothing changes.

The completion is the trick: an image point has two coordinates, and the invented third one turns the camera step into a registration problem with a closed-form answer. Every step lowers the same cost, so the method converges, but it can stop in a local minimum.

## In one minute
- LM is Gauss-Newton with damping: large $\lambda$ is safe, small $\lambda$ is fast.
- Orthogonal cameras: the centred $W = MS$ has rank 3; SVD gives an affine solution, metric constraints on $L = QQ^T$ give the real one.
- Weak perspective: same method, but equal lengths instead of unit lengths.
- Stereo pairs are joined by registration on shared points; the errors add up.
- Bundle adjustment minimises the reprojection error over all cameras and points; the sparse block form makes it fast.
- Missing data: BA skips the term, factorization needs alternation with a completed third coordinate.
