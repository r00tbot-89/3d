import math
import pygame


class Vector4:
    """Representa um vetor no espaço 4D e suas transformações matemáticas."""

    def __init__(self, x: float, y: float, z: float, w: float):
        self.x = x
        self.y = y
        self.z = z
        self.w = w

    def rotate(self, plane: str, angle_deg: float) -> "Vector4":
        """Aplica rotação em um dos 6 planos fundamentais do espaço 4D."""
        rad = math.radians(angle_deg)
        c, s = math.cos(rad), math.sin(rad)
        x, y, z, w = self.x, self.y, self.z, self.w

        # Planos clássicos (3D)
        if plane == "XY":
            return Vector4(x * c - y * s, x * s + y * c, z, w)
        elif plane == "XZ":
            return Vector4(x * c - z * s, y, x * s + z * c, w)
        elif plane == "YZ":
            return Vector4(x, y * c - z * s, y * s + z * c, w)
        # Planos hiperdimensionais (envolvem W)
        elif plane == "XW":
            return Vector4(x * c - w * s, y, z, x * s + w * c)
        elif plane == "YW":
            return Vector4(x, y * c - w * s, z, y * s + w * c)
        elif plane == "ZW":
            return Vector4(x, y, z * c - w * s, z * s + w * c)
        return Vector4(x, y, z, w)

    def project_to_3d(self, w_distance: float = 3.2) -> tuple[float, float, float]:
        """Projeção perspectiva de 4D para 3D usando a distância no eixo W."""
        w_factor = 1.0 / (w_distance - self.w)
        return (self.x * w_factor, self.y * w_factor, self.z * w_factor)


class Tesseract:
    """Define a geometria completa de um tesserato (16 vértices, 32 arestas, 24 faces)."""

    def __init__(self, size: float = 1.0):
        self.size = size
        self.vertices = self._generate_vertices()
        self.edges = self._generate_edges()
        self.faces = self._generate_faces()
        self.angles = {"XY": 0.0, "XZ": 0.0, "YZ": 0.0, "XW": 0.0, "YW": 0.0, "ZW": 0.0}

    def _generate_vertices(self) -> list[Vector4]:
        verts = []
        for i in range(16):
            # Usa bits de 0 a 15 para gerar todas as combinações de -1 e +1
            x = self.size if (i & 1) else -self.size
            y = self.size if (i & 2) else -self.size
            z = self.size if (i & 4) else -self.size
            w = self.size if (i & 8) else -self.size
            verts.append(Vector4(x, y, z, w))
        return verts

    def _generate_edges(self) -> list[tuple[int, int]]:
        edges = []
        for i in range(16):
            for j in range(i + 1, 16):
                # Dois vértices formam uma aresta se diferem em exatamente 1 bit (1 eixo)
                if bin(i ^ j).count("1") == 1:
                    edges.append((i, j))
        return edges

    def _generate_faces(self) -> list[tuple[int, int, int, int]]:
        """Gera as 24 faces quadradas do tesserato."""
        faces = []
        # Escolhe 2 eixos fixos e varia os outros 2 para formar cada quadrado
        axes = [0, 1, 2, 3]
        for a1 in range(4):
            for a2 in range(a1 + 1, 4):
                fixed_axes = [ax for ax in axes if ax not in (a1, a2)]
                for state in range(4):
                    base = 0
                    if state & 1:
                        base |= (1 << fixed_axes[0])
                    if state & 2:
                        base |= (1 << fixed_axes[1])
                    
                    # Ordem circular dos 4 vértices da face (para desenhar o polígono sem cruzar)
                    v0 = base
                    v1 = base | (1 << a1)
                    v2 = base | (1 << a1) | (1 << a2)
                    v3 = base | (1 << a2)
                    faces.append((v0, v1, v2, v3))
        return faces

    def get_transformed_vertices(self) -> list[Vector4]:
        transformed = []
        for v in self.vertices:
            curr = v
            for plane, angle in self.angles.items():
                if angle != 0.0:
                    curr = curr.rotate(plane, angle)
            transformed.append(curr)
        return transformed


