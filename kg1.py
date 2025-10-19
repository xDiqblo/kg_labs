import pygame
import numpy as np
import math
import sys

# Инициализация Pygame
pygame.init()

# Константы
WIDTH, HEIGHT = 1000, 700
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
CYAN = (0, 255, 255)
MAGENTA = (255, 0, 255)
ORANGE = (255, 165, 0)
PURPLE = (128, 0, 128)
FPS = 60

# Создание окна
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("3D Аффинные преобразования - Буква К")
clock = pygame.time.Clock()


class Point3D:
    def __init__(self, x, y, z):
        self.x = x
        self.y = y
        self.z = z

    def to_array(self):
        return np.array([self.x, self.y, self.z, 1])

    @staticmethod
    def from_array(arr):
        return Point3D(arr[0], arr[1], arr[2])


class WireframeObject:
    def __init__(self):
        self.vertices = []
        self.edges = []
        self.original_vertices = []
        self.position = np.array([0.0, 0.0, 0.0])
        self.rotation = np.array([0.0, 0.0, 0.0])
        self.scale = np.array([1.0, 1.0, 1.0])
        self.geometric_center = Point3D(0, 0, 0)
        self.self_rotation = np.array([0.0, 0.0, 0.0])  # Вращение вокруг собственного центра

    def add_vertex(self, point):
        self.vertices.append(point)
        self.original_vertices.append(Point3D(point.x, point.y, point.z))

    def add_edge(self, v1, v2):
        self.edges.append((v1, v2))

    def calculate_geometric_center(self):
        if not self.vertices:
            return Point3D(0, 0, 0)

        sum_x = sum(v.x for v in self.original_vertices)
        sum_y = sum(v.y for v in self.original_vertices)
        sum_z = sum(v.z for v in self.original_vertices)

        count = len(self.original_vertices)
        self.geometric_center = Point3D(sum_x / count, sum_y / count, sum_z / count)
        return self.geometric_center


class CoordinateAxes:
    def __init__(self, length=3):
        # Оси координат
        self.vertices = [
            Point3D(0, 0, 0),  # Начало
            Point3D(length, 0, 0),  # Ось X
            Point3D(0, length, 0),  # Ось Y
            Point3D(0, 0, length)  # Ось Z
        ]
        self.edges = [
            (0, 1),  # Ось X
            (0, 2),  # Ось Y
            (0, 3)  # Ось Z
        ]
        self.colors = [RED, GREEN, BLUE]  # Цвета для осей X, Y, Z
        self.scale = 1.0  # Масштаб осей


def create_letter_K():
    # Создание 3D буквы К
    obj = WireframeObject()

    # Вершины для буквы К (параллелепипед с вырезом)
    # Основание
    obj.add_vertex(Point3D(-1, -2, -0.5))
    obj.add_vertex(Point3D(-0.5, -2, -0.5))
    obj.add_vertex(Point3D(-0.5, 2, -0.5))
    obj.add_vertex(Point3D(-1, 2, -0.5))

    # Верхняя часть
    obj.add_vertex(Point3D(-0.5, 0.5, -0.5))
    obj.add_vertex(Point3D(1, 2, -0.5))
    obj.add_vertex(Point3D(1, 1.5, -0.5))
    obj.add_vertex(Point3D(-0.5, 0, -0.5))

    # Нижняя часть
    obj.add_vertex(Point3D(-0.5, -1, -0.5))
    obj.add_vertex(Point3D(1, -2, -0.5))
    obj.add_vertex(Point3D(1, -1.5, -0.5))
    obj.add_vertex(Point3D(-0.5, -0.5, -0.5))

    # Задняя сторона
    obj.add_vertex(Point3D(-1, -2, 0.5))
    obj.add_vertex(Point3D(-0.5, -2, 0.5))
    obj.add_vertex(Point3D(-0.5, 2, 0.5))
    obj.add_vertex(Point3D(-1, 2, 0.5))

    obj.add_vertex(Point3D(-0.5, 0.5, 0.5))
    obj.add_vertex(Point3D(1, 2, 0.5))
    obj.add_vertex(Point3D(1, 1.5, 0.5))
    obj.add_vertex(Point3D(-0.5, 0, 0.5))

    obj.add_vertex(Point3D(-0.5, -1, 0.5))
    obj.add_vertex(Point3D(1, -2, 0.5))
    obj.add_vertex(Point3D(1, -1.5, 0.5))
    obj.add_vertex(Point3D(-0.5, -0.5, 0.5))

    # Рёбра основания
    for i in range(3):
        obj.add_edge(i, i + 1)
    obj.add_edge(3, 0)

    # Рёбра верхней части
    obj.add_edge(3, 4)
    obj.add_edge(4, 5)
    obj.add_edge(5, 6)
    obj.add_edge(6, 7)
    obj.add_edge(7, 2)

    # Рёбра нижней части
    obj.add_edge(0, 8)
    obj.add_edge(8, 9)
    obj.add_edge(9, 10)
    obj.add_edge(10, 11)
    obj.add_edge(11, 1)

    # Рёбра задней стороны
    for i in range(12, 15):
        obj.add_edge(i, i + 1)
    obj.add_edge(15, 12)

    obj.add_edge(15, 16)
    obj.add_edge(16, 17)
    obj.add_edge(17, 18)
    obj.add_edge(18, 19)
    obj.add_edge(19, 14)

    obj.add_edge(12, 20)
    obj.add_edge(20, 21)
    obj.add_edge(21, 22)
    obj.add_edge(22, 23)
    obj.add_edge(23, 13)

    # Соединяющие рёбра
    for i in range(12):
        obj.add_edge(i, i + 12)

    obj.calculate_geometric_center()
    return obj


