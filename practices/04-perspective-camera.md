# 04 - The Perspective Camera

> Summary of exercise sheet 04 of 3D Computer Vision. Not official material.

## What the lab asks
Implement the pinhole (perspective) camera model and use it to render a 3D point cloud (a bridge model stored as an `.xyz` file) onto a blank image. Buttons move a virtual camera around the object on a sphere (left/right, up/down, zoom), and each move re-projects all points.

## Three coordinate systems
| System | Coordinates | Meaning |
|---|---|---|
| world | $\mathbf X_w = (X_w, Y_w, Z_w)$ | fixed global frame of the scene |
| camera | $\mathbf X_C = (X_C, Y_C, Z_C)$ | origin at the camera centre, $Z_C$ along the viewing direction |
| image | $(u, v)$ | pixel position |

The **extrinsic** parameters (rotation $R$, camera position $\mathbf t$) link world and camera frame; the **intrinsic** parameters (matrix $K$) link camera frame and pixels.

## World to camera
> **Formula (extrinsics).** $\mathbf X_C = R(\mathbf X_w - \mathbf t)$, where $\mathbf t$ is the camera centre in world coordinates and the rows of $R$ are the camera's $x$, $y$, $z$ axes written in world coordinates.

First move the origin to the camera, then express the vector in the camera's own axes. In matrix form on homogeneous points this is $`R\,[\,I \mid -\mathbf t\,]`$. (Many books write $[R \mid \mathbf t']$ instead; then $\mathbf t' = -R\mathbf t$.)

## Camera to pixels
> **Formula (intrinsic matrix).** $`K = \begin{bmatrix} f k_u & 0 & u_0 \\ 0 & f k_v & v_0 \\ 0 & 0 & 1 \end{bmatrix}`$ with focal length $f$, pixel densities $k_u, k_v$ and principal point $(u_0, v_0)$.

> **Formula (perspective projection).** $(u, v, 1)^\top \sim K \mathbf X_C$, i.e. $u = f k_u \dfrac{X_C}{Z_C} + u_0$, $\quad v = f k_v \dfrac{Y_C}{Z_C} + v_0$.

The division by the depth $Z_C$ is what makes far objects small. All together: $`\mathbf u \sim K R [\,I \mid -\mathbf t\,] \mathbf X_w`$, a single $3 \times 4$ projection matrix.

## Placing the virtual camera on a sphere
The camera position comes from spherical angles $\varphi$ (azimuth), $\theta$ (polar angle) and radius $r$:

```math
\mathbf t = r\,(\cos\varphi \sin\theta,\ \sin\varphi \sin\theta,\ \cos\theta)
```

The camera should look at the world origin, so its axes are built like this:

1. $z$-axis: the unit vector from the camera towards the origin, $`-\mathbf t / \|\mathbf t\|`$.
2. $y$-axis: a horizontal vector perpendicular to it, $(t_y, -t_x, 0)$ normalised; its sign is flipped depending on $\theta$ so the image does not turn upside down.
3. $x$-axis: $\mathbf y \times \mathbf z$, which completes a right-handed frame.
4. $R$ = the three axes stacked as rows.

> **Example.** $K$ with $f k_u = f k_v = 1000$, $(u_0, v_0) = (400, 300)$; camera at $\varphi = 0$, $\theta = 90^\circ$, $r = 10$.
> - Centre: $\mathbf t = (10, 0, 0)$. Axes: $z = (-1, 0, 0)$, $y = (0, 1, 0)$ (after the sign flip), $x = y \times z = (0, 0, 1)$.
> - World origin: $\mathbf X_w - \mathbf t = (-10, 0, 0)$, so $\mathbf X_C = (0, 0, 10)$ and it lands on the principal point $(400, 300)$, as expected for the point we look at.
> - World point $(0, 1, 2)$: $\mathbf X_w - \mathbf t = (-10, 1, 2)$, so $\mathbf X_C = (2, 1, 10)$, giving $u = 1000 \cdot 2/10 + 400 = 600$ and $v = 1000 \cdot 1/10 + 300 = 400$.

