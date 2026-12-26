# 01 - Stereo Disparity by Block Matching

> Summary of exercise sheet 01 of 3D Computer Vision. Not official material.

## What the lab asks
Take a rectified stereo pair (a left and a right photo of the same scene, taken by two cameras shifted sideways), and:

1. compute a **disparity map** with block matching,
2. turn every disparity into a **depth** value,
3. show the result as a coloured 3D point cloud.

> **Definition (rectified pair).** Two images whose rows are aligned: a scene point seen in row $y$ of the left image appears in the same row $y$ of the right image, only shifted horizontally.

> **Definition (disparity).** For a left pixel at column $x$ whose match sits at column $x_r$ in the right image, the disparity is $d = x - x_r \ge 0$. Close objects shift a lot, far objects barely move.

## Block matching with SAD
Matching single pixels is hopeless (many pixels share the same grey value), so we compare small square windows (blocks) around the pixels.

> **Formula (sum of absolute differences).** For a $k \times k$ block $L$ around the left pixel and the block $R_d$ around column $x-d$ in the right image: $\mathrm{SAD}(d) = \sum_{i,j} |L_{ij} - R_{d,ij}|$. The chosen disparity is $`d^* = \arg\min_d \mathrm{SAD}(d)`$.

> **Method (per pixel).**
> 1. Convert both images to greyscale.
> 2. Cut the $k \times k$ block centred on the left pixel.
> 3. For $d = 0, 1, \dots, d_{\max}-1$: cut the block centred at column $x-d$ in the same row of the right image (stop when it would leave the image) and compute its SAD.
> 4. Store the $d$ with the smallest SAD in the disparity map.

The search runs only to the **left** in the right image, because in a rectified pair the right camera sees everything shifted towards smaller columns. Border pixels closer than $k/2$ to the edge are skipped. The cost is about $H \cdot W \cdot d_{\max} \cdot k^2$ operations, so the lab speeds up the triple loop with a JIT compiler (numba). A small median filter afterwards removes isolated wrong disparities.

> **Example (one row, $k=3$).** Left row: $[5, 5, 10, 20, 80, 90, 30, 10]$; right row (same scene shifted by 2): $[10, 20, 80, 90, 30, 10, 7, 7]$. Take the left pixel at column 4 (value 80), block $[20, 80, 90]$.
> - $d=0$: right block $[90, 30, 10]$, SAD $= 70+50+80 = 200$
> - $d=1$: right block $[80, 90, 30]$, SAD $= 60+10+60 = 130$
> - $d=2$: right block $[20, 80, 90]$, SAD $= 0$
> - $d=3$: right block $[10, 20, 80]$, SAD $= 10+60+10 = 80$
>
> The minimum is at $`d^* = 2`$, exactly the true shift.

### Choosing the parameters
| Parameter | Small value | Large value |
|---|---|---|
| block size $k$ | sharp edges, but noisy, many mismatches | smooth map, blurred object borders |
| $d_{\max}$ | fast, but near objects get wrong values | slower, more chances for false matches |

The lab uses $k = 3$ and $d_{\max} = 250$ on full-size images, then a $3 \times 3$ median filter.

## From disparity to depth
Similar triangles between the two camera centres (distance $B$ apart, the baseline) and the scene point give the key stereo relation.

> **Formula (depth from disparity).** $`Z = \dfrac{f \, B}{d}`$, with focal length $f$ in pixels, baseline $B$ in metric units and disparity $d$ in pixels. $Z$ comes out in the unit of $B$.

> **Example.** With $f = 3740$ px and $B = 160$ mm, a disparity of $80$ px gives $Z = 3740 \cdot 160 / 80 = 7480$ mm, about $7.5$ m. Doubling the disparity to $160$ px halves the depth to $3.74$ m.

Depth is inversely proportional to disparity, so an error of one pixel matters much more for far points (small $d$) than for near ones.

## Showing the result in 3D
Every pixel $(x, y)$ with a valid depth becomes a 3D point $(x, y, Z)$ coloured with the left image's RGB value. To keep the plot responsive, the depth map and the colour image are both subsampled with the same step (every 5th pixel). The lab plots pixel coordinates against depth; a metric cloud would use $X = (x-u_0)Z/f$ and $Y = (y-v_0)Z/f$.

## Common mistakes
> **Mistake.** Dividing by a zero disparity. Pixels with $d = 0$ (no match, or a point at infinity) must be marked invalid (0 or NaN) before computing $Z$.

> **Mistake.** Storing disparities as 8-bit integers caps them at 255 and drops sub-pixel precision; choose $d_{\max}$ and the data type together.

> **Warning.** Some datasets crop the images and ship a disparity offset (here a `dmin` value). Then the true disparity is the measured one plus that offset, and forgetting it distorts all depths.

> **Pitfall.** Textureless areas (plain walls) and occluded regions (seen by one camera only) have no reliable minimum; block matching returns noise there.

## Methods
- **SAD block matching:** for each left pixel, slide a window along the same row of the right image and keep the shift with the lowest absolute-difference cost.
- **Median filtering:** remove isolated outlier disparities.
- **Triangulation for rectified stereo:** $Z = fB/d$ turns disparity into depth.
- **Point-cloud visualisation:** subsample, drop invalid depths, colour each 3D point by its image pixel.
