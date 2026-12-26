# 📷 3D Computer Vision — Course Materials

<p align="center">
  <img alt="University: ELTE" src="https://img.shields.io/badge/University-ELTE-1F4E79?style=for-the-badge">
  <img alt="Program: MSc Autonomous Systems and Intelligent Robots (EIT Digital)" src="https://img.shields.io/badge/Program-MSc%20Autonomous%20Systems%20and%20Intelligent%20Robots%20%28EIT%20Digital%29-1F4E79?style=for-the-badge">
  <img alt="Semester: 1" src="https://img.shields.io/badge/Semester-1-6A1B9A?style=for-the-badge">
  <img alt="Summaries: 18" src="https://img.shields.io/badge/Summaries-18-B26A00?style=for-the-badge">
  <img alt="Status: Completed" src="https://img.shields.io/badge/Status-Completed-2E7D32?style=for-the-badge">
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&amp;logo=python&amp;logoColor=white">
  <img alt="NumPy" src="https://img.shields.io/badge/NumPy-013243?style=for-the-badge&amp;logo=numpy&amp;logoColor=white">
  <img alt="OpenCV" src="https://img.shields.io/badge/OpenCV-5C3EE8?style=for-the-badge&amp;logo=opencv&amp;logoColor=white">
  <img alt="Matplotlib" src="https://img.shields.io/badge/Matplotlib-11557C?style=for-the-badge">
  <img alt="Jupyter" src="https://img.shields.io/badge/Jupyter-F37626?style=for-the-badge&amp;logo=jupyter&amp;logoColor=white">
</p>

> **Lecture summaries, practice summaries, homework and exam practice for the course 3D Computer Vision, sorted class by class.** Made for students who take this course now, prepare for the exam, or want to learn the topic on their own.

---

## 📖 Table of Contents