## Rendering loop
> **Method (draw a point cloud).**
> 1. For every point compute $\mathbf X_C = R(\mathbf X_w - \mathbf t)$.
> 2. Mark it as behind the camera if $Z_C < 0$ (the lab colours these differently).
> 3. Multiply by $K$ and divide by the third coordinate.
> 4. Round to integers and draw a small dot if $(u, v)$ is inside the image.

The buttons change $\varphi$ or $\theta$ by $0.1$ rad, or divide/multiply $r$ by $1.1$ (zoom), then recompute $R$, $\mathbf t$ and redraw.

## Field of view, zoom and vanishing points
> **Formula (field of view).** An image $W$ pixels wide with a centred principal point sees the horizontal angle $2\arctan\dfrac{W}{2 f k_u}$. Pixel $(u, v)$ belongs to the ray $`\mathbf X_C = Z_C\,K^{-1}(u, v, 1)^\top`$.

> **Example.** $W = 800$ and $f k_u = 1000$: $2\arctan 0.4 \approx 43.6^\circ$.

- **Zooming** (changing $f$) only scales the picture about the principal point. **Moving** the camera changes the depths by different factors, so it alone changes the perspective.
- **Vanishing point:** all lines with direction $\mathbf d$ meet in the image at $`KR\,\mathbf d`$, wherever the camera stands. If $\mathbf d$ is parallel to the image plane, they stay parallel.
- **Horizon:** the vanishing points of all horizontal directions lie on the line $`K^{-\top}R\,\mathbf n`$, with $\mathbf n$ the up vector.

> **Formula (Rodrigues).** A rotation by $\alpha$ about the unit axis $\mathbf k$ is $`R = I + \sin\alpha\,[\mathbf k]_\times + (1 - \cos\alpha)\,[\mathbf k]_\times^2`$. OpenCV stores it as the rotation vector $\alpha\mathbf k$.

## Projecting a LiDAR scan into a photo
> **Method.**
> 1. Take the LiDAR frame as the world frame. The camera-LiDAR calibration gives $K$, $R$ and $\mathbf t'$ in the form $\mathbf X_C = R\mathbf X_w + \mathbf t'$.
> 2. Project all points; keep those with $Z_C > 0$ that fall inside the photo.
> 3. Colour the photo's dots by depth to check the calibration by eye, or give each 3D point the colour of its pixel.
> 4. Render the coloured cloud from a virtual camera. Where several points hit one pixel, the nearest must win: draw from far to near, or keep a depth buffer.

If a nearer object covers a point, the point is projected all the same and picks up the colour of that object. This happens mainly along depth edges.

## Common mistakes
> **Mistake.** Projecting points with $Z_C \le 0$. The division flips their sign, so points behind the camera appear mirrored in the image. They must be skipped (or clipped) before projecting.

> **Pitfall.** Mixing up the two extrinsic conventions $R(\mathbf X - \mathbf t)$ and $R\mathbf X + \mathbf t$: the second $\mathbf t$ is *not* the camera position.

> **Warning.** A rotation matrix needs orthonormal rows and $\det R = +1$; forgetting to normalise an axis or using $\mathbf z \times \mathbf y$ instead of $\mathbf y \times \mathbf z$ gives a mirrored image.

> **Pitfall.** The construction of the $y$-axis breaks down when the camera sits on the $z$-axis ($\theta = 0$ or $\pi$), because $(t_y, -t_x, 0)$ becomes the zero vector.

## Methods
- **Extrinsic transform:** $\mathbf X_C = R(\mathbf X_w - \mathbf t)$ with camera axes as rows of $R$.
- **Pinhole projection:** multiply by $K$, divide by depth.
- **Look-at camera from spherical coordinates:** position from $(\varphi, \theta, r)$, axes from the viewing direction and a cross product.
- **Vanishing point and horizon:** $`KR\,\mathbf d`$ and $`K^{-\top}R\,\mathbf n`$.
- **LiDAR overlay:** project with the calibrated $K$, $R$, $\mathbf t'$ and test the depth.
- **Visibility test:** keep only points with positive depth and inside the image.
