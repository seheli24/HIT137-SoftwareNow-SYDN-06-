#!/usr/bin/env python3
import math
import turtle

# ---------- geometry helpers ----------
def rot(vx, vy, angle_rad):
    ca, sa = math.cos(angle_rad), math.sin(angle_rad)
    return (vx*ca - vy*sa, vx*sa + vy*ca)

def dist2(p, q):
    return (p[0]-q[0])**2 + (p[1]-q[1])**2

# ---------- inward Koch segment (center-aware) ----------
def koch_inward_points(p0, p1, depth, center):
    """
    Replace middle third with two sides of an equilateral triangle whose apex
    is chosen to be CLOSER to 'center' (global polygon center).
    Returns a list of points for this segment (including endpoints).
    """
    x0, y0 = p0; x1, y1 = p1
    if depth == 0:
        return [p0, p1]

    dx = (x1 - x0) / 3.0
    dy = (y1 - y0) / 3.0
    A = (x0, y0)
    B = (x0 + dx, y0 + dy)
    C = (x0 + 2*dx, y0 + 2*dy)
    D = (x1, y1)

    # Vector along middle third
    vx, vy = (C[0] - B[0], C[1] - B[1])

    # Two equilateral apex candidates (+60 and -60)
    rxp, ryp = rot(vx, vy, +math.pi/3)
    rxm, rym = rot(vx, vy, -math.pi/3)
    E_plus  = (B[0] + rxp, B[1] + ryp)
    E_minus = (B[0] + rxm, B[1] + rym)

    # Pick the one that is closer to the polygon center (i.e., points inward)
    E = E_plus if dist2(E_plus, center) < dist2(E_minus, center) else E_minus

    # Recurse on the four new segments
    p1s = koch_inward_points(A, B, depth-1, center)
    p2s = koch_inward_points(B, E, depth-1, center)
    p3s = koch_inward_points(E, C, depth-1, center)
    p4s = koch_inward_points(C, D, depth-1, center)
    return p1s[:-1] + p2s[:-1] + p3s[:-1] + p4s

def regular_polygon(center, radius, n_sides, start_angle=0.0):
    cx, cy = center
    return [
        (cx + radius * math.cos(start_angle + 2*math.pi*k/n_sides),
         cy + radius * math.sin(start_angle + 2*math.pi*k/n_sides))
        for k in range(n_sides)
    ]

def build_path(n_sides, side_len, depth):
    # Radius from side length: R = s / (2*sin(pi/n))
    R = side_len / (2.0 * math.sin(math.pi / n_sides))
    # start_angle = pi/n aligns a square with horizontal/vertical edges
    poly = regular_polygon((0.0, 0.0), R, n_sides, start_angle=math.pi/n_sides)
    center = (0.0, 0.0)

    pts = []
    for i in range(n_sides):
        seg = koch_inward_points(poly[i], poly[(i+1) % n_sides], depth, center)
        pts += seg[:-1] if i > 0 else seg
    pts.append(pts[0])  # close
    return pts

def draw_autoscaled(points, margin_ratio=0.06):
    xs = [p[0] for p in points]; ys = [p[1] for p in points]
    minx, maxx = min(xs), max(xs); miny, maxy = min(ys), max(ys)
    dx, dy = maxx - minx, maxy - miny
    mx = dx * margin_ratio if dx else 1.0
    my = dy * margin_ratio if dy else 1.0

    screen = turtle.Screen()
    screen.title("Recursive Inward Indentation Pattern")
    screen.setworldcoordinates(minx - mx, miny - my, maxx + mx, maxy + my)

    t = turtle.Turtle(visible=False)
    t.speed(0)
    turtle.tracer(0, 0)
    t.penup(); t.goto(points[0]); t.pendown()
    for p in points[1:]:
        t.goto(p)
    turtle.update()
    screen.exitonclick()

def main():
    # Inputs
    while True:
        try:
            n = int(input("Enter the number of sides (>=3): ").strip())
            if n < 3: raise ValueError
            break
        except Exception:
            print("Please enter an integer >= 3.")
    while True:
        try:
            s = float(input("Enter the side length (px): ").strip())
            if s <= 0: raise ValueError
            break
        except Exception:
            print("Please enter a positive number.")
    while True:
        try:
            d = int(input("Enter the recursion depth (>=0): ").strip())
            if d < 0: raise ValueError
            break
        except Exception:
            print("Please enter an integer >= 0.")

    pts = build_path(n, s, d)
    draw_autoscaled(pts)

if __name__ == "__main__":
    main()
