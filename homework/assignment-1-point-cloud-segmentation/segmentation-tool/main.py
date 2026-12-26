import sys
import time
import numpy as np
import cv2
from my_io import read_pcd, write_ply
from ransac import (ransac_plane, refine_plane, distance_point_plane,ransac_sphere, fit_sphere, distance_point_sphere)

UNLABELED = -1
SPHERE = -2
YELLOW = (255, 255, 0)
GREY = (128, 128, 128)


class Params:
    noise_factor = 3.0
    min_plane_ratio = 0.02
    max_planes = 20
    confidence = 0.99
    seed = 0


def estimate_threshold(P, rng, prm):
    # extent = || max - min ||
    extent = np.linalg.norm(P.max(axis=0) - P.min(axis=0))
    wide = 0.01 * extent
    plane, _ = ransac_plane(P, wide, rng, prm.confidence)
    inliers = distance_point_plane(plane, P) < wide
    plane = refine_plane(P[inliers])
    residual = distance_point_plane(plane, P[inliers])
    # sigma = 1.4826 * median(|r|)
    sigma = 1.4826 * np.median(residual)
    # threshold = 3 * sigma
    return prm.noise_factor * sigma


def extract_planes(P, labels, threshold, min_size, rng, prm):
    planes = []
    while len(planes) < prm.max_planes:
        free = np.where(labels == UNLABELED)[0]
        if len(free) < min_size:
            break
        plane, count = ransac_plane(P[free], threshold, rng, prm.confidence)
        if plane is None or count < min_size:
            break
        inliers = distance_point_plane(plane, P[free]) < threshold
        plane = refine_plane(P[free[inliers]])
        inliers = distance_point_plane(plane, P[free]) < threshold
        if np.count_nonzero(inliers) < min_size:
            break
        labels[free[inliers]] = len(planes)
        planes.append(plane)
        print(f"  plane {len(planes) - 1}: {np.count_nonzero(inliers)} points")
    return planes


def sphere_members(sphere, P, threshold):
    centre, radius = sphere
    close = distance_point_sphere(sphere, P) < threshold
    # ||p - c|| < r + threshold
    near_ball = np.linalg.norm(P - centre, axis=1) < radius + threshold
    return close & near_ball


def extract_sphere(P, labels, threshold, rng, prm):
    free = np.where(labels == UNLABELED)[0]
    if len(free) < 4:
        return None
    extent = np.linalg.norm(P[free].max(axis=0) - P[free].min(axis=0))
    r_min, r_max = 3 * threshold, extent / 4

    sphere, count = ransac_sphere(P[free], threshold, r_min, r_max, rng, prm.confidence)
    if sphere is None:
        return None

    for _ in range(10):
        centre, radius = sphere
        refined = fit_sphere(P[sphere_members(sphere, P, threshold)])
        if refined is None or not (r_min < refined[1] < r_max):
            break
        moved = np.linalg.norm(refined[0] - centre) + abs(refined[1] - radius)
        sphere = refined
        if moved < 0.01 * threshold:
            break

    labels[sphere_members(sphere, P, threshold)] = SPHERE
    print(f"  sphere: {np.count_nonzero(labels == SPHERE)} points, "
          f"centre = {np.round(sphere[0], 1)}, r = {sphere[1]:.1f}")
    return sphere


def drop_small_planes(labels, planes, min_size):
    kept = []
    new_labels = labels.copy()
    for k in range(len(planes)):
        members = labels == k
        if np.count_nonzero(members) >= min_size:
            new_labels[members] = len(kept)
            kept.append(planes[k])
        else:
            new_labels[members] = UNLABELED
    labels[:] = new_labels
    return kept


def plane_colors(k):
    hues = []
    h = 0
    while len(hues) < k:
        h = (h + 37) % 180
        if 15 <= h <= 50:
            continue
        hues.append(h)
    hsv = np.zeros((1, k, 3), np.uint8)
    hsv[0, :, 0] = hues
    hsv[0, :, 1] = 220
    hsv[0, :, 2] = 240
    return cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB)[0]


def colorize(labels, n_planes):
    colors = np.tile(np.array(GREY, np.uint8), (len(labels), 1))
    if n_planes > 0:
        palette = plane_colors(n_planes)
        for k in range(n_planes):
            colors[labels == k] = palette[k]
    colors[labels == SPHERE] = YELLOW
    return colors


def segments(points, prm=Params):
    rng = np.random.default_rng(prm.seed)
    labels = np.full(len(points), UNLABELED, dtype=int)
    threshold = estimate_threshold(points, rng, prm)
    min_size = max(int(prm.min_plane_ratio * len(points)), 50)
    print(f"threshold = {threshold:.2f} mm, min plane size = {min_size} points")

    print("planes:")
    planes = extract_planes(points, labels, threshold, min_size, rng, prm)

    print("sphere:")
    sphere = extract_sphere(points, labels, threshold, rng, prm)
    if sphere is None:
        print("  WARNING: no sphere found")

    planes = drop_small_planes(labels, planes, min_size)
    return labels, planes, sphere


def main(argv):
    if len(argv) != 3:
        print("Usage: python main.py <input.pcd> <output.ply>", file=sys.stderr)
        return 1
    in_path, out_path = argv[1], argv[2]
    t0 = time.time()

    try:
        points = read_pcd(in_path)
    except (OSError, ValueError) as e:
        print(f"Error reading '{in_path}': {e}", file=sys.stderr)
        return 1
    print(f"read {len(points)} points")

    labels, planes, sphere = segments(points)

    colors = colorize(labels, len(planes))

    try:
        write_ply(out_path, points, colors)
    except OSError as e:
        print(f"Error writing '{out_path}': {e}", file=sys.stderr)
        return 1

    print(f"done in {time.time() - t0:.1f} s: {len(planes)} planes, "
          f"sphere {'found' if sphere is not None else 'NOT found'} -> {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))