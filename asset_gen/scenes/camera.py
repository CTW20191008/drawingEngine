CAMERA = "elevated_three_quarter"


def project_ground(x, y, size):
    near = 0.34 + 0.66 * y
    px = size * (0.50 + (x - 0.50) * near)
    py = size * (0.30 + 0.64 * y)
    return (px, py)