- [📚 About the Course](#-about-the-course)
- [🧠 Topics Covered](#-topics-covered)
- [📅 Class by Class](#-class-by-class)
- [📂 Repository Structure](#-repository-structure)
- [🚀 Getting Started](#-getting-started)
- [📌 Notes](#-notes)
- [🔗 External Resources](#-external-resources)
- [📜 Disclaimer](#-disclaimer)
- [🌟 Star This Repo](#-star-this-repo)

---

## 📚 About the Course

| Detail | Info |
|---|---|
| **🏫 University** | Eötvös Loránd University (ELTE), Budapest |
| **🎓 Program** | MSc Autonomous Systems and Intelligent Robots (EIT Digital) |
| **📆 Semester** | 1 |
| **📘 Lectures** | 7 summaries (PDF and Markdown) |
| **📝 Practices** | 11 summaries (PDF and Markdown) |
| **🏠 Homework** | 61 files in [`homework/`](homework) |
| **🧾 Exams** | 83 files in [`exams/`](exams) |
| **🧰 Tools** | Python, NumPy, OpenCV, Matplotlib, Jupyter |

Semester 1 course of the MSc on getting 3D information from ordinary photos and point clouds: camera models, calibration, robust fitting, stereo geometry and the reconstruction of a whole scene. This repository has class summaries, worked notebooks, two larger assignments and a full set of exam material.

🎯 In this course we learned how to calibrate a camera, find planes and spheres in a point cloud, and turn a few photos into one coloured 3D point cloud.

---

## 🧠 Topics Covered

- **Estimation** — solving homogeneous and inhomogeneous linear systems with least squares and SVD
- **RANSAC** — fitting lines, planes and spheres to data with many wrong points, for one or several models
- **Camera models** — how a 3D point becomes a pixel, with the perspective and the weak-perspective camera
- **Calibration** — finding the camera matrix with a chessboard or a known 3D object, and removing lens distortion
- **Homography** — the mapping between two planes, used for panoramas, with data normalization
- **Epipolar geometry** — the essential and the fundamental matrix, which connect two photos of the same scene
- **Triangulation** — calculating the 3D point from its two pixels
- **Point registration** — finding scale, rotation and translation to join two point clouds
- **Tomasi-Kanade factorization** — cameras and points from many photos with one SVD
- **Bundle adjustment** — improving all cameras and points together with Levenberg-Marquardt

---

## 📅 Class by Class

The number of a class is also the number at the start of the file names, so every file with `00-` belongs to class 0.

| Class | Lecture | Practice |
|:---:|---|---|
| **00** | [Course Introduction](<lectures/00-course-introduction.pdf>) | – |
| **01** | – | [Stereo Disparity by Block Matching](<practices/01-stereo-disparity-block-matching.pdf>) |
| **02** | – | [Affine and Perspective Transformations](<practices/02-affine-perspective-transformations.pdf>) |
| **03** | [RANSAC and Robust Line Fitting](<lectures/03-ransac-line-fitting.pdf>) | [RANSAC Line Fitting](<practices/03-ransac-line-fitting.pdf>) |
| **04** | [Perspective Camera, Homography and Calibration](<lectures/04-perspective-camera.pdf>) | [The Perspective Camera](<practices/04-perspective-camera.pdf>) |
| **05** | – | [Multi-Model RANSAC](<practices/05-multi-model-ransac.pdf>) |
| **06** | – | [Homography Estimation](<practices/06-homography.pdf>) |
| **07** | [Camera Calibration: RQ Decomposition](<lectures/07-camera-calibration.pdf>) | [Camera Calibration](<practices/07-camera-calibration.pdf>) |
| **08** | [Epipolar Geometry and Stereo Vision](<lectures/08-epipolar-geometry.pdf>) | [Epipolar Geometry and the Eight-Point Algorithm](<practices/08-epipolar-geometry.pdf>) |
| **09** | – | [Robust Epipolar Geometry, Pose Recovery and Triangulation](<practices/09-epipolar-geometry-ransac-triangulation.pdf>) |
| **10** | [Point Set Registration](<lectures/10-point-registration.pdf>) | [Point Set Registration](<practices/10-point-registration.pdf>) |
| **11** | [Bundle Adjustment and Tomasi-Kanade Factorization](<lectures/11-bundle-adjustment-tomasi-kanade.pdf>) | [Tomasi-Kanade Factorization](<practices/11-bundle-adjustment-tomasi-kanade.pdf>) |

---

## 📂 Repository Structure

Click a name to open it. ✅ is in this repository, 🔒 is not included.

<details>
<summary><b>Open the file tree</b> (67 lines)</summary>

<pre>
<b>3D Computer Vision/</b>
│
├── ✅ <a href="README.md">README.md</a>
│
├── <b>lectures/</b>  <i>7 summaries (PDF + md) + code</i>
│   ├── ✅ <a href="lectures/00-course-introduction.pdf">00-course-introduction</a>  (<a href="lectures/00-course-introduction.md">md</a>)
│   ├── ✅ <a href="lectures/02-affine-perspective-transformations-homogeneous-coordinates.ipynb">02-affine-perspective-transformations-homogeneous-coordinates.ipynb</a>
│   ├── ✅ <a href="lectures/03-ransac-line-fitting.pdf">03-ransac-line-fitting</a>  (<a href="lectures/03-ransac-line-fitting.md">md</a>)
│   ├── ✅ <a href="lectures/03-ransac-line-fitting-circle-and-sphere-fitting-normalization.ipynb">03-ransac-line-fitting-circle-and-sphere-fitting-normalization.ipynb</a>
│   ├── ✅ <a href="lectures/03-ransac-line-fitting-distance-plane-fitting.ipynb">03-ransac-line-fitting-distance-plane-fitting.ipynb</a>
│   ├── ✅ <a href="lectures/03-ransac-line-fitting-iterations-and-several-models.ipynb">03-ransac-line-fitting-iterations-and-several-models.ipynb</a>
│   ├── ✅ <a href="lectures/04-perspective-camera.pdf">04-perspective-camera</a>  (<a href="lectures/04-perspective-camera.md">md</a>)
│   ├── ✅ <a href="lectures/04-perspective-camera-pinhole-model.ipynb">04-perspective-camera-pinhole-model.ipynb</a>
│   ├── ✅ <a href="lectures/04-perspective-camera-projection-and-reprojection-error.ipynb">04-perspective-camera-projection-and-reprojection-error.ipynb</a>
│   ├── ✅ <a href="lectures/06-homography-dlt-estimation.ipynb">06-homography-dlt-estimation.ipynb</a>
│   ├── ✅ <a href="lectures/07-camera-calibration.pdf">07-camera-calibration</a>  (<a href="lectures/07-camera-calibration.md">md</a>)
│   ├── ✅ <a href="lectures/07-camera-calibration-rq-decomposition.ipynb">07-camera-calibration-rq-decomposition.ipynb</a>
│   ├── ✅ <a href="lectures/07-camera-calibration-zhang-distortion.ipynb">07-camera-calibration-zhang-distortion.ipynb</a>
│   ├── ✅ <a href="lectures/08-epipolar-geometry.pdf">08-epipolar-geometry</a>  (<a href="lectures/08-epipolar-geometry.md">md</a>)
│   ├── ✅ <a href="lectures/08-epipolar-geometry-feature-matching.ipynb">08-epipolar-geometry-feature-matching.ipynb</a>
│   ├── ✅ <a href="lectures/08-epipolar-geometry-fundamental-matrix.ipynb">08-epipolar-geometry-fundamental-matrix.ipynb</a>
│   ├── ✅ <a href="lectures/08-epipolar-geometry-stereo-vision.ipynb">08-epipolar-geometry-stereo-vision.ipynb</a>
│   ├── ✅ <a href="lectures/09-epipolar-geometry-ransac-triangulation-pose-midpoint-triangulation.ipynb">09-epipolar-geometry-ransac-triangulation-pose-midpoint-triangulation.ipynb</a>
│   ├── ✅ <a href="lectures/10-point-registration.pdf">10-point-registration</a>  (<a href="lectures/10-point-registration.md">md</a>)
│   ├── ✅ <a href="lectures/10-point-registration-merging-point-clouds.ipynb">10-point-registration-merging-point-clouds.ipynb</a>
│   ├── ✅ <a href="lectures/11-bundle-adjustment-tomasi-kanade.pdf">11-bundle-adjustment-tomasi-kanade</a>  (<a href="lectures/11-bundle-adjustment-tomasi-kanade.md">md</a>)
│   └── ✅ <a href="lectures/11-bundle-adjustment-tomasi-kanade-levenberg-marquardt.ipynb">11-bundle-adjustment-tomasi-kanade-levenberg-marquardt.ipynb</a>
│
├── <b>practices/</b>  <i>11 summaries (PDF + md) + notes and code</i>
│   ├── ✅ <a href="practices/01-stereo-disparity-block-matching.pdf">01-stereo-disparity-block-matching</a>  (<a href="practices/01-stereo-disparity-block-matching.md">md</a>)
│   ├── ✅ <a href="practices/02-affine-perspective-transformations.pdf">02-affine-perspective-transformations</a>  (<a href="practices/02-affine-perspective-transformations.md">md</a>)
│   ├── ✅ <a href="practices/02-affine-perspective-transformations-notes-and-quiz.pdf">02-affine-perspective-transformations-notes-and-quiz.pdf</a>
│   ├── ✅ <a href="practices/03-ransac-line-fitting.pdf">03-ransac-line-fitting</a>  (<a href="practices/03-ransac-line-fitting.md">md</a>)
│   ├── ✅ <a href="practices/03-ransac-line-fitting-deep-dive.pdf">03-ransac-line-fitting-deep-dive.pdf</a>
│   ├── ✅ <a href="practices/03-ransac-line-fitting-tasks-1-and-2-refined-and-explicit-line.ipynb">03-ransac-line-fitting-tasks-1-and-2-refined-and-explicit-line.ipynb</a>
│   ├── ✅ <a href="practices/04-perspective-camera.pdf">04-perspective-camera</a>  (<a href="practices/04-perspective-camera.md">md</a>)
│   ├── ✅ <a href="practices/04-perspective-camera-pinhole-study-guide.pdf">04-perspective-camera-pinhole-study-guide.pdf</a>
│   ├── ✅ <a href="practices/05-multi-model-ransac.pdf">05-multi-model-ransac</a>  (<a href="practices/05-multi-model-ransac.md">md</a>)
│   ├── ✅ <a href="practices/06-homography.pdf">06-homography</a>  (<a href="practices/06-homography.md">md</a>)
│   ├── ✅ <a href="practices/07-camera-calibration.pdf">07-camera-calibration</a>  (<a href="practices/07-camera-calibration.md">md</a>)
│   ├── ✅ <a href="practices/08-epipolar-geometry.pdf">08-epipolar-geometry</a>  (<a href="practices/08-epipolar-geometry.md">md</a>)
│   ├── ✅ <a href="practices/09-epipolar-geometry-ransac-triangulation.pdf">09-epipolar-geometry-ransac-triangulation</a>  (<a href="practices/09-epipolar-geometry-ransac-triangulation.md">md</a>)
│   ├── ✅ <a href="practices/10-point-registration.pdf">10-point-registration</a>  (<a href="practices/10-point-registration.md">md</a>)
│   ├── ✅ <a href="practices/11-bundle-adjustment-tomasi-kanade.pdf">11-bundle-adjustment-tomasi-kanade</a>  (<a href="practices/11-bundle-adjustment-tomasi-kanade.md">md</a>)
│   └── ✅ <a href="practices/python-environment">python-environment/</a>  <i>5 files</i>
│
├── <b>homework/</b>  <i>point cloud segmentation and 3D reconstruction from photos</i>
│   ├── ✅ <a href="homework/assignment-1-point-cloud-segmentation">assignment-1-point-cloud-segmentation/</a>  <i>6 files</i>
│   ├── ✅ <a href="homework/assignment-1-point-cloud-toolkit.ipynb">assignment-1-point-cloud-toolkit.ipynb</a>
│   ├── ✅ <a href="homework/assignment-2-3d-reconstruction">assignment-2-3d-reconstruction/</a>  <i>53 files</i>
│   └── ✅ <a href="homework/KNOWN-ISSUES.md">KNOWN-ISSUES.md</a>
│
├── <b>exams/</b>  <i>cheat sheets, solved oral topics and math notebooks</i>
│   ├── ✅ <a href="exams/math-foundation-notebooks">math-foundation-notebooks/</a>  <i>5 files</i>
│   ├── ✅ <a href="exams/oral-exam-cheat-sheet.pdf">oral-exam-cheat-sheet.pdf</a>
│   ├── ✅ <a href="exams/oral-exam-course-recap.pdf">oral-exam-course-recap.pdf</a>
│   ├── ✅ <a href="exams/oral-exam-skim-guide.pdf">oral-exam-skim-guide.pdf</a>
│   ├── ✅ <a href="exams/oral-exam-storyline.pdf">oral-exam-storyline.pdf</a>
│   ├── ✅ <a href="exams/oral-exam-talking-points.pdf">oral-exam-talking-points.pdf</a>
│   ├── ✅ <a href="exams/oral-exam-topic-connections.pdf">oral-exam-topic-connections.pdf</a>
│   ├── ✅ <a href="exams/oral-exam-topics-2026-fall.md">oral-exam-topics-2026-fall.md</a>
│   ├── ✅ <a href="exams/oral-sketches">oral-sketches/</a>  <i>21 files</i>
│   ├── ✅ <a href="exams/oral-solutions">oral-solutions/</a>  <i>17 files</i>
│   ├── ✅ <a href="exams/topic-cheat-sheets">topic-cheat-sheets/</a>  <i>16 files</i>
│   └── ✅ <a href="exams/topic-explanations">topic-explanations/</a>  <i>17 files</i>
│
└── 🔒 university/  <i>slides and sheets from the university, not included</i>
</pre>

</details>

---

## 🚀 Getting Started

```bash
pip install numpy opencv-python matplotlib notebook
cd "homework/assignment-2-3d-reconstruction"
jupyter notebook Reconstruction_cv.ipynb
```

---

## 📌 Notes

The point clouds (`.pcd` and `.ply`) of assignment 1 are too large and are not included, so the segmentation tool needs a `.pcd` file of your own. The photos of assignment 2 are included.

---

## 🔗 External Resources

| Resource | What it is good for |
|---|---|
| [Computer Vision: Algorithms and Applications](https://szeliski.org/Book/) | A free textbook that covers almost every topic of the course |
| [Multiple View Geometry](https://www.robots.ox.ac.uk/~vgg/hzbook/) | The page of the standard book on cameras and epipolar geometry |
| [First Principles of Computer Vision](https://fpcv.cs.columbia.edu/) | Short video lectures on calibration, stereo and structure from motion |
| [Structure from Motion](https://cmsc426.github.io/sfm/) | The whole way from photos to 3D points, step by step |
| [COLMAP Tutorial](https://colmap.github.io/tutorial.html) | A free program that does the same as assignment 2 for large photo sets |

---

## 📜 Disclaimer

This repository is for learning only. It is a student project, not an official page of ELTE, and not connected to it.

- Slides, exercise sheets, official solutions and exam papers belong to the university and their authors.
- There can be mistakes. Check important things with the official course material.
- Use this material to learn, not to submit it as homework.

---

## 🌟 Star This Repo

If these materials help you, please give this repository a ⭐. It costs one click and helps other students to find it.

Found a mistake? Open an issue, every correction is welcome.

---

<p align="center">
  Made with 📷 by <a href="https://github.com/ELUCKTRON">ELUCKTRON</a> for computer science students
</p>
