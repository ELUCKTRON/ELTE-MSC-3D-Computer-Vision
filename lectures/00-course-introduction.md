# 00 - Course Introduction

> Summary of lecture 00 of 3D Computer Vision. Not official material.

## Why 3D vision
Recovering the 3D structure of a scene from sensor data is one of the harder problems in computer science: the math is non-trivial, the data is noisy, and yet the results (3D models, maps, poses) are very visible and useful. The course needs both theory (geometry, linear algebra, estimation) and practical coding skill.

Two sensor types are used throughout:
- **Digital cameras** - give 2D images; 3D must be inferred from one or more views.
- **3D Lidars** - give point clouds directly; the work is fitting and interpreting them.

> **Example (autonomous car).** A self-driving vehicle is a loop: sensors observe the 3D world, *perception* turns raw data into a scene model, *planning* decides what to do, *control* drives the actuators. Vehicle-to-vehicle communication adds outside information. 3D vision lives in the perception block.

## Building blocks of the course
The course is organised around three layers that build on each other.

1. **Estimation theory.** Most problems reduce to a linear system that is solved in the least-squares sense.
2. **Point cloud processing.** Fitting simple shapes to 3D points, first plainly and then robustly.
3. **Camera-based vision.** Modelling how a camera forms an image and inverting that process with one, two or many views.

> **Notation (two kinds of linear systems).** *Inhomogeneous*: $A\mathbf{x} = \mathbf{b}$ with $\mathbf{b} \neq \mathbf{0}$, least-squares solution $\mathbf{x} = (A^T A)^{-1} A^T \mathbf{b}$. *Homogeneous*: $A\mathbf{x} = \mathbf{0}$, solved under $`\|\mathbf{x}\| = 1`$ by the right singular vector of $A$ for the smallest singular value.

> **Example (fitting a line both ways).** Points $(0,1), (1,3), (2,5)$. As $y = ax + b$ (inhomogeneous) the rows of $A$ are $`[x_i,\,1]`$ and $\mathbf{b} = [y_i]$, giving $a = 2, b = 1$. As $ax + by + c = 0$ (homogeneous) the rows are $`[x_i,\,y_i,\,1]`$; the null vector is proportional to $(2, -1, 1)$, the same line. The homogeneous form also handles vertical lines.

## Topic map
| Block | Topics |
|---|---|
| Estimation | least squares, homogeneous vs. inhomogeneous systems |
| Robust fitting | outliers, RANSAC, multi-model fitting |
| Point clouds | line, plane, circle and sphere fitting |
| Geometry | 2D/3D transformations, projections |
| Single view | pinhole and weak-perspective cameras, homography, calibration |
| Two views | epipolar geometry, F and E matrices, triangulation, planar motion |
| Many views | bundle adjustment, Tomasi-Kanade factorisation |
| Hardware | special sensors for 3D capture |

The lab part practises the same chain hands-on: affine transforms, the pinhole model, robust and multi-model fitting, panorama stitching with homographies, calibration with a 3D object or a chessboard, stereo reconstruction (estimate F, decompose E, triangulate), and reconstruction with a weak-perspective model via factorisation.

## Related fields
The course draws on and feeds into linear algebra, numerical methods, computer graphics, image processing, machine learning, GPU programming, and sensor fusion for vehicles.

> **Tip.** Refresh SVD, eigen-decomposition and homogeneous coordinates early - almost every later method (homography, calibration, fundamental matrix, triangulation) ends in "stack equations into $A$, take the smallest singular vector".

## In one minute
- 3D vision recovers scene geometry from cameras (images) and Lidars (point clouds).
- In a self-driving pipeline it is the perception step between sensors and planning.
- Core math: least squares for $A\mathbf{x}=\mathbf{b}$ and SVD for $A\mathbf{x}=\mathbf{0}$ with $`\|\mathbf{x}\|=1`$.
- Real data has outliers, so robust methods such as RANSAC are central.
- Camera topics go from one view (camera model, homography, calibration) to two views (epipolar geometry, triangulation) to many views (bundle adjustment, factorisation).
- Labs implement each step, up to a full 3D reconstruction from stereo and from the weak-perspective model.