class Transformation3D:
    @staticmethod
    def translation_matrix(dx, dy, dz):
        # Матрица переноса
        return np.array([
            [1, 0, 0, dx],
            [0, 1, 0, dy],
            [0, 0, 1, dz],
            [0, 0, 0, 1]
        ])

    @staticmethod
    def rotation_x_matrix(angle):
        # Матрица вращения вокруг оси X
        c = math.cos(angle)
        s = math.sin(angle)
        return np.array([
            [1, 0, 0, 0],
            [0, c, -s, 0],
            [0, s, c, 0],
            [0, 0, 0, 1]
        ])

    @staticmethod
    def rotation_y_matrix(angle):
        # Матрица вращения вокруг оси Y
        c = math.cos(angle)
        s = math.sin(angle)
        return np.array([
            [c, 0, s, 0],
            [0, 1, 0, 0],
            [-s, 0, c, 0],
            [0, 0, 0, 1]
        ])

    @staticmethod
    def rotation_z_matrix(angle):
        # Матрица вращения вокруг оси Z
        c = math.cos(angle)
        s = math.sin(angle)
        return np.array([
            [c, -s, 0, 0],
            [s, c, 0, 0],
            [0, 0, 1, 0],
            [0, 0, 0, 1]
        ])

    @staticmethod
    def scaling_matrix(sx, sy, sz):
        # Матрица масштабирования
        return np.array([
            [sx, 0, 0, 0],
            [0, sy, 0, 0],
            [0, 0, sz, 0],
            [0, 0, 0, 1]
        ])


class Camera:
    def __init__(self):
        self.position = np.array([0, 0, -10])
        self.rotation = np.array([0.0, 0.0, 0.0])  # Вращение камеры
        self.fov = math.pi / 3
        self.near = 0.1
        self.far = 100
        self.zoom = 1.0  # Масштаб камеры

    def get_view_matrix(self):
        # Матрица вида камеры с учетом вращения и масштаба
        rot_x = Transformation3D.rotation_x_matrix(-self.rotation[0])
        rot_y = Transformation3D.rotation_y_matrix(-self.rotation[1])
        rot_z = Transformation3D.rotation_z_matrix(-self.rotation[2])

        # Комбинируем вращения
        rotation_matrix = rot_z @ rot_y @ rot_x

        # Добавляем масштаб
        scale_matrix = Transformation3D.scaling_matrix(self.zoom, self.zoom, self.zoom)

        # Комбинируем вращение и масштаб
        view_matrix = scale_matrix @ rotation_matrix

        return view_matrix

    def project_point(self, point, view_matrix):
        # Применяем матрицу вида к точке
        view_point = view_matrix @ point.to_array()
        view_point_3d = Point3D.from_array(view_point)

        # Ортографическая проекция
        scale = 100
        x = view_point_3d.x * scale + WIDTH / 2
        y = -view_point_3d.y * scale + HEIGHT / 2
        return (int(x), int(y))


