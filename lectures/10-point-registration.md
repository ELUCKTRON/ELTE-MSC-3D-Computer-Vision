# 10 - Point Set Registration

> Summary of lecture 10 of 3D Computer Vision. Not official material.

## The problem
Two point clouds show the same object in two coordinate systems, for example two stereo reconstructions of one scene. The pairs $`\mathbf{p}_i \leftrightarrow \mathbf{q}_i`$ are known. We look for the similarity transformation that lays the first cloud on the second one.

> **Definition (optimal registration).** Find the scale $s > 0$, the rotation $R$ and the translation $\mathbf{t}$ that minimise
>
> ```math
> J = \sum_{i=1}^{N} \| sR\mathbf{p}_i + \mathbf{t} - \mathbf{q}_i \|^2, \qquad R^TR = I
> ```

The three unknowns can be found one after the other, each in closed form. No start value and no iteration are needed, and the result is the global optimum.

## Step 1: translation
Set the derivative of $J$ by $\mathbf{t}$ to zero: $`2N\mathbf{t} + 2s\sum R\mathbf{p}_i - 2\sum \mathbf{q}_i = \mathbf{0}`$.

> **Formula (translation).** $\mathbf{t} = \bar{\mathbf{q}} - sR\bar{\mathbf{p}}$, where $\bar{\mathbf{p}}$ and $\bar{\mathbf{q}}$ are the centres of gravity.

So the best transformation always maps centre to centre. If both clouds are first moved so that their centres are the origin, the translation is zero and disappears from the problem. From here on, $`\mathbf{p}_i`$ and $`\mathbf{q}_i`$ are centred points.

## Step 2: rotation
A rotation does not change lengths, so the squared norm splits into

```math
J = s^2\sum \mathbf{p}_i^T\mathbf{p}_i + \sum \mathbf{q}_i^T\mathbf{q}_i - 2s\sum \mathbf{q}_i^TR\mathbf{p}_i
```

Only the last sum depends on $R$. Because $s > 0$, the smallest $J$ means the **largest** $`\sum \mathbf{q}_i^TR\mathbf{p}_i`$. The best rotation is therefore the same for every scale.

**Turn the sum into a trace.** Put the points $`\mathbf{p}_i`$ in the columns of $P$ and the $`\mathbf{q}_i^T`$ in the rows of $Q$. Then the sum is $\mathrm{tr}(QRP) = \mathrm{tr}(RPQ)$, since a trace allows cyclic exchange. The product $`H = PQ = \sum \mathbf{p}_i\mathbf{q}_i^T`$ is only $3 \times 3$, no matter how many points there are.

**Use the SVD.** With $H = USV^T$:

```math
\mathrm{tr}(RUSV^T) = \mathrm{tr}(S\,V^TRU) = \sum_{k=1}^{3} s_k\,\mathbf{b}_k^T\mathbf{a}_k
```

where $`\mathbf{a}_k`$ and $`\mathbf{b}_k`$ are the columns of $RU$ and of $V$. All of them are unit vectors, so no dot product is larger than $1$, and all $s_k \ge 0$. The maximum $s_1 + s_2 + s_3$ is reached when $RU = V$.

> **Formula (rotation).** $R = VU^T$, with $`H = \sum_i \mathbf{p}_i\mathbf{q}_i^T = USV^T`$.

> **Pitfall (mirror image).** $VU^T$ is orthonormal, but its determinant can be $-1$ for flat or noisy data. Then use $`R = V\,\mathrm{diag}(1, 1, -1)\,U^T`$: change the sign of the direction with the smallest singular value, because this costs the least.

## Step 3: scale
With the rotated points $`\mathbf{p}'_i = R\mathbf{p}_i`$ the cost is a parabola in $s$. Its derivative $`2s\sum \mathbf{p}_i'^T\mathbf{p}'_i - 2\sum \mathbf{p}_i'^T\mathbf{q}_i`$ is zero at the best scale.

> **Formula (scale).** $`s = \dfrac{\sum_i (R\mathbf{p}_i)^T\mathbf{q}_i}{\sum_i \mathbf{p}_i^T\mathbf{p}_i}`$

For two clouds with real units (two LiDAR scans) fix $s = 1$ and skip this step. For stereo reconstructions the scale is needed, since each image pair has its own unknown scale.

> **Method (registration in five lines).**
> 1. Centres $\bar{\mathbf{p}}$, $\bar{\mathbf{q}}$; subtract them.
> 2. $`H = \sum \mathbf{p}_i\mathbf{q}_i^T`$ and its SVD.
> 3. $R = VU^T$, repaired if $\det = -1$.
> 4. $s$ from the formula above.
> 5. $\mathbf{t} = \bar{\mathbf{q}} - sR\bar{\mathbf{p}}$, with the centres of the original points.

> **Example (in the plane).** $\mathbf{p}$: $(1,0)$, $(-1,0)$, $(0,2)$, $(0,-2)$. $\mathbf{q}$: $(1,4)$, $(1,-2)$, $(-5,1)$, $(7,1)$.
> - Centres: $\bar{\mathbf{p}} = (0,0)$ and $\bar{\mathbf{q}} = (1,1)$. Centred $\mathbf{q}$: $(0,3)$, $(0,-3)$, $(-6,0)$, $(6,0)$.
> - $H$ has the rows $(0, 6)$ and $(-24, 0)$; its singular values are $24$ and $6$.
> - $R$ has the rows $(0,-1)$ and $(1,0)$, a turn by $90^\circ$. Check: $\mathrm{tr}(RH) = 24 + 6 = 30$, the largest possible value.
> - Scale: $30 / (1 + 1 + 4 + 4) = 3$. Translation: $(1,1)$.
> - Test: $`(0,2) \to 3\,(-2,0) + (1,1) = (-5,1)`$, as it should be.

## Remarks
- Nothing in the proof uses three dimensions, so the same steps work in 2D, 3D or higher.
- At least three points that are not on one line are needed in 3D.
- The method trusts every pair. A few wrong pairs spoil it, so use it inside RANSAC with samples of three pairs, then once more on all inliers.
- If the pairs are unknown, ICP repeats two steps: take the nearest neighbours as pairs, then apply this closed form. It needs a good start position.

> **Mistake.** Mixing up the order in $H$. For $`H = \sum \mathbf{p}_i\mathbf{q}_i^T`$ the answer is $VU^T$; for the transposed matrix it is $UV^T$.

> **Mistake.** Forgetting the scale in the translation and writing $\bar{\mathbf{q}} - R\bar{\mathbf{p}}$. This is correct only for $s = 1$ or for centred points.

## In one minute
- Goal: $s, R, \mathbf{t}$ with the smallest sum of squared distances between paired points.
- Translation: centre goes to centre, so centre both clouds first.
- Rotation: maximise a trace; the SVD of the $3 \times 3$ matrix $H$ gives $R = VU^T$.
- Scale: sum of dot products divided by the squared size of the first cloud.
- Check the determinant, and protect against wrong pairs with RANSAC.
