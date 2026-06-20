import pygame
import math
from constants import *


def pacman_points(center, num_points, cutout_angle, cutout_size, radius):
    cx, cy = center
    points = [center]  # begin at center

    # Arc runs from one edge of the mouth, the long way around, to the other edge
    start = cutout_angle + cutout_size / 2
    end   = cutout_angle - cutout_size / 2 + 360

    for i in range(num_points + 1):
        a = math.radians(start + (end - start) * i / num_points)
        points.append((cx + radius * math.cos(a),
                       cy + radius * math.sin(a)))

    points.append(center)  # end at center
    return points


def project_polygon(axis, polygon):
    dots = []

    for point in polygon:
        projection = (
            point[0] * axis[0] +
            point[1] * axis[1]
        )
        dots.append(projection)

    return min(dots), max(dots)


def polygon_rect_collision(polygon, rect):
    # Cheap broad-phase check first
    if not rect.colliderect(pygame.Rect(
        min(x for x, y in polygon),
        min(y for x, y in polygon),
        max(x for x, y in polygon) - min(x for x, y in polygon),
        max(y for x, y in polygon) - min(y for x, y in polygon)
    )):
        return False

    # Rectangle corners
    rect_points = [
        (rect.left, rect.top),
        (rect.right, rect.top),
        (rect.right, rect.bottom),
        (rect.left, rect.bottom)
    ]

    # Check all edges from both shapes
    polygons = [polygon, rect_points]

    for shape in polygons:
        for i in range(len(shape)):
            p1 = shape[i]
            p2 = shape[(i + 1) % len(shape)]

            # Edge vector
            edge = (
                p2[0] - p1[0],
                p2[1] - p1[1]
            )

            # Perpendicular axis
            axis = (
                -edge[1],
                edge[0]
            )

            # Project polygon onto axis
            min_a, max_a = project_polygon(axis, polygon)
            min_b, max_b = project_polygon(axis, rect_points)

            # If projections don't overlap, no collision
            if max_a < min_b or max_b < min_a:
                return False

    return True


def angle_diff(a, b):
    """returns the smallest difference a - b in [-pi, pi]"""
    return (a - b + math.pi) % (2 * math.pi) - math.pi


def circle_rect_collision(circle_pos, radius, rect: pygame.Rect):
    cx, cy = circle_pos

    # Find closest point on the rectangle to the circle center
    closest_x = max(rect.left, min(cx, rect.right))
    closest_y = max(rect.top, min(cy, rect.bottom))

    # Distance from circle center to that point
    dx = cx - closest_x
    dy = cy - closest_y

    return (dx * dx + dy * dy) <= radius * radius
