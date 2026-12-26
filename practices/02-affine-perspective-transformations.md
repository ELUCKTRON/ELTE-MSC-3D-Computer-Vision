# 02 - Affine and Perspective Transformations

> Summary of exercise sheet 02 of 3D Computer Vision. Not official material.

## What the lab asks
Write each basic 2D image transformation as a $3 \times 3$ matrix acting on homogeneous coordinates, apply it to an image (with OpenCV and by hand), and combine several of them into one matrix, including a perspective part.

> **Notation (homogeneous coordinates).** A pixel $(x, y)$ is written as $(x, y, 1)^\top$. A vector $(x', y', w')^\top$ stands for the pixel $(x'/w', y'/w')$; multiplying it by any non-zero number gives the same pixel.

With this trick translation also becomes a matrix product, so any chain of transformations collapses into a single matrix.

## The basic transformations
| Name | Top two rows (last row is $0\ 0\ 1$) | Effect on $(x, y)$ |
|---|---|---|
| translation | $(1, 0, t_x)$ and $(0, 1, t_y)$ | $(x+t_x,\ y+t_y)$ |
| scaling | $(s_x, 0, 0)$ and $(0, s_y, 0)$ | $(s_x x,\ s_y y)$ |
| rotation | $(\cos\theta, -\sin\theta, 0)$ and $(\sin\theta, \cos\theta, 0)$ | turn by $\theta$ about the origin |
| shear | $(1, k, 0)$ and $(0, 1, 0)$ | $(x+ky,\ y)$ |

OpenCV's `warpAffine` takes just these top two rows (a $2 \times 3$ matrix) plus the output size.

> **Example (shear).** With $k = 0.5$ the point $(2, 4)$ goes to $(2 + 0.5 \cdot 4,\ 4) = (4, 4)$; points on the $x$-axis ($y=0$) do not move.

## Composing transformations
Matrices act right to left: in $`T = T_{\text{trans}}\, R\, S_{\text{shear}}\, S_{\text{scale}}`$ the image is first scaled, then sheared, rotated and finally translated.

> **Rule.** Matrix products do not commute, so the order of the factors changes the result.

> **Example (order matters).** Point $p = (2, 1)$, rotation by $90^\circ$ (which sends $(x,y)$ to $`(-y, x)`$), translation $t = (3, 0)$.
> - Rotate, then translate: $(2,1) \to (-1, 2) \to (2, 2)$.
> - Translate, then rotate: $(2,1) \to (5, 1) \to (-1, 5)$.

> **Rule (rotation about the image centre).** Rotation matrices turn around the origin, which in images is the top-left corner. To turn about a centre $c$ use $`T(c)\, R\, T(-c)`$: shift $c$ to the origin, rotate, shift back.

## Perspective (projective) transformation
Filling in the bottom row gives the most general invertible map of the plane that keeps straight lines straight.

> **Formula (projective map).** With the matrix rows $(a, b, c)$, $(d, e, f)$, $(g, h, 1)$ the output pixel is
> $x' = \dfrac{ax+by+c}{gx+hy+1}$, $\quad y' = \dfrac{dx+ey+f}{gx+hy+1}$.

The denominator now depends on the position, so distant parts of the image shrink and parallel lines may meet: the look of a tilted photo. With $g = h = 0$ the map is affine again.

> **Example.** Take the identity matrix but set $g = 0.1$. The point $(10, 5)$ gives $w' = 0.1 \cdot 10 + 1 = 2$, so it lands at $(10/2,\ 5/2) = (5, 2.5)$, while the origin stays fixed.

OpenCV can compute the matrix from four point pairs (`getPerspectiveTransform`), e.g. the four image corners and where they should go, and apply it with `warpPerspective`.

### The hierarchy
| Class | Degrees of freedom | What stays invariant |
|---|---|---|
| translation | 2 | everything except position |
| rigid (rotation + translation) | 3 | lengths, angles |
| similarity (+ uniform scale) | 4 | angles, length ratios |
| affine | 6 | parallel lines, ratios along a line |
| projective | 8 | straight lines, cross-ratio |

A projective matrix has 9 entries but only 8 degrees of freedom, because scaling the whole matrix does not change the mapping. Four point pairs (8 equations) are therefore enough to fix it.

## Applying a matrix by hand
The lab also loops over every source pixel, multiplies its homogeneous coordinates by $T$, divides by the third entry when the map is projective, and writes the colour into the target pixel if it lies inside the image.

> **Mistake (forward mapping).** Pushing source pixels forward leaves holes when the map enlarges the image, and several pixels can collide. The clean way is inverse mapping: for every *target* pixel compute $T^{-1}$ times it and sample (interpolate) the source there. This is what `warpAffine` and `warpPerspective` do internally.

> **Pitfall.** Image arrays are indexed `[row, column]`, i.e. $[y, x]$; mixing the two silently mirrors the transformation along the diagonal. Also convert angles to radians before calling `cos` and `sin`.

> **Pitfall.** After scaling up or shearing, pass a larger output size, otherwise the result is cropped.

### Interpolation, output size and shrinking
The position $T^{-1}\mathbf x'$ usually falls between pixels, so the source has to be interpolated there.

> **Formula (bilinear interpolation).** With $x_0 = \lfloor x \rfloor$, $y_0 = \lfloor y \rfloor$ and the fractions $\alpha = x - x_0$, $\beta = y - y_0$:
> $I(x,y) = (1-\alpha)(1-\beta)I(x_0,y_0) + \alpha(1-\beta)I(x_0+1,y_0) + (1-\alpha)\beta I(x_0,y_0+1) + \alpha\beta I(x_0+1,y_0+1)$.

- **Nearest neighbour** copies the closest pixel: blocky, but it never invents values, so it is right for label masks. Bilinear is smooth and slightly blurry.
- **How many holes?** An affine map scales areas by $|\det A|$. Zooming by 2 gives $|\det A| = 4$, so forward mapping leaves at least $3/4$ of the target empty; shrinking makes pixels collide instead.
- **Strong shrinking** skips most source pixels and causes aliasing, even with inverse mapping: blur first, or resize with area averaging.
- **Whole image visible:** map the four corners, use the size of the box around them as output size, and shift the result so that this box starts at $(0,0)$.

> **Rule (affine map from points).** 6 unknowns and 2 equations per pair: 3 non-collinear pairs fix an affine map (`getAffineTransform`). A rectangle then always becomes a parallelogram; an arbitrary quadrilateral needs the projective map.

> **Pitfall.** OpenCV expects the output size as (width, height), the reverse of an array's `shape`. In `getRotationMatrix2D` a positive angle in degrees turns the picture counter-clockwise on the screen, while the matrix $R$ above turns it clockwise, because the image $y$-axis points down.

## Methods
- **Homogeneous coordinates:** write every 2D map as a $3 \times 3$ matrix so translations compose by multiplication.
- **Affine warping:** `warpAffine` with the top $2 \times 3$ part of the matrix.
- **Composition:** multiply matrices in reverse order of application; use $T(c)RT(-c)$ to rotate about a point.
- **Perspective warping:** divide by $w'$; get the matrix from 4 point pairs with `getPerspectiveTransform`.
- **Manual warping:** loop over pixels; prefer inverse mapping to avoid holes, with bilinear interpolation.
