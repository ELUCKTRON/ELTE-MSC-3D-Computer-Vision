# Topic 17: 3D reconstruction with laser scanning, depth cameras and LiDAR

The other exam sheets do not cover this topic. This sheet uses standard textbook knowledge, not the course slides. Where the lecture uses a different notation, use that one.

## Say this first (1 minute)
Passive stereo has to find matches, so it fails on surfaces with no texture. Active sensors send out their own light, so they measure depth directly. There are two principles:
1. **Triangulation**: laser line scanners, structured light, active stereo. This is the same geometry as stereo (topic 11), but one of the two "cameras" is a light source.
2. **Time of flight**: ToF depth cameras and LiDAR. Distance comes from how long the light takes to return: d = c·t / 2.

Both kinds give a metric point cloud. The rest of the course then applies: fit planes and spheres with RANSAC (topics 1-3), merge scans by registration (topic 14), and refine everything with optimization (topics 15-16).

## 1. Laser line scanner (sheet of light)
- A laser projects a **plane** of light. The camera sees it as a bright curve on the object.
- Every lit pixel u defines a viewing ray X = λ·K⁻¹u. Intersect that ray with the laser plane nᵀX + d = 0:

  λ = −d / (nᵀ K⁻¹ u),  X = λ K⁻¹ u

- **Calibration**: get K from a chessboard (topic 6). Get the laser plane by fitting a plane to 3D laser points measured on a known board in several poses (topic 1, robust version topic 2).
- To scan the whole object, move the object (for example on a turntable) or sweep the laser. Then merge the partial scans by registration (topic 14).
- Accuracy drops as the depth Z grows: the error is about Z²/(f·b), the same law as stereo. A point is lost when the laser reaches it but the camera cannot see it (occlusion).

## 2. Structured light
- The projector works as an **inverse camera**: it is calibrated like a camera, and the setup becomes stereo with the projector as the second camera.
- Codes: **Gray code** stripe patterns use log₂N images to label N projector columns. **Phase shifting** with sinusoidal patterns gives sub-pixel accuracy.
- Each camera pixel gets a projector column, which defines a plane of light. Then use ray-plane intersection, as in section 1.
- **Kinect v1**: a fixed infrared speckle pattern and an infrared camera. Correlating the image with a stored reference pattern gives the disparity d, and then Z = f·b / d.
- **Active stereo** (for example Intel RealSense): two infrared cameras plus a projector that adds texture, then normal stereo matching.

## 3. Time-of-flight (ToF) depth cameras
- **Pulsed**: d = c·Δt / 2.
- **Continuous wave**: the light is modulated at frequency f_mod and the sensor measures the phase shift Δφ:

  d = c·Δφ / (4π·f_mod),  unambiguous range = c / (2·f_mod)

- You get a depth image Z(u,v). **Back-project** it with the intrinsics: X = Z·K⁻¹[u, v, 1]ᵀ. The result is an organized point cloud with one point per pixel. Kinect v2 works this way.
- Problems: multipath interference, "flying pixels" at depth edges, low resolution, sunlight, and dark or shiny surfaces.

## 4. LiDAR
- A pulsed ToF laser with several beams (16-128 channels) on a spinning head, or a solid-state scanner. It measures range r, azimuth θ and elevation φ, and converts them to Cartesian coordinates:

  x = r·cosφ·cosθ,  y = r·cosφ·sinθ,  z = r·sinφ

- Typical numbers: 360° field of view, 10-20 Hz, range above 100 m, accuracy of a few cm. The data are sparse vertically and have no colour.
- **Processing pipeline**, which is exactly Assignment 1:
  1. Remove the ground: RANSAC plane fit (topic 2).
  2. Find more planes with sequential RANSAC (topic 3).
  3. Detect objects, for example a **sphere** fitted with 4 points (Assignment 1).
- **Merging frames / LiDAR odometry**: ICP. Alternate two steps: (a) take the nearest neighbours as correspondences, (b) compute the closed-form rigid or similarity registration by SVD (topic 14). Repeat until it converges. ICP needs a good initial guess, because it only converges locally.
- **Camera-LiDAR calibration**: find the same target in both sensors. For example, take a sphere's centre in the LiDAR data (sphere fit) and in the image (an ellipse that you back-project). Solve for R and t by 3D-3D registration or PnP. Then colour each LiDAR point by projecting it into the camera: u ~ K(RX + t). The ELTE geometric vision group has published camera-LiDAR calibration with spherical targets, which is probably why Assignment 1 asks for a sphere and planes.

## 5. Comparison

| | Laser line | Structured light | ToF camera | LiDAR | Passive stereo |
|---|---|---|---|---|---|
| Principle | triangulation | triangulation | phase/time | time | triangulation |
| Range | < 1-2 m | < 3-5 m | < 5-10 m | 100 m+ | depends on baseline |
| Density | one profile per frame | dense | dense, low resolution | sparse | dense when textured |
| Sunlight | sensitive | very sensitive | sensitive | robust | fine |
| Texture needed | no | no | no | no | **yes** |

## 6. Bridges to other topics
- **T11 triangulation**: ray-plane and ray-ray intersection are the same math. "A laser scanner is a stereo system where one camera is replaced by a light plane."
- **T1-T3**: plane and sphere fitting, RANSAC and sequential RANSAC on LiDAR clouds, as in Assignment 1.
- **T14**: registering several scans, and ICP built on the SVD registration.
- **T6**: the camera has to be calibrated (K and distortion) before ray-plane intersection works.
- **T15-T16**: refining laser-plane, camera and LiDAR extrinsics jointly by minimizing a geometric error.

## 7. Likely questions
- *Why use active sensors?* They need no texture and no correspondence search, and they give metric depth directly.
- *How do you get a 3D point from a laser scanner?* Intersect the pixel's viewing ray with the calibrated laser plane (give the formula above).
- *How do you calibrate the laser plane?* Measure laser points on a known plane in several poses, then fit a plane to them with least squares or RANSAC.
- *ToF vs structured light?* ToF measures time or phase and needs no baseline. Structured light triangulates, so it needs a baseline, and its accuracy falls with Z².
- *How do you turn a depth image into a point cloud?* X = Z·K⁻¹[u, v, 1]ᵀ.
- *How do you merge LiDAR scans?* With ICP, which uses nearest neighbours plus the SVD registration and needs a good initial guess.
