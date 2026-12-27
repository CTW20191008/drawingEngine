CAMERA = "elevated_three_quarter"


def project_ground(x, y, size):
    near = 0.34 + 0.66 * y
    px = size * (0.50 + (x - 0.50) * near)
    py = size * (0.30 + 0.64 * y)
    return (px, py)


def cam_point(x, z, h=0.0):
    if CAMERA != "elevated_three_quarter":
        raise RuntimeError(CAMERA)
    sx = x + (z - 0.50) * 0.82
    sy = 0.60 + (z - 0.50) * 0.46 - h * 1.02
    return (sx, sy)
