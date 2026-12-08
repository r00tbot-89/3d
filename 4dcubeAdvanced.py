import math
import pygame

pygame.init()
WIDTH, HEIGHT = 800, 800
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Tesserato 4D Ultra - Motor Gráfico Avançado")
clock = pygame.time.Clock()

# 16 vértices do tesserato 4D (-1 a 1)
vertices_4d = [
    [-1, -1, -1, -1], [1, -1, -1, -1], [1, 1, -1, -1], [-1, 1, -1, -1],
    [-1, -1, 1, -1], [1, -1, 1, -1], [1, 1, 1, -1], [-1, 1, 1, -1],
    [-1, -1, -1, 1], [1, -1, -1, 1], [1, 1, -1, 1], [-1, 1, -1, 1],
    [-1, -1, 1, 1], [1, -1, 1, 1], [1, 1, 1, 1], [-1, 1, 1, 1]
]

# Geração automática das 32 arestas
edges = []
for i in range(len(vertices_4d)):
    for j in range(i + 1, len(vertices_4d)):
        if sum(1 for a, b in zip(vertices_4d[i], vertices_4d[j]) if a != b) == 1:
            edges.append((i, j))

# Geração automática das 24 faces quadradas do tesserato
faces = []
for i in range(len(vertices_4d)):
    for j in range(i + 1, len(vertices_4d)):
        if sum(1 for a, b in zip(vertices_4d[i], vertices_4d[j]) if a != b) == 2:
            # Verifica se formam um quadrado partilhando outro eixo
            for k in range(j + 1, len(vertices_4d)):
                if sum(1 for a, b in zip(vertices_4d[j], vertices_4d[k]) if a != b) == 1 and \
                   sum(1 for a, b in zip(vertices_4d[i], vertices_4d[k]) if a != b) == 1:
                    # Encontra o 4º vértice para fechar o quadrado
                    for l in range(k + 1, len(vertices_4d)):
                        if set([i, j, k, l]) not in [set(f) for f in faces]:
                            # Condição geométrica simples para fechar o quadrado 4D
                            v1, v2, v3, v4 = vertices_4d[i], vertices_4d[j], vertices_4d[k], vertices_4d[l]
                            # Se a soma das diferenças estruturais fechar o ciclo
                            diffs = [sum(abs(a-b) for a, b in zip(vertices_4d[i], vertices_4d[l])) == 2,
                                     sum(abs(a-b) for a, b in zip(vertices_4d[j], vertices_4d[l])) == 2]
                            if all(diffs):
                                faces.append((i, j, l, k))

# Ângulos para os 6 planos de rotação 4D
angles = {
    'xy': 0.0, 'xz': 0.0, 'xw': 0.0,
    'yz': 0.0, 'yw': 0.0, 'zw': 0.0
}

def rotate_xy(x, y, z, w, a):
    c, s = math.cos(a), math.sin(a)
    return x * c - y * s, x * s + y * c, z, w

def rotate_xz(x, y, z, w, a):
    c, s = math.cos(a), math.sin(a)
    return x * c - z * s, y, x * s + z * c, w

def rotate_xw(x, y, z, w, a):
    c, s = math.cos(a), math.sin(a)
    return x * c - w * s, y, z, x * s + w * c

def rotate_yz(x, y, z, w, a):
    c, s = math.cos(a), math.sin(a)
    return x, y * c - z * s, y * s + z * c, w

def rotate_yw(x, y, z, w, a):
    c, s = math.cos(a), math.sin(a)
    return x, y * c - w * s, z, y * s + w * c

def rotate_zw(x, y, z, w, a):
    c, s = math.cos(a), math.sin(a)
    return x, y, z * c - w * s, z * s + w * c

running = True
while running:
    screen.fill((8, 8, 12))

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # Incremento complexo de rotações em múltiplos planos simultâneos
    angles['xw'] += 0.015
    angles['yw'] += 0.010
    angles['zw'] += 0.008
    angles['xz'] += 0.005
    angles['xy'] += 0.003

    print(f"\n[TELEMETRIA 4D] XW:{angles['xw']:.2f} | YW:{angles['yw']:.2f} | ZW:{angles['zw']:.2f}")

    projected_points = []
    vertex_depths = []

    for i, vertex in enumerate(vertices_4d):
        x, y, z, w = vertex
        
        # Aplicação sequencial das matrizes de rotação em 4D
        x, y, z, w = rotate_xy(x, y, z, w, angles['xy'])
        x, y, z, w = rotate_xz(x, y, z, w, angles['xz'])
        x, y, z, w = rotate_xw(x, y, z, w, angles['xw'])
        x, y, z, w = rotate_yz(x, y, z, w, angles['yz'])
        x, y, z, w = rotate_yw(x, y, z, w, angles['yw'])
        x, y, z, w = rotate_zw(x, y, z, w, angles['zw'])

        # Projeção Perspectiva 4D -> 3D (Hiper-espaço)
        # Coordenada W afeta a escala tridimensional percebida
        w_distance = 3.2
        w_factor = 1.0 / (w_distance - w)
        x3d, y3d, z3d = x * w_factor, y * w_factor, z * w_factor

        # Projeção 3D -> 2D (Tela)
        distance = 2.5
        z3d_final = z3d + distance
        fov = 800
        px = int(x3d * fov / z3d_final + WIDTH / 2)
        py = int(y3d * fov / z3d_final + HEIGHT / 2)

        projected_points.append((px, py))
        vertex_depths.append(z3d_final + w)

        if i == 0:
            print(f"  > Vértice 0 (4D): [{x:.2f}, {y:.2f}, {z:.2f}, {w:.2f}] -> Tela: ({px}, {py})")

    # Renderização estrutural de arestas com base na profundidade acumulada
    for edge in edges:
        p1 = projected_points[edge[0]]
        p2 = projected_points[edge[1]]
        
        # Profundidade média da aresta para efeito visual de brilho/atenuação
        avg_depth = (vertex_depths[edge[0]] + vertex_depths[edge[1]]) / 2
        color_intensity = max(40, min(255, int(255 / (avg_depth * 0.5))))
        
        pygame.draw.line(screen, (color_intensity // 2, color_intensity, 255), p1, p2, 1)

    # Renderização de vértices com pontos de destaque luminescentes
    for i, pt in enumerate(projected_points):
        pygame.draw.circle(screen, (255, 255, 255), pt, 3)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
