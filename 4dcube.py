import math
import pygame

pygame.init()
WIDTH, HEIGHT = 800, 800
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Tesserato 4D (Cubo 4D)")
clock = pygame.time.Clock()

# 16 vértices do tesserato 4D (todas as combinações de -1 e 1 em 4 dimensões)
vertices_4d = [
    [-1, -1, -1, -1], [1, -1, -1, -1], [1, 1, -1, -1], [-1, 1, -1, -1],
    [-1, -1, 1, -1], [1, -1, 1, -1], [1, 1, 1, -1], [-1, 1, 1, -1],
    [-1, -1, -1, 1], [1, -1, -1, 1], [1, 1, -1, 1], [-1, 1, -1, 1],
    [-1, -1, 1, 1], [1, -1, 1, 1], [1, 1, 1, 1], [-1, 1, 1, 1]
]

# Gera automaticamente as 32 arestas conectando vértices que distam exatamente 1 passo
edges = []
for i in range(len(vertices_4d)):
    for j in range(i + 1, len(vertices_4d)):
        diffs = sum(1 for a, b in zip(vertices_4d[i], vertices_4d[j]) if a != b)
        if diffs == 1:
            edges.append((i, j))

# Ângulos de rotação nos planos 4D
angle_xw = 0.0
angle_yw = 0.0
angle_zw = 0.0

def rotate_xw(x, y, z, w, angle):
    rad = math.radians(angle)
    cos_a, sin_a = math.cos(rad), math.sin(rad)
    return x * cos_a - w * sin_a, y, z, x * sin_a + w * cos_a

def rotate_yw(x, y, z, w, angle):
    rad = math.radians(angle)
    cos_a, sin_a = math.cos(rad), math.sin(rad)
    return x, y * cos_a - w * sin_a, z, y * sin_a + w * cos_a

def rotate_zw(x, y, z, w, angle):
    rad = math.radians(angle)
    cos_a, sin_a = math.cos(rad), math.sin(rad)
    return x, y, z * cos_a - w * sin_a, z * sin_a + w * cos_a

running = True
while running:
    screen.fill((10, 10, 10))

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # Incrementa os ângulos para animar a rotação
    angle_xw += 1.5
    angle_yw += 1.0
    angle_zw += 0.7

    # Mostra os angulos globais do quadro no terminal
    print(f"\n--- Quadro --- (Ângulos: XW={angle_xw:.1f}°, YW={angle_yw:.1f}°, ZW={angle_zw:.1f}°)")

    projected_points = []
    for vertex in vertices_4d:
        # 1. Aplica as rotações no espaço 4D
        x, y, z, w = rotate_xw(*vertex, angle_xw)
        x, y, z, w = rotate_yw(x, y, z, w, angle_yw)
        x, y, z, w = rotate_zw(x, y, z, w, angle_zw)

        # 2. Projeção 4D -> 3D (usando a coordenada W para profundidade extra)
        w_distance = 3.0
        w_factor = 1 / (w_distance - w)
        x3d = x * w_factor
        y3d = y * w_factor
        z3d = z * w_factor

        # 3. Projeção 3D -> 2D (a mesma lógica do seu cubo 3D)
        distance = 2.0
        z3d += distance
        fov = 600
        px = int(x3d * fov / z3d + WIDTH / 2)
        py = int(y3d * fov / z3d + HEIGHT / 2)
        projected_points.append((px, py))

        # imprime apena o calculo do vertice 0 para acompanhar a transformacao em tempo real
        print(f"  [Vértice 0] 4D->({x:.2f}, {y:.2f}, {z:.2f}, {w:.2f}) | 3D->({x3d:.2f}, {y3d:.2f}, {z3d:.2f}) | Tela->({px}, {py})")

    # Desenha as 32 arestas na tela
    for edge in edges:
        p1 = projected_points[edge[0]]
        p2 = projected_points[edge[1]]
        pygame.draw.line(screen, (80, 255, 255), p1, p2, 2)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
