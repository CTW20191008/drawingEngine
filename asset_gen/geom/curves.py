def _catmull(p0, p1, p2, p3, t):
    """Uniform Catmull-Rom point at t in [0, 1] between p1 and p2."""
    t2 = t * t
    t3 = t2 * t

    def axis(i):
        return 0.5 * (
            (2 * p1[i])
            + (-p0[i] + p2[i]) * t
            + (2 * p0[i] - 5 * p1[i] + 4 * p2[i] - p3[i]) * t2
            + (-p0[i] + 3 * p1[i] - 3 * p2[i] + p3[i]) * t3
        )

    return (axis(0), axis(1))


def smooth_open(points, samples_per_seg=8):
    """Open Catmull-Rom curve through normalized control points.

    Endpoints are kept. Interior segments use the neighboring controls,
    and the first and last segments repeat the endpoint as the missing
    neighbor (same scheme as the fruit spine smoother).
    """
    pts = list(points)
    if len(pts) < 2:
        return pts
    if samples_per_seg < 1:
        return pts
    out = []
    n = len(pts)
    for i in range(n - 1):
        p0 = pts[i - 1] if i > 0 else pts[i]
        p1 = pts[i]
        p2 = pts[i + 1]
        p3 = pts[i + 2] if i + 2 < n else pts[i + 1]
        for j in range(samples_per_seg):
            t = j / samples_per_seg
            out.append(_catmull(p0, p1, p2, p3, t))
    out.append(pts[-1])
    return out


def smooth_closed(points, samples_per_seg=8):
    """Closed Catmull-Rom loop. Used by filled polygons."""
    pts = list(points)
    n = len(pts)
    if n < 3 or samples_per_seg < 1:
        return pts
    out = []
    for i in range(n):
        p0 = pts[(i - 1) % n]
        p1 = pts[i]
        p2 = pts[(i + 1) % n]
        p3 = pts[(i + 2) % n]
        for j in range(samples_per_seg):
            t = j / samples_per_seg
            out.append(_catmull(p0, p1, p2, p3, t))
    return out