class Renderer4D:
    """Motor gráfico em Pygame para renderizar o tesserato com profundidade e HUD."""

    def __init__(self, width: int = 950, height: int = 900):
        pygame.init()
        self.width = width
        self.height = height
        self.screen = pygame.display.set_mode((width, height))
        pygame.display.set_caption("Engine 4D - Visualizador de Tesserato")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("Consolas", 15)

        self.tesseract = Tesseract(size=1.0)
        self.fov = 800
        self.camera_z = 3.2
        self.w_distance = 3.0

        # Estados de visualização
        self.auto_rotate = True
        self.show_faces = True
        self.show_debug_terminal = True

    def project_3d_to_2d(self, x3d: float, y3d: float, z3d: float) -> tuple[int, int, float]:
        z_final = z3d + self.camera_z
        # Evita divisão por zero caso a câmera chegue perto demais
        z_final = max(0.1, z_final)
        px = int(x3d * self.fov / z_final + self.width / 2)
        py = int(y3d * self.fov / z_final + self.height / 2)
        return px, py, z_final

    def handle_input(self) -> bool:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    self.auto_rotate = not self.auto_rotate
                elif event.key == pygame.K_f:
                    self.show_faces = not self.show_faces
                elif event.key == pygame.K_t:
                    self.show_debug_terminal = not self.show_debug_terminal
                elif event.key == pygame.K_r:
                    for k in self.tesseract.angles:
                        self.tesseract.angles[k] = 0.0

        # Rotação manual contínua segurando teclas
        keys = pygame.key.get_pressed()
        speed = 1.8
        if keys[pygame.K_q]: self.tesseract.angles["XW"] += speed
        if keys[pygame.K_a]: self.tesseract.angles["XW"] -= speed
        if keys[pygame.K_w]: self.tesseract.angles["YW"] += speed
        if keys[pygame.K_s]: self.tesseract.angles["YW"] -= speed
        if keys[pygame.K_e]: self.tesseract.angles["ZW"] += speed
        if keys[pygame.K_d]: self.tesseract.angles["ZW"] -= speed
        if keys[pygame.K_LEFT]: self.tesseract.angles["XZ"] -= speed
        if keys[pygame.K_RIGHT]: self.tesseract.angles["XZ"] += speed
        if keys[pygame.K_UP]: self.tesseract.angles["YZ"] -= speed
        if keys[pygame.K_DOWN]: self.tesseract.angles["YZ"] += speed

        return True

    def draw_hud(self):
        ang = self.tesseract.angles
        lines = [
            f"Auto-Rotação [ESPAÇO]: {'ON' if self.auto_rotate else 'OFF'} | Faces [F]: {'ON' if self.show_faces else 'OFF'} | Log Terminal [T]: {'ON' if self.show_debug_terminal else 'OFF'} | Reset [R]",
            f"Planos 4D -> XW [Q/A]: {ang['XW']:.1f}° | YW [W/S]: {ang['YW']:.1f}° | ZW [E/D]: {ang['ZW']:.1f}°",
            f"Planos 3D -> XZ [Setas H]: {ang['XZ']:.1f}° | YZ [Setas V]: {ang['YZ']:.1f}°",
        ]
        for i, text in enumerate(lines):
            surf = self.font.render(text, True, (180, 210, 240))
            self.screen.blit(surf, (15, 15 + i * 22))

    def render(self):
        self.screen.fill((12, 14, 20))

        if self.auto_rotate:
            self.tesseract.angles["XW"] = (self.tesseract.angles["XW"] + 1.1) % 360
            self.tesseract.angles["YW"] = (self.tesseract.angles["YW"] + 0.7) % 360
            self.tesseract.angles["XZ"] = (self.tesseract.angles["XZ"] + 0.4) % 360

        verts_4d = self.tesseract.get_transformed_vertices()
        projected_2d = []
        depths_z = []
        w_values = []

        for i, v4 in enumerate(verts_4d):
            x3d, y3d, z3d = v4.project_to_3d(self.w_distance)
            px, py, z_depth = self.project_3d_to_2d(x3d, y3d, z3d)
            projected_2d.append((px, py))
            depths_z.append(z_depth)
            w_values.append(v4.w)

            # Log clássico no terminal (monitorando o vértice 0)
            if self.show_debug_terminal and i == 0:
                print(
                    f"[V0] 4D:({v4.x:+.2f},{v4.y:+.2f},{v4.z:+.2f},{v4.w:+.2f}) -> "
                    f"3D:({x3d:+.2f},{y3d:+.2f},{z3d:+.2f}) -> Tela:({px},{py})"
                )

        # 1. Desenhar Faces Translúcidas (Ordenadas da mais distante para a mais próxima)
        if self.show_faces:
            face_layer = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            sorted_faces = sorted(
                self.tesseract.faces,
                key=lambda f: sum(depths_z[idx] for idx in f) / 4.0,
                reverse=True,  # Painter's Algorithm: desenha o fundo primeiro
            )

            for face in sorted_faces:
                pts = [projected_2d[idx] for idx in face]
                avg_w = sum(w_values[idx] for idx in face) / 4.0
                
                # Muda a tonalidade entre ciano e magenta dependendo da posição no eixo W
                t = max(0.0, min(1.0, (avg_w + 1.0) / 2.0))
                r = int(40 + 180 * t)
                g = int(190 - 110 * t)
                b = 255
                pygame.draw.polygon(face_layer, (r, g, b, 32), pts)

            self.screen.blit(face_layer, (0, 0))

        # 2. Desenhar as 32 Arestas
        for i1, i2 in self.tesseract.edges:
            p1, p2 = projected_2d[i1], projected_2d[i2]
            avg_w = (w_values[i1] + w_values[i2]) / 2.0
            
            # Arestas mais próximas no eixo W ficam mais brilhantes e grossas
            brightness = int(max(90, min(255, 170 + avg_w * 60)))
            thickness = 3 if avg_w > 0.2 else 1
            pygame.draw.line(self.screen, (80, brightness, 255), p1, p2, thickness)

        # 3. Desenhar os 16 Vértices (escalonados pela profundidade)
        for i, pt in enumerate(projected_2d):
            radius = max(3, int(18 / depths_z[i]))
            pygame.draw.circle(self.screen, (255, 255, 255), pt, radius)
            pygame.draw.circle(self.screen, (255, 80, 140), pt, max(1, radius - 2))

        self.draw_hud()
        pygame.display.flip()

    def run(self):
        running = True
        while running:
            running = self.handle_input()
            self.render()
            self.clock.tick(60)
        pygame.quit()


if __name__ == "__main__":
    app = Renderer4D()
    app.run()
