import math
import numpy as np


def fit_plane_three_points(p1, p2, p3):
    # n = (p2 - p1) x (p3 - p1)
    n = np.cross(p2 - p1, p3 - p1)
    # ||n||
    norm = np.linalg.norm(n)
    if norm < 1e-8:
        return None
    # n = n / ||n||
    unit_n = n / norm
    # d = -n^T p1
    d = -np.dot(unit_n.T, p1)
    # plane: n^T p + d = 0
    return unit_n, d


def distance_point_plane(plane, P):
    n, d = plane
    # distance = |n^T p + d|   (||n|| = 1)
    distance = np.abs((n @ P.T) + d)
    return distance


def iteration_number(confidence, sample_size, inliers, N):
    if inliers == 0:
        return float("inf")
    # w = inliers / N
    w = inliers / float(N)
    # log(1 - w^m)
    bottom = math.log(1.0 - (w ** sample_size))
    if bottom == 0:
        return float("inf")
    # k = ceil( log(1 - p) / log(1 - w^m) )
    return math.ceil(math.log(1.0 - confidence) / bottom)


def ransac_plane(P, threshold, rng, confidence=0.99, max_iterations=2000):
    N = len(P)
    best_count, best_plane = 0, None
    it = 0
    while it < max_iterations:
        it += 1
        i1, i2, i3 = rng.choice(N, 3, replace=False)
        plane = fit_plane_three_points(P[i1], P[i2], P[i3])
        if plane is None:
            continue
        # inliers: distance < threshold
        count = np.count_nonzero(distance_point_plane(plane, P) < threshold)
        if count > best_count:
            best_count, best_plane = count, plane
            max_iterations = min(max_iterations, iteration_number(confidence, 3, best_count, N))
    return best_plane, best_count


def smallest_eigenvector(M):
    eig_val, eig_vec = np.linalg.eig(M)
    eig_val, eig_vec = eig_val.real, eig_vec.real
    # h = eigenvector with min eigenvalue  (columns of eig_vec are the eigenvectors)
    return eig_vec[:, np.argmin(eig_val)]


def refine_plane(P):
    centroid = P.mean(axis=0)
    X = P - centroid
    n = smallest_eigenvector(X.T @ X)
    n = n / np.linalg.norm(n)
    # d = -n^T c
    d = -np.dot(n, centroid)
    return n, d


def normalization(P):
    mean = P.mean(axis=0)
    # avg = mean || p - m ||
    avg = np.mean(np.linalg.norm(P - mean, axis=1))
    # s = sqrt(3) / avg
    scale = math.sqrt(3) / avg if avg > 1e-12 else 1.0
    return mean, scale


def fit_sphere(P):
    mean, scale = normalization(P)
    # q = s (p - m)
    Q = (P - mean) * scale
    # row: [x^2 + y^2 + z^2, x, y, z, 1]
    A = np.column_stack([np.sum(Q ** 2, axis=1), Q[:, 0], Q[:, 1], Q[:, 2], np.ones(len(Q))])
    # A h = 0, ||h|| = 1  ->  h = eigenvector of A^T A with smallest eigenvalue
    a, b, c, e, f = smallest_eigenvector(A.T @ A)
    if abs(a) < 1e-12:
        return None
    # centre = -(b, c, e) / (2a)
    centre_q = -np.array([b, c, e]) / (2 * a)
    # r^2 = ||centre||^2 - f / a
    r2 = np.dot(centre_q, centre_q) - f / a
    if r2 <= 0:
        return None
    # centre = centre_q / s + m,   r = r_q / s
    return centre_q / scale + mean, math.sqrt(r2) / scale


def distance_point_sphere(sphere, P):
    centre, radius = sphere
    # distance = | ||p - c|| - r |
    return np.abs(np.linalg.norm(P - centre, axis=1) - radius)


def ransac_sphere(P, threshold, r_min, r_max, rng, confidence=0.99, max_iterations=20000):
    N = len(P)
    best_count, best_sphere = 0, None
    it = 0
    while it < max_iterations:
        it += 1
        sample = rng.choice(N, 4, replace=False)
        sphere = fit_sphere(P[sample])
        if sphere is None or not (r_min < sphere[1] < r_max):
            continue
        # inliers: distance < threshold
        count = np.count_nonzero(distance_point_sphere(sphere, P) < threshold)
        if count > best_count:
            best_count, best_sphere = count, sphere
            max_iterations = min(max_iterations, iteration_number(confidence, 4, best_count, N))
    return best_sphere, best_count