class Application:
    def __init__(self):
        self.obj = create_letter_K()
        self.axes = CoordinateAxes()
        self.camera = Camera()
        self.transform_mode = "rotation"  # Режим преобразования
        self.dragging = False
        self.last_mouse_pos = (0, 0)
        self.transform_speed = 0.01
        self.show_axes = True
        self.rotation_enabled = True  # Флаг для одновременного вращения объекта
        self.camera_rotation_mode = False  # Режим вращения камеры
        self.axis_constraint = None  # Ограничение по осям: 'x', 'y', 'z' или None

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_t:
                    self.transform_mode = "translation"
                    self.camera_rotation_mode = False
                elif event.key == pygame.K_r:
                    self.transform_mode = "rotation"
                    self.camera_rotation_mode = False
                elif event.key == pygame.K_s:
                    self.transform_mode = "scaling"
                    self.camera_rotation_mode = False
                elif event.key == pygame.K_v:
                    # Режим вращения камеры (всего изображения)
                    self.camera_rotation_mode = True
                    self.transform_mode = "camera_rotation"
                elif event.key == pygame.K_SPACE:
                    # Сброс всех преобразований
                    self.obj.position = np.array([0.0, 0.0, 0.0])
                    self.obj.rotation = np.array([0.0, 0.0, 0.0])
                    self.obj.self_rotation = np.array([0.0, 0.0, 0.0])
                    self.obj.scale = np.array([1.0, 1.0, 1.0])
                    self.camera.zoom = 1.0
                    self.axes.scale = 1.0
                    self.camera.rotation = np.array([0.0, 0.0, 0.0])
                    self.axis_constraint = None
                elif event.key == pygame.K_a:
                    # Показать/скрыть оси
                    self.show_axes = not self.show_axes
                elif event.key == pygame.K_o:
                    # Включить/выключить одновременное вращение объекта
                    self.rotation_enabled = not self.rotation_enabled
                elif event.key == pygame.K_x:
                    # Ограничение по оси X
                    self.axis_constraint = 'x'
                elif event.key == pygame.K_y:
                    # Ограничение по оси Y
                    self.axis_constraint = 'y'
                elif event.key == pygame.K_z:
                    # Ограничение по оси Z
                    self.axis_constraint = 'z'
                elif event.key == pygame.K_0:
                    # Снять ограничения по осям
                    self.axis_constraint = None

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # Левая кнопка мыши
                    self.dragging = True
                    self.last_mouse_pos = event.pos
                elif event.button == 4:  # Колесо мыши вверх - приближение
                    self.camera.zoom *= 1.1
                    self.axes.scale *= 1.1
                elif event.button == 5:  # Колесо мыши вниз - отдаление
                    self.camera.zoom /= 1.1
                    self.axes.scale /= 1.1

            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1:
                    self.dragging = False

            elif event.type == pygame.MOUSEMOTION:
                if self.dragging:
                    dx = event.pos[0] - self.last_mouse_pos[0]
                    dy = event.pos[1] - self.last_mouse_pos[1]

                    if self.camera_rotation_mode:
                        # Вращение камеры (всего изображения)
                        if self.axis_constraint == 'x':
                            self.camera.rotation[0] += dy * 0.01
                        elif self.axis_constraint == 'y':
                            self.camera.rotation[1] += dx * 0.01
                        elif self.axis_constraint == 'z':
                            self.camera.rotation[2] += dx * 0.01
                        else:
                            # Вращение по всем осям
                            self.camera.rotation[1] += dx * 0.01
                            self.camera.rotation[0] += dy * 0.01

                    elif self.transform_mode == "translation":
                        # Перемещение объекта относительно мировых осей
                        if self.axis_constraint == 'x':
                            self.obj.position[0] += dx * 0.01
                        elif self.axis_constraint == 'y':
                            self.obj.position[1] -= dy * 0.01
                        elif self.axis_constraint == 'z':
                            self.obj.position[2] += dy * 0.01
                        else:
                            # Перемещение по всем осям
                            self.obj.position[0] += dx * 0.01
                            self.obj.position[1] -= dy * 0.01

                    elif self.transform_mode == "rotation":
                        if self.rotation_enabled:
                            # Одновременное вращение вокруг начала координат и собственного центра
                            if self.axis_constraint == 'x':
                                self.obj.rotation[0] += dy * 0.01
                                self.obj.self_rotation[0] += dy * 0.005
                            elif self.axis_constraint == 'y':
                                self.obj.rotation[1] += dx * 0.01
                                self.obj.self_rotation[1] += dx * 0.005
                            elif self.axis_constraint == 'z':
                                self.obj.rotation[2] += dx * 0.01
                                self.obj.self_rotation[2] += dx * 0.005
                            else:
                                # Вращение по всем осям
                                self.obj.rotation[1] += dx * 0.01
                                self.obj.rotation[0] += dy * 0.01
                                self.obj.self_rotation[1] += dx * 0.005
                                self.obj.self_rotation[0] += dy * 0.005
                        else:
                            # Только вращение вокруг начала координат
                            if self.axis_constraint == 'x':
                                self.obj.rotation[0] += dy * 0.01
                            elif self.axis_constraint == 'y':
                                self.obj.rotation[1] += dx * 0.01
                            elif self.axis_constraint == 'z':
                                self.obj.rotation[2] += dx * 0.01
                            else:
                                self.obj.rotation[1] += dx * 0.01
                                self.obj.rotation[0] += dy * 0.01

                    elif self.transform_mode == "scaling":
                        # Масштабирование объекта
                        scale_factor = 1 + dy * 0.01
                        if self.axis_constraint == 'x':
                            self.obj.scale[0] *= scale_factor
                        elif self.axis_constraint == 'y':
                            self.obj.scale[1] *= scale_factor
                        elif self.axis_constraint == 'z':
                            self.obj.scale[2] *= scale_factor
                        else:
                            self.obj.scale *= scale_factor

                    self.last_mouse_pos = event.pos

        # Обработка клавиатуры для дополнительного управления
        keys = pygame.key.get_pressed()

        if self.camera_rotation_mode:
            # Управление вращением камеры
            if keys[pygame.K_LEFT]:
                if self.axis_constraint == 'y':
                    self.camera.rotation[1] -= 0.05
                elif self.axis_constraint == 'z':
                    self.camera.rotation[2] -= 0.05
                else:
                    self.camera.rotation[1] -= 0.05
            if keys[pygame.K_RIGHT]:
                if self.axis_constraint == 'y':
                    self.camera.rotation[1] += 0.05
                elif self.axis_constraint == 'z':
                    self.camera.rotation[2] += 0.05
                else:
                    self.camera.rotation[1] += 0.05
            if keys[pygame.K_UP]:
                if self.axis_constraint == 'x':
                    self.camera.rotation[0] += 0.05
                else:
                    self.camera.rotation[0] += 0.05
            if keys[pygame.K_DOWN]:
                if self.axis_constraint == 'x':
                    self.camera.rotation[0] -= 0.05
                else:
                    self.camera.rotation[0] -= 0.05
            if keys[pygame.K_q] and not self.axis_constraint:
                self.camera.rotation[2] -= 0.05
            if keys[pygame.K_e] and not self.axis_constraint:
                self.camera.rotation[2] += 0.05

        else:
            # Управление объектом
            if self.transform_mode == "translation":
                if keys[pygame.K_LEFT]:
                    self.obj.position[0] -= 0.1
                if keys[pygame.K_RIGHT]:
                    self.obj.position[0] += 0.1
                if keys[pygame.K_UP]:
                    self.obj.position[1] += 0.1
                if keys[pygame.K_DOWN]:
                    self.obj.position[1] -= 0.1
                if keys[pygame.K_PAGEUP]:
                    self.obj.position[2] += 0.1
                if keys[pygame.K_PAGEDOWN]:
                    self.obj.position[2] -= 0.1

            elif self.transform_mode == "rotation":
                if keys[pygame.K_LEFT]:
                    if self.rotation_enabled:
                        if self.axis_constraint == 'y':
                            self.obj.rotation[1] -= 0.05
                            self.obj.self_rotation[1] -= 0.025
                        elif self.axis_constraint == 'z':
                            self.obj.rotation[2] -= 0.05
                            self.obj.self_rotation[2] -= 0.025
                        else:
                            self.obj.rotation[1] -= 0.05
                            self.obj.self_rotation[1] -= 0.025
                    else:
                        if self.axis_constraint == 'y':
                            self.obj.rotation[1] -= 0.05
                        elif self.axis_constraint == 'z':
                            self.obj.rotation[2] -= 0.05
                        else:
                            self.obj.rotation[1] -= 0.05
                if keys[pygame.K_RIGHT]:
                    if self.rotation_enabled:
                        if self.axis_constraint == 'y':
                            self.obj.rotation[1] += 0.05
                            self.obj.self_rotation[1] += 0.025
                        elif self.axis_constraint == 'z':
                            self.obj.rotation[2] += 0.05
                            self.obj.self_rotation[2] += 0.025
                        else:
                            self.obj.rotation[1] += 0.05
                            self.obj.self_rotation[1] += 0.025
                    else:
                        if self.axis_constraint == 'y':
                            self.obj.rotation[1] += 0.05
                        elif self.axis_constraint == 'z':
                            self.obj.rotation[2] += 0.05
                        else:
                            self.obj.rotation[1] += 0.05
                if keys[pygame.K_UP]:
                    if self.rotation_enabled:
                        if self.axis_constraint == 'x':
                            self.obj.rotation[0] += 0.05
                            self.obj.self_rotation[0] += 0.025
                        else:
                            self.obj.rotation[0] += 0.05
                            self.obj.self_rotation[0] += 0.025
                    else:
                        if self.axis_constraint == 'x':
                            self.obj.rotation[0] += 0.05
                        else:
                            self.obj.rotation[0] += 0.05
                if keys[pygame.K_DOWN]:
                    if self.rotation_enabled:
                        if self.axis_constraint == 'x':
                            self.obj.rotation[0] -= 0.05
                            self.obj.self_rotation[0] -= 0.025
                        else:
                            self.obj.rotation[0] -= 0.05
                            self.obj.self_rotation[0] -= 0.025
                    else:
                        if self.axis_constraint == 'x':
                            self.obj.rotation[0] -= 0.05
                        else:
                            self.obj.rotation[0] -= 0.05
                # Вращение вокруг оси Z
                if keys[pygame.K_q] and not self.axis_constraint:
                    if self.rotation_enabled:
                        self.obj.rotation[2] -= 0.05
                        self.obj.self_rotation[2] -= 0.025
                    else:
                        self.obj.rotation[2] -= 0.05
                if keys[pygame.K_e] and not self.axis_constraint:
                    if self.rotation_enabled:
                        self.obj.rotation[2] += 0.05
                        self.obj.self_rotation[2] += 0.025
                    else:
                        self.obj.rotation[2] += 0.05

            elif self.transform_mode == "scaling":
                if keys[pygame.K_UP] or keys[pygame.K_PAGEUP]:
                    scale_factor = 1.05
                    if self.axis_constraint == 'x':
                        self.obj.scale[0] *= scale_factor
                    elif self.axis_constraint == 'y':
                        self.obj.scale[1] *= scale_factor
                    elif self.axis_constraint == 'z':
                        self.obj.scale[2] *= scale_factor
                    else:
                        self.obj.scale *= scale_factor
                if keys[pygame.K_DOWN] or keys[pygame.K_PAGEDOWN]:
                    scale_factor = 0.95
                    if self.axis_constraint == 'x':
                        self.obj.scale[0] *= scale_factor
                    elif self.axis_constraint == 'y':
                        self.obj.scale[1] *= scale_factor
                    elif self.axis_constraint == 'z':
                        self.obj.scale[2] *= scale_factor
                    else:
                        self.obj.scale *= scale_factor

        # Управление зумом камеры (работает всегда)
        if keys[pygame.K_EQUALS] or keys[pygame.K_PLUS]:  # Приближение
            self.camera.zoom *= 1.02
            self.axes.scale *= 1.02
        if keys[pygame.K_MINUS]:  # Отдаление
            self.camera.zoom /= 1.02
            self.axes.scale /= 1.02

        return True

    def apply_object_transformations(self):
        # Создаём матрицу преобразования для объекта
        transform_matrix = np.eye(4)

        # Применяем преобразования в правильном порядке

        # 1. Масштабирование объекта
        scale_matrix = Transformation3D.scaling_matrix(
            self.obj.scale[0], self.obj.scale[1], self.obj.scale[2]
        )
        transform_matrix = scale_matrix @ transform_matrix

        # 2. Вращение вокруг собственного геометрического центра
        center = self.obj.geometric_center
        to_center = Transformation3D.translation_matrix(-center.x, -center.y, -center.z)
        from_center = Transformation3D.translation_matrix(center.x, center.y, center.z)

        self_rot_x = Transformation3D.rotation_x_matrix(self.obj.self_rotation[0])
        self_rot_y = Transformation3D.rotation_y_matrix(self.obj.self_rotation[1])
        self_rot_z = Transformation3D.rotation_z_matrix(self.obj.self_rotation[2])

        self_rotation_matrix = from_center @ self_rot_z @ self_rot_y @ self_rot_x @ to_center
        transform_matrix = self_rotation_matrix @ transform_matrix

        # 3. Вращение вокруг начала координат
        rot_x = Transformation3D.rotation_x_matrix(self.obj.rotation[0])
        rot_y = Transformation3D.rotation_y_matrix(self.obj.rotation[1])
        rot_z = Transformation3D.rotation_z_matrix(self.obj.rotation[2])

        origin_rotation_matrix = rot_z @ rot_y @ rot_x
        transform_matrix = origin_rotation_matrix @ transform_matrix

        # 4. Перенос объекта
        translation_matrix = Transformation3D.translation_matrix(
            self.obj.position[0], self.obj.position[1], self.obj.position[2]
        )
        transform_matrix = translation_matrix @ transform_matrix

        return transform_matrix

    def draw_axes(self, view_matrix):
        # Оси координат с масштабированием и вращением камеры
        if not self.show_axes:
            return

        projected_vertices = []
        for vertex in self.axes.vertices:
            # Применяем масштабирование к осям
            scaled_vertex = Point3D(
                vertex.x * self.axes.scale,
                vertex.y * self.axes.scale,
                vertex.z * self.axes.scale
            )
            projected = self.camera.project_point(scaled_vertex, view_matrix)
            projected_vertices.append(projected)

        # Рисуем оси с разными цветами
        for i, edge in enumerate(self.axes.edges):
            start = projected_vertices[edge[0]]
            end = projected_vertices[edge[1]]
            pygame.draw.line(screen, self.axes.colors[i], start, end, 3)

        # Подписи осей
        font = pygame.font.SysFont('Arial', 20)
        labels = ["X", "Y", "Z"]
        for i in range(1, 4):
            if i < len(projected_vertices):
                label_surface = font.render(labels[i - 1], True, self.axes.colors[i - 1])
                screen.blit(label_surface, (projected_vertices[i][0] + 5, projected_vertices[i][1] - 10))

    def draw_object(self, object_matrix, view_matrix):
        # Преобразуем и проецируем вершины объекта
        projected_vertices = []
        for vertex in self.obj.original_vertices:
            # Применяем преобразования объекта
            transformed = object_matrix @ vertex.to_array()
            transformed_point = Point3D.from_array(transformed)

            # Применяем вид камеры и проецируем
            projected = self.camera.project_point(transformed_point, view_matrix)
            projected_vertices.append(projected)

        # Рисуем рёбра объекта
        for edge in self.obj.edges:
            start = projected_vertices[edge[0]]
            end = projected_vertices[edge[1]]
            pygame.draw.line(screen, WHITE, start, end, 2)

        # Рисуем вершины объекта
        for vertex in projected_vertices:
            pygame.draw.circle(screen, YELLOW, vertex, 3)

    def draw_center_markers(self, object_matrix, view_matrix):
        # Маркер начала координат
        origin = Point3D(0, 0, 0)
        projected_origin = self.camera.project_point(origin, view_matrix)
        pygame.draw.circle(screen, CYAN, projected_origin, 5)

        # Маркер геометрического центра объекта
        transformed_center = object_matrix @ self.obj.geometric_center.to_array()
        projected_center = self.camera.project_point(Point3D.from_array(transformed_center), view_matrix)
        pygame.draw.circle(screen, MAGENTA, projected_center, 5)

        # Линия, показывающая связь между центрами
        pygame.draw.line(screen, ORANGE, projected_origin, projected_center, 1)

    def draw(self):
        # Очистка экрана
        screen.fill(BLACK)

        # Получаем матрицу вида камеры
        view_matrix = self.camera.get_view_matrix()

        # Применяем преобразования к объекту
        object_matrix = self.apply_object_transformations()

        # Рисуем оси координат
        self.draw_axes(view_matrix)

        # Рисуем объект
        self.draw_object(object_matrix, view_matrix)

        # Рисуем маркеры центров
        self.draw_center_markers(object_matrix, view_matrix)

        # Отображаем информационную панель
        self.draw_info_panel()

        # Обновление дисплея
        pygame.display.flip()

    def draw_info_panel(self):
        # Отображение информации об управлении и состоянии
        font = pygame.font.SysFont('Arial', 18)

        mode_text = f"Режим: {self.transform_mode}"
        if self.camera_rotation_mode:
            mode_text = f"Режим: ВРАЩЕНИЕ КАМЕРЫ"
            mode_color = PURPLE
        else:
            mode_color = GREEN

        rotation_mode = "ОДНОВРЕМЕННОЕ ВРАЩЕНИЕ" if self.rotation_enabled else "только вокруг начала координат"
        rotation_text = f"Режим вращения: {rotation_mode}"

        constraint_text = f"Ограничение осей: {self.axis_constraint if self.axis_constraint else 'нет'}"
        constraint_color = ORANGE if self.axis_constraint else GREEN

        pos_text = f"Позиция: ({self.obj.position[0]:.2f}, {self.obj.position[1]:.2f}, {self.obj.position[2]:.2f})"
        rot_text = f"Вращение (начало): ({self.obj.rotation[0]:.2f}, {self.obj.rotation[1]:.2f}, {self.obj.rotation[2]:.2f})"
        self_rot_text = f"Вращение (собств.): ({self.obj.self_rotation[0]:.2f}, {self.obj.self_rotation[1]:.2f}, {self.obj.self_rotation[2]:.2f})"
        camera_rot_text = f"Вращение камеры: ({self.camera.rotation[0]:.2f}, {self.camera.rotation[1]:.2f}, {self.camera.rotation[2]:.2f})"
        scale_text = f"Масштаб: ({self.obj.scale[0]:.2f}, {self.obj.scale[1]:.2f}, {self.obj.scale[2]:.2f})"
        zoom_text = f"Зум камеры: {self.camera.zoom:.2f}"

        controls_text = [
            "Управление:",
            "T - перемещение объекта, R - вращение объекта",
            "S - масштабирование объекта, V - вращение камеры",
            "O - переключить режим вращения объекта",
            "X/Y/Z - ограничение по осям, 0 - снять ограничения",
            "A - показать/скрыть оси",
            "Пробел - сброс всех преобразований",
            "Колесо мыши / +/- - зум камеры",
            "Мышь + перетаскивание - преобразование",
            "Стрелки - точное управление",
            "Q/E - вращение вокруг оси Z (без ограничений)"
        ]

        # Легенда цветов
        color_legend = [
            "Цвета:",
            "Красный - ось X",
            "Зеленый - ось Y",
            "Синий - ось Z",
            "Голубой - начало координат",
            "Пурпурный - геометрический центр",
            "Оранжевый - связь центров"
        ]

        # Отображение основной информации
        y_offset = 10
        for text in [mode_text, rotation_text, constraint_text, pos_text, rot_text, self_rot_text, camera_rot_text,
                     scale_text, zoom_text]:
            color = mode_color if text == mode_text else constraint_color if text == constraint_text else GREEN
            if "ОДНОВРЕМЕННОЕ" in text:
                color = ORANGE
            text_surface = font.render(text, True, color)
            screen.blit(text_surface, (10, y_offset))
            y_offset += 20

        # Отображение управления
        y_offset += 10
        for text in controls_text:
            text_surface = font.render(text, True, BLUE)
            screen.blit(text_surface, (10, y_offset))
            y_offset += 20

        # Отображение легенды цветов
        y_offset = 10
        for text in color_legend:
            color = WHITE
            if "X" in text:
                color = RED
            elif "Y" in text:
                color = GREEN
            elif "Z" in text:
                color = BLUE
            elif "координат" in text:
                color = CYAN
            elif "геометрический" in text:
                color = MAGENTA
            elif "связь" in text:
                color = ORANGE

            text_surface = font.render(text, True, color)
            screen.blit(text_surface, (WIDTH - 250, y_offset))
            y_offset += 20

    def run(self):
        # Главный цикл приложения
        running = True
        while running:
            running = self.handle_events()
            self.draw()
            clock.tick(FPS)


if __name__ == "__main__":
    app = Application()
    app.run()
    pygame.quit()
    sys.exit()
