import math
import pygame

pygame.init()
WIDTH, HEIGHT = 600, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Cubo 3D ASCII em Janela Separada")
clock = pygame.time.Clock()

font = pygame.font.SysFont("Courier", 10, bold=True)

vertices = [
    [-1, -1, -1],
    [1, -1, -1],
    [1, 1, -1],
    [-1, 1, -1],
    [-1, -1, 1],
    [1, -1, 1],
    [1, 1, 1],
    [-1, 1, 1],
]

edges = [
    (0, 1),
    (1, 2),
    (2, 3),
    (3, 0),  # Face traseira
    (4, 5),
    (5, 6),
    (6, 7),
    (7, 4),  # Face dianteira
    (0, 4),
    (1, 5),
    (2, 6),
    (3, 7),  # Conexões entre as faces
]

angle_x = 0
angle_y = 0

def rotate_x(x, y, z, angle):
    red = math.radians(angle)
    cos_a, sin_a = math.cos(red), math.sin(red)
    return x, y * cos_a - z * sin_a, y * sin_a + z * cos_a

def rotate_y(x, y, z, angle):
    rad = math.radians(angle)
    cos_a, sin_a = math.cos(rad), math.sin(rad)
    return x * cos_a + z * sin_a, y, -x * sin_a + z * cos_a

running = True
while running:
    screen.fill((10, 10, 10))

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    angle_x += 1.5
    angle_y += 2.0

    print(f"\n Quadro (Angulo: X={angle_x:.1f}°, Y={angle_y:.1f}°")

    projected_points = []
    for i, vertex in enumerate(vertices):
        x, y, z = rotate_y(*vertex, angle_y)
        x, y, z = rotate_x(x, y, z, angle_x)

        distance = 3.5
        z_trans = z + distance
        fov = 450
        px = int(x * fov / z_trans + WIDTH / 2)
        py = int(y * fov / z_trans + HEIGHT / 2)
        projected_points.append((px, py))

        # mostra o calculo de cada vertice no terminal (coloque # na frende para desativar)
        print(f"Vértice {i}: Rotação=({x:.2f}, {y:.2f}, {z_trans:.2f}) -> Pixel=({px}, {py})")

    """
    projected_points = []
    for vertex in vertices:
        x, y, z = rotate_x(*vertex, angle_x)
        x, y, z = rotate_y(x, y, z, angle_y)


        distance = 3.5
        z += distance
        fov = 450
        px = int(x * fov / z + WIDTH / 2)
        py = int(y * fov / z + HEIGHT / 2)
        projected_points.append((px, py))
    """

    for edge in edges:
        p1 = projected_points[edge[0]]
        p2 = projected_points[edge[1]]

        steps = max(abs(p2[0] - p1[0]), abs(p2[1] - p1[1]))
        if steps == 0:
            continue
        for i in range(steps + 1):
            t = i / steps
            x = int(p1[0] + (p2[0] - p1[0]) * t)
            y = int(p1[1] + (p2[1] - p1[1]) * t)

            if 0 <= x < WIDTH and 0 <= y < HEIGHT:
                char_surfice = font.render("#", True, (255, 255, 255))
                screen.blit(char_surfice, (x, y))

    pygame.display.flip()
    clock.tick(60)

pygame.quit
