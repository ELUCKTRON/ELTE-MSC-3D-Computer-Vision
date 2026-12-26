# Oral exam and quizzes: fall 2026

Source: course page cv.inf.elte.hu (checked 2026-12-19). One of 17 topics is drawn at random, followed by a discussion with the lecturer.

**How it goes** (students' experience): after the draw you have 10 to 15 minutes to write what you know about the topic on paper, then the discussion starts. Know how each method would be implemented, step by step, but not as lines of code. For the best grade you need all the math.

**Exam dates** (room 0-411, 10:30): 15 Dec, 21 Dec 2026, 4 Jan, 11 Jan, 18 Jan, 25 Jan 2027.

**Grading:** oral exam 50 points, assignments 50 points. At least 20 points are needed from each part. Grades: 85 excellent (5), 70 good (4), 55 satisfactory (3), 40 pass (2).

**Quizzes:** 10 quizzes with 5 questions each. 4-5 correct: +1, 3 correct: 0, fewer: -1. One retake in the first week of the exam period: 25 questions, 17 correct answers needed.

## Where to start

| Step | File | Use |
|---|---|---|
| 1 | [oral-exam-course-recap.pdf](oral-exam-course-recap.pdf), [00-overview-cheat-sheet.pdf](oral-solutions/00-overview-cheat-sheet.pdf) | the whole course in a few pages |
| 2 | [topic-explanations/](topic-explanations) | understand one topic |
| 3 | [oral-solutions/](oral-solutions) | the full answer with all the math |
| 4 | [oral-exam-talking-points.pdf](oral-exam-talking-points.pdf), [oral-sketches/](oral-sketches) | say it aloud, draw the figures |
| 5 | [topic-cheat-sheets/](topic-cheat-sheets), [oral-exam-cheat-sheet.pdf](oral-exam-cheat-sheet.pdf), [oral-exam-skim-guide.pdf](oral-exam-skim-guide.pdf) | last review |
| 6 | [oral-exam-topic-connections.pdf](oral-exam-topic-connections.pdf) | how the topics are connected |

## Topics

`topic-explanations/`, `oral-solutions/` and `topic-cheat-sheets/` use the topic number and the same file names. The files in `oral-sketches/` start with the topic number, followed by the sheet number that is printed on the page. `oral-exam-talking-points.pdf` and `oral-exam-cheat-sheet.pdf` have their own section numbers. When they say "topic 7", they mean their own section 7.

| # | Topic | Slides (`university/lectures/`, not included) | Sketch sheets | Talking points section | Cheat sheet section |
|---|---|---|---|---|---|
| 1 | [Estimation theory: homogeneous and inhomogeneous linear systems](oral-solutions/01-basic-estimation-theory.pdf) | 03 matrix derivatives, 03 circle and ellipse fitting, 03 Lagrange multipliers | [01](oral-sketches/01-sheet-01-inhomogeneous-linear-systems-least-squares.pdf), [02](oral-sketches/01-sheet-02-homogeneous-linear-systems-and-lagrange-multipliers.pdf), [03](oral-sketches/01-sheet-03-circle-sphere-and-ellipse-fitting.pdf) | 1, 2, 3 | 2-5 |
| 2 | [RANSAC](oral-solutions/02-ransac.pdf) | 03 RANSAC slides | [05](oral-sketches/02-sheet-05-robust-fitting-ransac.pdf) | 4 | 6 |
| 3 | [Multi-model fitting: sequential RANSAC, MultiRANSAC](oral-solutions/03-multi-model-fitting.pdf) | 03 RANSAC slides | [06](oral-sketches/03-sheet-06-multi-model-fitting-sequential-and-multi-ransac.pdf) | 5 | 6, 18 |
| 4 | [Camera models: perspective, orthogonal, weak-perspective](oral-solutions/04-camera-models.pdf) | 04 perspective camera | [07](oral-sketches/04-sheet-07-camera-models-perspective-and-weak-perspective.pdf) | 6 | 8 |
| 5 | [Calibration with a spatial object: estimating and decomposing P](oral-solutions/05-calibration-with-3d-object.pdf) | 04 perspective camera, 07 RQ decomposition | [10](oral-sketches/05-sheet-10-camera-calibration-with-a-spatial-object.pdf) | 7 | 10 |
| 6 | [Chessboard calibration, radial and tangential distortion](oral-solutions/06-chessboard-calibration-and-distortion.pdf) | 04 perspective camera | [11](oral-sketches/06-sheet-11-chessboard-calibration-zhang-method-and-radial-distortion.pdf) | 8 | 10 |
| 7 | [Plane-plane homography, panoramas](oral-solutions/07-homography-and-panoramas.pdf) | 04 perspective camera | [08](oral-sketches/07-sheet-08-homography-definition-and-applications.pdf) | 9 | 7, 9 |
| 8 | [Homography estimation, data normalization](oral-solutions/08-homography-estimation-and-normalization.pdf) | 04 perspective camera | [09](oral-sketches/08-sheet-09-homography-estimation-and-data-normalization.pdf) | 10 | 9 |
| 9 | [Epipolar geometry, E and F, rectification](oral-solutions/09-epipolar-geometry-e-f-rectification.pdf) | 08 epipolar geometry | [12](oral-sketches/09-sheet-12-epipolar-geometry-essential-and-fundamental-matrices.pdf) | 11 | 11, 13 |
| 10 | [Estimating E and F, normalization, decomposing E](oral-solutions/10-estimation-of-e-and-f.pdf) | 08 epipolar geometry | [13](oral-sketches/10-sheet-13-fundamental-matrix-estimation-eight-point-method.pdf), [16](oral-sketches/10-sheet-16-essential-matrix-decomposition-and-stereo-reconstruction.pdf) | 12 | 13, 14 |
| 11 | [Triangulation: standard and general stereo](oral-solutions/11-triangulation.pdf) | 08 epipolar geometry | [14](oral-sketches/11-sheet-14-standard-stereo-and-rectification.pdf), [15](oral-sketches/11-sheet-15-triangulation.pdf) | 13 | 11, 14 |
| 12 | [Stereo for planar motion](oral-solutions/12-stereo-for-planar-motion.pdf) | 08 epipolar geometry | [17](oral-sketches/12-sheet-17-stereo-vision-for-planar-motion.pdf) | 14 | 17 |
| 13 | [Tomasi-Kanade factorization (orthogonal and weak-perspective)](oral-solutions/13-tomasi-kanade-factorization.pdf) | 11 multi-camera slides | [18](oral-sketches/13-sheet-18-tomasi-kanade-factorization.pdf), [21](oral-sketches/13-sheet-21-tomasi-kanade-factorization-with-missing-data.pdf) | 15 | 17 |
| 14 | [Merging stereo reconstructions, similarity point-set registration](oral-solutions/14-merging-reconstructions-point-registration.pdf) | 10 point registration, 11 multi-camera slides | [19](oral-sketches/14-sheet-19-point-registration-merging-stereo-reconstructions.pdf) | 16 | 15 |
| 15 | [Numerical optimization](oral-solutions/15-numerical-optimization.pdf) | 11 numerical optimization | [04](oral-sketches/15-sheet-04-numerical-optimization-newton-gauss-newton-levenberg-marquardt.pdf) | 17 | 16 |
| 16 | [Bundle adjustment](oral-solutions/16-bundle-adjustment.pdf) | 11 multi-camera slides | [20](oral-sketches/16-sheet-20-bundle-adjustment.pdf) | 18 | 16 |
| 17 | [Reconstruction with laser scanning, depth cameras, LiDAR](topic-explanations/17-laser-depth-cameras-lidar.md) | (no dedicated slides) | - | - | 18 |

Rectification (topic 9) is on sketch sheet 14.

## Easy to get wrong

- **Point-plane distance:** do not forget the square root in the denominator: $|ax_0+by_0+cz_0+d|/\sqrt{a^2+b^2+c^2}$.
- **RANSAC iterations:** $k \ge \log(1-\eta)/\log(1-(1-\varepsilon)^K)$ is always rounded up. Some sheets show the slide values, which are rounded to the nearest number (73 instead of 74, 17 instead of 18, 368 instead of 369).
- **Tangential distortion (OpenCV):** it is added to the radial part: $x_d = xL(r) + 2p_1xy + p_2(r^2+2x^2)$, $y_d = yL(r) + 2p_2xy + p_1(r^2+2y^2)$.
- **Two ways to write the pose:** $`\mathbf{X}_2 = \mathbf{R}\mathbf{X}_1 + \mathbf{t}`$ gives $`\mathbf{P}_2 = \mathbf{K}_2[\mathbf{R} \mid \mathbf{t}]`$ and $`\mathbf{E} = [\mathbf{t}]_\times\mathbf{R}`$. $`\mathbf{X}_2 = \mathbf{R}(\mathbf{X}_1 - \mathbf{t})`$ gives $`\mathbf{P}_2 = \mathbf{K}_2[\mathbf{R} \mid -\mathbf{R}\mathbf{t}]`$ and $`\mathbf{E} = \mathbf{R}[\mathbf{t}]_\times`$ (up to sign). Do not mix them.

## Notebooks

The worked notebooks in [lectures/](../lectures) start with the class number. The math that they need is in [math-foundation-notebooks/](math-foundation-notebooks).
