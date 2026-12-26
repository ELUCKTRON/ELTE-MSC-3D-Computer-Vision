# 07 - Camera Calibration: RQ Decomposition

> Summary of lecture 07 of 3D Computer Vision. Not official material.

## Where the RQ decomposition is needed
Calibration with a known 3D object gives the $3 \times 4$ projection matrix $P$ as twelve plain numbers. The useful camera data (focal lengths, principal point, orientation) are still mixed together in it. The left $3 \times 3$ block is a product $A = KR$, and the RQ decomposition pulls the two factors apart.

> **Definition (RQ decomposition).** Write a $3 \times 3$ matrix as $A = KR$, where $K$ is upper triangular (the intrinsics) and $R$ is orthonormal (the rotation of the camera).

> **Note.** The better known QR decomposition has the order "orthonormal times triangular". Here the triangular factor stands on the left, so all operations act on the **columns** of $A$, by multiplication from the right.

## The idea: three rotations, three zeros
An upper triangular matrix has zeros at $(3,2)$, $(3,1)$ and $(2,1)$. Each of them is made by one rotation about one coordinate axis. Rotating about an axis leaves the column of that axis alone and mixes the other two, so one angle is enough to remove one entry.

| Step | Product | Columns mixed | New zero | Angle |
|---|---|---|---|---|
| 1 | $B = A R_x(\alpha)$ | 2 and 3 | $(3,2)$ | $\tan\alpha = -a_{32}/a_{33}$ |
| 2 | $C = B R_y(\beta)$ | 1 and 3 | $(3,1)$ | $\tan\beta = b_{31}/b_{33}$ |
| 3 | $D = C R_z(\gamma)$ | 1 and 2 | $(2,1)$ | $\tan\gamma = -c_{21}/c_{22}$ |

If the denominator is zero, the angle is $90^\circ$. In a program use `arctan2` with the two entries; it covers this case without a special branch.

**Where the first angle comes from.** The second column of $B$ is $\cos\alpha$ times column 2 plus $\sin\alpha$ times column 3 of $A$. Its last entry must vanish: $a_{32}\cos\alpha + a_{33}\sin\alpha = 0$. The other two angles follow in the same way.

**Why the order matters.** A later step must not destroy an earlier zero.
- Step 2 does not touch column 2, so the zero at $(3,2)$ stays.
- Step 3 mixes columns 1 and 2. Both already end in zero, so their mixture ends in zero too.

> **Formula (result).** $A R_x R_y R_z = D$, so $`A = D\,(R_x R_y R_z)^T`$. Therefore $K = D$ and $R = (R_x R_y R_z)^T$. No matrix has to be inverted, because the inverse of a rotation is its transpose.

## Making the result unique
For any diagonal matrix $S$ with entries $\pm 1$ we have $S^2 = I$, so $DR = (DS)(SR)$ is another valid split. The camera tells us which one is right.

> **Rule (sign and scale).**
> 1. Focal lengths are positive: choose $S$ so that the diagonal of $K$ is positive. Column $i$ of $K$ and row $i$ of $R$ change sign together.
> 2. $P$ is only known up to scale: divide $K$ by its last entry so that $K_{33} = 1$.
> 3. $R$ must be a rotation: if $\det R = -1$, start again with $-P$, which describes the same camera.

If $A$ is invertible, the decomposition with a positive diagonal is unique.

## From P to all camera parameters
> **Method (decompose the projection matrix).**
> 1. Split $`P = [A \mid \mathbf{p}_4]`$.
> 2. RQ decomposition of $A$ gives $K$ and $R$; repair signs and scale. Divide $`\mathbf{p}_4`$ by the same number as $K$.
> 3. With $P = KR[I \mid -\mathbf{t}]$ the camera centre is $`\mathbf{t} = -R^T K^{-1}\mathbf{p}_4`$.

> **Example.** Let
>
> ```math
> P = \begin{bmatrix} 10 & 3 & 4 & 20 \\ 0 & 11 & -2 & -10 \\ 0 & 0.6 & 0.8 & 4 \end{bmatrix}
> ```
>
> - Step 1: $\tan\alpha = -0.6/0.8$, so $\cos\alpha = 0.8$ and $\sin\alpha = -0.6$. New column 2: $`0.8\,(3, 11, 0.6) - 0.6\,(4, -2, 0.8) = (0, 10, 0)`$. New column 3: $`0.6\,(3, 11, 0.6) + 0.8\,(4, -2, 0.8) = (5, 5, 1)`$.
> - Steps 2 and 3: the entries $(3,1)$ and $(2,1)$ are already $0$, so $\beta = \gamma = 0$.
> - Result: the diagonal is positive and $K_{33} = 1$, so nothing has to be repaired:
>
> ```math
> K = \begin{bmatrix} 10 & 0 & 5 \\ 0 & 10 & 5 \\ 0 & 0 & 1 \end{bmatrix}, \qquad R = \begin{bmatrix} 1 & 0 & 0 \\ 0 & 0.8 & -0.6 \\ 0 & 0.6 & 0.8 \end{bmatrix}
> ```
>
> - Centre: $`K^{-1}\mathbf{p}_4 = (0, -3, 4)`$ and $\mathbf{t} = -R^T(0, -3, 4) = (0, 0, -5)$.
> - Check: $KR$ gives back the left block of $P$.

## Common mistakes
> **Mistake.** Using a QR routine on $A$ directly. It returns the factors in the wrong order, and the triangular one is not $K$.

> **Mistake.** Reading the focal lengths before the sign repair. Library functions may return negative diagonal entries.

> **Pitfall.** Two conventions exist for the translation. With $P = KR[I \mid -\mathbf{t}]$ the vector $\mathbf{t}$ is the camera centre. With $P = K[R \mid \mathbf{t}']$ it is $`\mathbf{t}' = K^{-1}\mathbf{p}_4 = -R\mathbf{t}`$.

> **Warning.** With noisy points the skew $K_{12}$ is not exactly zero. A large value means bad point pairs or points that lie almost in one plane.

## In one minute
- RQ splits the left block of $P$ into $K$ (upper triangular) and $R$ (rotation).
- Three axis rotations from the right make the zeros at $(3,2)$, $(3,1)$, $(2,1)$, in this order.
- Each angle comes from one equation of the form $a\cos\alpha + b\sin\alpha = 0$.
- $K = D$ and $R = (R_xR_yR_z)^T$.
- Repair: positive diagonal of $K$, $K_{33} = 1$, $\det R = +1$.
- Then $`\mathbf{t} = -R^TK^{-1}\mathbf{p}_4`$ is the camera centre.
