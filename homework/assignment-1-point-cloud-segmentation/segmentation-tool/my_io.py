import numpy as np

def read_pcd(path):
    with open(path, "r") as f:
        header = {}
        for line in f:
            line = line.strip()
            if line == "" or line.startswith("#"):
                continue
            params = line.split()
            key = params[0]
            header[key] = params[1:]
            if key == "DATA":
                break

        if "FIELDS" not in header or "DATA" not in header:
            raise ValueError("invalid PCD header")
        if header["DATA"][0] != "ascii":
            raise ValueError(f"only ascii PCD is supported, got '{header['DATA'][0]}'")

        fields = header["FIELDS"]
        if not all(name in fields for name in ("x", "y", "z")):
            raise ValueError("PCD has no x, y, z fields")
        ix, iy, iz = fields.index("x"), fields.index("y"), fields.index("z")

        rows = []
        for line in f:
            params = line.split()
            if len(params) < len(fields):
                continue
            rows.append((float(params[ix]), float(params[iy]), float(params[iz])))

    points = np.array(rows, dtype=np.float64)
    if len(points) == 0:
        raise ValueError("PCD contains no points")

    valid = np.isfinite(points).all(axis=1) & np.any(points != 0, axis=1)
    return points[valid]

def write_ply(path, points, colors):
    points = np.asarray(points, dtype=np.float64)
    colors = np.asarray(colors, dtype=np.uint8)
    if len(points) != len(colors):
        raise ValueError("points and colors must have the same length")

    with open(path, "w") as f:
        f.write("ply\n")
        f.write("format ascii 1.0\n")
        f.write(f"element vertex {len(points)}\n")
        f.write("property float x\n")
        f.write("property float y\n")
        f.write("property float z\n")
        f.write("property uchar red\n")
        f.write("property uchar green\n")
        f.write("property uchar blue\n")
        f.write("end_header\n")
        for (x, y, z), (r, g, b) in zip(points, colors):
            f.write(f"{x:.4f} {y:.4f} {z:.4f} {r} {g} {b}\n")