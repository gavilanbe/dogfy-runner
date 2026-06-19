#!/usr/bin/env python3
"""
╔═══════════════════════════════════════════════════════════════════════════════╗
║                                                                               ║
║   ██████╗  ██████╗  ██████╗ ███████╗██╗   ██╗    ██████╗ ██╗   ██╗███╗   ██╗  ║
║   ██╔══██╗██╔═══██╗██╔════╝ ██╔════╝╚██╗ ██╔╝    ██╔══██╗██║   ██║████╗  ██║  ║
║   ██║  ██║██║   ██║██║  ███╗█████╗   ╚████╔╝     ██████╔╝██║   ██║██╔██╗ ██║  ║
║   ██║  ██║██║   ██║██║   ██║██╔══╝    ╚██╔╝      ██╔══██╗██║   ██║██║╚██╗██║  ║
║   ██████╔╝╚██████╔╝╚██████╔╝██║        ██║       ██║  ██║╚██████╔╝██║ ╚████║  ║
║   ╚═════╝  ╚═════╝  ╚═════╝ ╚═╝        ╚═╝       ╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═══╝  ║
║                                                                               ║
║                    🐕 Comida Natural Para Perros Felices 🐕                    ║
║                                                                               ║
║                         © 2024 Dogfy Diet - Barcelona                         ║
╚═══════════════════════════════════════════════════════════════════════════════╝

Un juego endless runner donde guías a un perro recogiendo ingredientes naturales
y evitando la comida procesada. ¡Mantén a tu perro sano y feliz!

"""

import curses
import random
import time
import math
from dataclasses import dataclass, field
from typing import List, Tuple, Optional, Dict
from enum import Enum
import os

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURACIÓN Y CONSTANTES - COLORES DOGFY DIET
# ═══════════════════════════════════════════════════════════════════════════════

class Colors(Enum):
    DOGFY_ORANGE = 1      # #ee6948 - Naranja Dogfy
    DOGFY_WHITE = 2       # #fff - Blanco
    NATURAL_GREEN = 3     # Verde para ingredientes naturales
    BAD_FOOD = 4          # Rojo para comida procesada
    GROUND = 5            # Marrón para el suelo
    SKY = 6               # Azul cielo
    GOLD = 7              # Dorado para puntos
    HEALTH = 8            # Verde salud
    UI_DARK = 9           # UI oscuro
    BONE = 10             # Hueso/crema

# Frames de animación del perro corriendo - Arte ASCII detallado
DOG_RUN_FRAMES = [
    [
        "     ∩∩     ",
        "    (°ω°)   ",
        "   /|████|  ",
        "  (_|  |_)>╯",
        "     || ||  ",
    ],
    [
        "     ∩∩     ",
        "    (°ω°)   ",
        "   /|████|\\ ",
        " <╯_|  |_╰> ",
        "    /   \\   ",
    ],
    [
        "     ∩∩     ",
        "    (°ω°)   ",
        "   /|████|  ",
        " <╯_|  |_)  ",
        "    ||  ╰╯  ",
    ],
    [
        "     ∩∩     ",
        "    (°ω°)   ",
        "   /|████|\\ ",
        "  (_|  |_╰> ",
        "   ╰╯  ||   ",
    ],
]

DOG_JUMP_FRAME = [
    "     ∩∩      ",
    "    (^ω^)    ",
    "  \\╱|████|╲/ ",
    "   _|  |_    ",
    "  ╱      ╲   ",
]

DOG_SLIDE_FRAME = [
    "            ",
    "   ∩∩       ",
    "  (>ω<)__   ",
    " /|████████ ",
    "~~~~~~~~~~~~",
]

DOG_HURT_FRAME = [
    "     ∩∩     ",
    "    (×_×)   ",
    "   /|████|  ",
    "  (_|  |_)  ",
    "    ||  ||  ",
]

DOG_HAPPY_FRAME = [
    "     ∩∩  ♥  ",
    "    (^ω^)   ",
    "   /|████|♪ ",
    "  (_|  |_)  ",
    "    ||  ||  ",
]

# Ingredientes naturales (buenos) - Dogfy Diet usa ingredientes reales
NATURAL_INGREDIENTS = {
    'pollo': {
        'art': ['🍗'],
        'alt_art': ['[P]'],
        'points': 100,
        'health': 5,
        'name': 'Pollo Fresco'
    },
    'ternera': {
        'art': ['🥩'],
        'alt_art': ['[T]'],
        'points': 150,
        'health': 8,
        'name': 'Ternera Premium'
    },
    'salmon': {
        'art': ['🐟'],
        'alt_art': ['[S]'],
        'points': 200,
        'health': 10,
        'name': 'Salmón Omega-3'
    },
    'zanahoria': {
        'art': ['🥕'],
        'alt_art': ['[Z]'],
        'points': 50,
        'health': 3,
        'name': 'Zanahoria'
    },
    'brocoli': {
        'art': ['🥦'],
        'alt_art': ['[B]'],
        'points': 60,
        'health': 4,
        'name': 'Brócoli'
    },
    'calabaza': {
        'art': ['🎃'],
        'alt_art': ['[C]'],
        'points': 70,
        'health': 5,
        'name': 'Calabaza'
    },
    'huevo': {
        'art': ['🥚'],
        'alt_art': ['[H]'],
        'points': 80,
        'health': 6,
        'name': 'Huevo Natural'
    },
    'arroz': {
        'art': ['🍚'],
        'alt_art': ['[A]'],
        'points': 40,
        'health': 2,
        'name': 'Arroz Integral'
    },
    'dogfy_box': {
        'art': ['📦'],
        'alt_art': ['[D]'],
        'points': 500,
        'health': 25,
        'name': '¡Caja Dogfy Diet!'
    }
}

# Comida procesada (mala) - Lo que Dogfy Diet combate
BAD_FOOD = {
    'pienso': {
        'art': ['💀'],
        'alt_art': ['[X]'],
        'damage': 15,
        'name': 'Pienso Procesado'
    },
    'aditivos': {
        'art': ['☠️'],
        'alt_art': ['[!]'],
        'damage': 20,
        'name': 'Aditivos Químicos'
    },
    'conservantes': {
        'art': ['🧪'],
        'alt_art': ['[?]'],
        'damage': 10,
        'name': 'Conservantes'
    }
}

# Obstáculos del escenario
OBSTACLES = {
    'cactus': {
        'art': [
            ' ||| ',
            ' |█| ',
            '||█||',
            ' |█| ',
            ' |█| ',
        ],
        'width': 5,
        'height': 5
    },
    'rock': {
        'art': [
            '  ▄▄▄  ',
            ' █████ ',
            '███████',
        ],
        'width': 7,
        'height': 3
    },
    'bird': {
        'art': [
            ' \\  / ',
            '  \\/  ',
        ],
        'width': 6,
        'height': 2,
        'flying': True
    },
    'trash': {
        'art': [
            ' ┌──┐ ',
            ' │▓▓│ ',
            ' │▓▓│ ',
            '┴────┴',
        ],
        'width': 6,
        'height': 4
    }
}

# Escenarios/Biomas
BIOMES = {
    'barcelona': {
        'name': 'Barcelona',
        'ground_char': '▀',
        'bg_elements': ['🏠', '🌳', '🏢', '⛪'],
        'alt_bg': ['[H]', '[T]', '[B]', '[I]'],
        'ground_color': Colors.GROUND,
        'speed_mult': 1.0
    },
    'playa': {
        'name': 'Costa Brava',
        'ground_char': '~',
        'bg_elements': ['🌴', '🏖️', '⛱️', '🚤'],
        'alt_bg': ['[P]', '[Y]', '[U]', '[B]'],
        'ground_color': Colors.GOLD,
        'speed_mult': 1.1
    },
    'montaña': {
        'name': 'Pirineos',
        'ground_char': '▲',
        'bg_elements': ['🏔️', '🌲', '🦅', '⛰️'],
        'alt_bg': ['[M]', '[A]', '[E]', '[R]'],
        'ground_color': Colors.NATURAL_GREEN,
        'speed_mult': 0.9
    },
    'campo': {
        'name': 'Campos de España',
        'ground_char': '≈',
        'bg_elements': ['🌻', '🌾', '🐄', '🏡'],
        'alt_bg': ['[F]', '[G]', '[C]', '[H]'],
        'ground_color': Colors.NATURAL_GREEN,
        'speed_mult': 1.0
    }
}

# Power-ups especiales
POWERUPS = {
    'invincible': {
        'art': ['⭐'],
        'alt_art': ['[*]'],
        'duration': 300,
        'name': 'Invencibilidad'
    },
    'magnet': {
        'art': ['🧲'],
        'alt_art': ['[M]'],
        'duration': 400,
        'name': 'Imán de Comida'
    },
    'double': {
        'art': ['x2'],
        'alt_art': ['x2'],
        'duration': 350,
        'name': 'Puntos x2'
    },
    'slow': {
        'art': ['⏱️'],
        'alt_art': ['[T]'],
        'duration': 250,
        'name': 'Tiempo Lento'
    }
}

# Partículas y efectos
PARTICLE_CHARS = ['✦', '✧', '★', '☆', '·', '•', '○', '◦', '+', '*']
SPARKLE_CHARS = ['✨', '💫', '⭐', '🌟']

# ═══════════════════════════════════════════════════════════════════════════════
# CLASES DE DATOS
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class Particle:
    x: float
    y: float
    vx: float
    vy: float
    char: str
    life: int
    color: int
    gravity: bool = True

@dataclass
class BackgroundElement:
    x: float
    y: int
    char: str
    speed: float
    layer: int  # 0=lejos, 1=medio, 2=cerca

@dataclass
class Collectible:
    x: float
    y: float
    type: str
    category: str  # 'natural', 'bad', 'powerup'
    collected: bool = False
    float_offset: float = 0.0

@dataclass
class Obstacle:
    x: float
    y: float
    type: str
    passed: bool = False

@dataclass
class FloatingText:
    x: float
    y: float
    text: str
    color: int
    life: int
    vy: float = -0.3

@dataclass
class Dog:
    x: float
    y: float
    vy: float = 0.0
    state: str = 'running'  # running, jumping, sliding, hurt, happy
    health: int = 100
    max_health: int = 100
    energy: int = 100
    score: int = 0
    combo: int = 0
    combo_timer: int = 0
    invincible: int = 0
    magnet: int = 0
    double_points: int = 0
    slow_time: int = 0
    animation_frame: int = 0
    animation_timer: int = 0
    hurt_timer: int = 0
    jump_count: int = 0
    max_jumps: int = 2  # Doble salto

# ═══════════════════════════════════════════════════════════════════════════════
# CLASE PRINCIPAL DEL JUEGO
# ═══════════════════════════════════════════════════════════════════════════════

class DogfyRunner:
    def __init__(self, stdscr):
        self.stdscr = stdscr
        self.setup_curses()

        self.height, self.width = stdscr.getmaxyx()
        self.ground_y = self.height - 8

        # Estado del juego
        self.dog = Dog(x=15, y=self.ground_y - 5)
        self.game_speed = 1.0
        self.distance = 0
        self.frame = 0
        self.game_over = False
        self.paused = False
        self.high_score = 0
        self.meals_delivered = 0

        # Bioma actual
        self.current_biome = 'barcelona'
        self.biome_distance = 0
        self.biome_change_distance = 1000

        # Listas de objetos
        self.particles: List[Particle] = []
        self.bg_elements: List[BackgroundElement] = []
        self.collectibles: List[Collectible] = []
        self.obstacles: List[Obstacle] = []
        self.floating_texts: List[FloatingText] = []

        # Nubes y decoración
        self.clouds: List[Dict] = []
        self.ground_tiles: List[Dict] = []

        # Trail del perro
        self.trail: List[Tuple[float, float, int]] = []

        # Estadísticas
        self.stats = {
            'ingredients_collected': 0,
            'bad_food_avoided': 0,
            'max_combo': 0,
            'jumps': 0,
            'slides': 0,
            'powerups_used': 0
        }

        # Detectar soporte de emojis
        self.use_emoji = self.detect_emoji_support()

        self.init_background()
        self.init_ground()

    def detect_emoji_support(self) -> bool:
        """Detectar si la terminal soporta emojis"""
        # Intentar detectar por el entorno
        term = os.environ.get('TERM', '')
        lang = os.environ.get('LANG', '')

        # Asumir soporte si UTF-8 está presente
        if 'UTF-8' in lang or 'utf-8' in lang:
            return True
        if 'xterm' in term or 'screen' in term:
            return True
        return False

    def setup_curses(self):
        """Configurar colores de curses - Paleta Dogfy Diet"""
        curses.start_color()
        curses.use_default_colors()
        curses.curs_set(0)
        self.stdscr.nodelay(True)
        self.stdscr.keypad(True)

        # Colores Dogfy Diet
        # Nota: curses tiene colores limitados, usamos los más cercanos
        curses.init_pair(Colors.DOGFY_ORANGE.value, curses.COLOR_YELLOW, -1)  # Naranja -> Amarillo
        curses.init_pair(Colors.DOGFY_WHITE.value, curses.COLOR_WHITE, -1)
        curses.init_pair(Colors.NATURAL_GREEN.value, curses.COLOR_GREEN, -1)
        curses.init_pair(Colors.BAD_FOOD.value, curses.COLOR_RED, -1)
        curses.init_pair(Colors.GROUND.value, curses.COLOR_YELLOW, -1)
        curses.init_pair(Colors.SKY.value, curses.COLOR_CYAN, -1)
        curses.init_pair(Colors.GOLD.value, curses.COLOR_YELLOW, -1)
        curses.init_pair(Colors.HEALTH.value, curses.COLOR_GREEN, -1)
        curses.init_pair(Colors.UI_DARK.value, curses.COLOR_WHITE, -1)
        curses.init_pair(Colors.BONE.value, curses.COLOR_WHITE, -1)

        # Si soporta más colores, usar colores personalizados
        if curses.can_change_color() and curses.COLORS >= 256:
            try:
                # #ee6948 = RGB(238, 105, 72)
                curses.init_color(20, int(238/255*1000), int(105/255*1000), int(72/255*1000))
                curses.init_pair(Colors.DOGFY_ORANGE.value, 20, -1)
            except:
                pass

    def init_background(self):
        """Inicializar elementos de fondo parallax"""
        # Nubes en diferentes capas
        for i in range(8):
            self.clouds.append({
                'x': random.randint(0, self.width),
                'y': random.randint(2, 8),
                'speed': random.uniform(0.1, 0.3),
                'type': random.choice(['small', 'medium', 'large']),
                'layer': random.randint(0, 2)
            })

        # Elementos de fondo del bioma
        for i in range(15):
            layer = random.randint(0, 2)
            self.bg_elements.append(BackgroundElement(
                x=random.randint(0, self.width * 2),
                y=self.ground_y - 2 - layer * 3,
                char=self.get_biome_element(),
                speed=0.2 + layer * 0.2,
                layer=layer
            ))

    def get_biome_element(self) -> str:
        """Obtener elemento de fondo según bioma"""
        biome = BIOMES[self.current_biome]
        if self.use_emoji:
            return random.choice(biome['bg_elements'])
        return random.choice(biome['alt_bg'])

    def init_ground(self):
        """Inicializar tiles del suelo"""
        for i in range(self.width + 20):
            self.ground_tiles.append({
                'x': i,
                'char': BIOMES[self.current_biome]['ground_char'],
                'variation': random.choice(['', '·', '.', ','])
            })

    def get_cloud_art(self, cloud_type: str) -> List[str]:
        """Arte ASCII de nubes"""
        clouds = {
            'small': ['  ☁  '],
            'medium': ['  .--.  ', ' (    ) ', '  `--´  '],
            'large': ['   .---.   ', '  (     )  ', ' (       ) ', '  `-----´  ']
        }
        return clouds.get(cloud_type, clouds['small'])

    def spawn_collectible(self):
        """Generar coleccionable"""
        if random.random() < 0.03:  # 3% por frame
            # Decidir tipo
            rand = random.random()
            if rand < 0.6:  # 60% ingredientes naturales
                item_type = random.choice(list(NATURAL_INGREDIENTS.keys()))
                category = 'natural'
                # Caja Dogfy es más rara
                if item_type == 'dogfy_box' and random.random() > 0.1:
                    item_type = random.choice(list(NATURAL_INGREDIENTS.keys())[:-1])
            elif rand < 0.8:  # 20% comida mala
                item_type = random.choice(list(BAD_FOOD.keys()))
                category = 'bad'
            else:  # 20% powerups
                item_type = random.choice(list(POWERUPS.keys()))
                category = 'powerup'

            # Posición Y variable
            y_options = [
                self.ground_y - 6,   # Suelo
                self.ground_y - 12,  # Medio
                self.ground_y - 18,  # Alto
            ]

            self.collectibles.append(Collectible(
                x=self.width + 5,
                y=random.choice(y_options),
                type=item_type,
                category=category,
                float_offset=random.uniform(0, math.pi * 2)
            ))

    def spawn_obstacle(self):
        """Generar obstáculo"""
        if random.random() < 0.015 * self.game_speed:  # Más frecuente con velocidad
            obs_type = random.choice(list(OBSTACLES.keys()))
            obs_info = OBSTACLES[obs_type]

            y = self.ground_y - obs_info['height']
            if obs_info.get('flying'):
                y = self.ground_y - 15  # Pájaros vuelan alto

            self.obstacles.append(Obstacle(
                x=self.width + 5,
                y=y,
                type=obs_type
            ))

    def create_particles(self, x: float, y: float, count: int, color: int,
                        spread: float = 1.0, chars: List[str] = None):
        """Crear efecto de partículas"""
        if chars is None:
            chars = PARTICLE_CHARS

        for _ in range(count):
            angle = random.uniform(0, math.pi * 2)
            speed = random.uniform(0.5, 2.0) * spread
            self.particles.append(Particle(
                x=x,
                y=y,
                vx=math.cos(angle) * speed,
                vy=math.sin(angle) * speed - 1,
                char=random.choice(chars),
                life=random.randint(10, 25),
                color=color
            ))

    def create_floating_text(self, x: float, y: float, text: str, color: int):
        """Crear texto flotante"""
        self.floating_texts.append(FloatingText(
            x=x, y=y, text=text, color=color, life=40
        ))

    def handle_input(self) -> bool:
        """Procesar entrada del jugador"""
        try:
            key = self.stdscr.getch()
        except:
            return True

        if key == ord('q') or key == 27:
            return False
        elif key == ord('p'):
            self.paused = not self.paused
        elif key == ord('r') and self.game_over:
            self.restart_game()
            return True

        if self.paused or self.game_over:
            return True

        # Saltar (espacio, W, flecha arriba)
        if key in [ord(' '), ord('w'), curses.KEY_UP]:
            self.try_jump()

        # Deslizarse (S, flecha abajo)
        elif key in [ord('s'), curses.KEY_DOWN]:
            self.try_slide()

        return True

    def try_jump(self):
        """Intentar saltar"""
        if self.dog.state == 'sliding':
            self.dog.state = 'running'

        if self.dog.jump_count < self.dog.max_jumps:
            self.dog.vy = -2.0 if self.dog.jump_count == 0 else -1.5
            self.dog.state = 'jumping'
            self.dog.jump_count += 1
            self.stats['jumps'] += 1

            # Partículas de salto
            self.create_particles(
                self.dog.x + 6, self.dog.y + 5,
                8, Colors.DOGFY_ORANGE.value,
                spread=0.5
            )

    def try_slide(self):
        """Intentar deslizarse"""
        if self.dog.state != 'jumping' and self.dog.y >= self.ground_y - 5:
            self.dog.state = 'sliding'
            self.stats['slides'] += 1

    def update(self):
        """Actualizar estado del juego"""
        if self.paused or self.game_over:
            return

        self.frame += 1

        # Velocidad del juego aumenta con la distancia
        time_mult = 0.5 if self.dog.slow_time > 0 else 1.0
        biome_mult = BIOMES[self.current_biome]['speed_mult']
        self.game_speed = min(3.0, 1.0 + self.distance / 5000) * biome_mult * time_mult

        # Actualizar distancia
        self.distance += self.game_speed * 2

        # Cambiar bioma
        self.biome_distance += self.game_speed * 2
        if self.biome_distance >= self.biome_change_distance:
            self.change_biome()

        # Actualizar perro
        self.update_dog()

        # Actualizar elementos
        self.update_background()
        self.update_collectibles()
        self.update_obstacles()
        self.update_particles()
        self.update_floating_texts()

        # Spawn de elementos
        self.spawn_collectible()
        self.spawn_obstacle()

        # Actualizar timers
        self.update_timers()

        # Verificar colisiones
        self.check_collisions()

        # Verificar game over
        if self.dog.health <= 0:
            self.game_over = True
            if self.dog.score > self.high_score:
                self.high_score = self.dog.score

    def update_dog(self):
        """Actualizar física y animación del perro"""
        # Gravedad
        if self.dog.state == 'jumping' or self.dog.y < self.ground_y - 5:
            self.dog.vy += 0.15  # Gravedad
            self.dog.y += self.dog.vy

            # Aterrizar
            if self.dog.y >= self.ground_y - 5:
                self.dog.y = self.ground_y - 5
                self.dog.vy = 0
                self.dog.state = 'running'
                self.dog.jump_count = 0

                # Partículas de aterrizaje
                self.create_particles(
                    self.dog.x + 6, self.dog.y + 5,
                    5, Colors.GROUND.value,
                    spread=0.3
                )

        # Terminar slide después de un tiempo
        if self.dog.state == 'sliding':
            self.dog.animation_timer += 1
            if self.dog.animation_timer > 30:
                self.dog.state = 'running'
                self.dog.animation_timer = 0

        # Actualizar animación de correr
        if self.dog.state == 'running':
            self.dog.animation_timer += 1
            if self.dog.animation_timer >= 8:
                self.dog.animation_timer = 0
                self.dog.animation_frame = (self.dog.animation_frame + 1) % len(DOG_RUN_FRAMES)

        # Timer de daño
        if self.dog.hurt_timer > 0:
            self.dog.hurt_timer -= 1

        # Combo timer
        if self.dog.combo_timer > 0:
            self.dog.combo_timer -= 1
        else:
            self.dog.combo = 0

        # Trail del perro
        if self.frame % 3 == 0:
            self.trail.append((self.dog.x + 6, self.dog.y + 2, 10))
        self.trail = [(x, y, life - 1) for x, y, life in self.trail if life > 0]

    def update_timers(self):
        """Actualizar timers de powerups"""
        if self.dog.invincible > 0:
            self.dog.invincible -= 1
        if self.dog.magnet > 0:
            self.dog.magnet -= 1
        if self.dog.double_points > 0:
            self.dog.double_points -= 1
        if self.dog.slow_time > 0:
            self.dog.slow_time -= 1

    def update_background(self):
        """Actualizar fondo parallax"""
        # Nubes
        for cloud in self.clouds:
            cloud['x'] -= cloud['speed'] * self.game_speed
            if cloud['x'] < -15:
                cloud['x'] = self.width + random.randint(10, 30)
                cloud['y'] = random.randint(2, 8)

        # Elementos de fondo
        for elem in self.bg_elements:
            elem.x -= elem.speed * self.game_speed
            if elem.x < -5:
                elem.x = self.width + random.randint(10, 50)
                elem.char = self.get_biome_element()

        # Suelo
        for tile in self.ground_tiles:
            tile['x'] -= self.game_speed

        # Reciclar tiles del suelo
        while self.ground_tiles and self.ground_tiles[0]['x'] < -1:
            old_tile = self.ground_tiles.pop(0)
            last_x = self.ground_tiles[-1]['x'] if self.ground_tiles else 0
            self.ground_tiles.append({
                'x': last_x + 1,
                'char': BIOMES[self.current_biome]['ground_char'],
                'variation': random.choice(['', '·', '.', ','])
            })

    def update_collectibles(self):
        """Actualizar coleccionables"""
        for item in self.collectibles[:]:
            item.x -= self.game_speed * 1.5
            item.float_offset += 0.1

            # Efecto imán
            if self.dog.magnet > 0 and item.category == 'natural':
                dx = self.dog.x + 6 - item.x
                dy = self.dog.y + 2 - item.y
                dist = math.sqrt(dx*dx + dy*dy)
                if dist < 50 and dist > 0:
                    item.x += dx / dist * 3
                    item.y += dy / dist * 3

            # Eliminar fuera de pantalla
            if item.x < -10:
                self.collectibles.remove(item)

    def update_obstacles(self):
        """Actualizar obstáculos"""
        for obs in self.obstacles[:]:
            obs.x -= self.game_speed * 1.5

            # Eliminar fuera de pantalla
            if obs.x < -15:
                if not obs.passed:
                    self.stats['bad_food_avoided'] += 1
                self.obstacles.remove(obs)

    def update_particles(self):
        """Actualizar partículas"""
        for particle in self.particles[:]:
            particle.x += particle.vx
            if particle.gravity:
                particle.vy += 0.1
            particle.y += particle.vy
            particle.life -= 1

            if particle.life <= 0 or particle.y > self.height:
                self.particles.remove(particle)

    def update_floating_texts(self):
        """Actualizar textos flotantes"""
        for text in self.floating_texts[:]:
            text.y += text.vy
            text.life -= 1
            if text.life <= 0:
                self.floating_texts.remove(text)

    def change_biome(self):
        """Cambiar al siguiente bioma"""
        biomes = list(BIOMES.keys())
        current_idx = biomes.index(self.current_biome)
        self.current_biome = biomes[(current_idx + 1) % len(biomes)]
        self.biome_distance = 0

        # Mostrar mensaje
        biome_name = BIOMES[self.current_biome]['name']
        self.create_floating_text(
            self.width // 2 - len(biome_name) // 2,
            10,
            f"¡Bienvenido a {biome_name}!",
            Colors.DOGFY_ORANGE.value
        )

    def check_collisions(self):
        """Verificar colisiones"""
        # Hitbox del perro (ajustada según estado)
        if self.dog.state == 'sliding':
            dog_rect = (self.dog.x + 2, self.dog.y + 3, 10, 2)
        else:
            dog_rect = (self.dog.x + 2, self.dog.y + 1, 8, 4)

        # Colisiones con coleccionables
        for item in self.collectibles[:]:
            if item.collected:
                continue

            item_rect = (item.x, item.y + math.sin(item.float_offset) * 0.5, 2, 2)

            if self.rect_collision(dog_rect, item_rect):
                item.collected = True
                self.collectibles.remove(item)
                self.collect_item(item)

        # Colisiones con obstáculos
        if self.dog.invincible <= 0 and self.dog.hurt_timer <= 0:
            for obs in self.obstacles:
                obs_info = OBSTACLES[obs.type]
                obs_rect = (obs.x, obs.y, obs_info['width'], obs_info['height'])

                if self.rect_collision(dog_rect, obs_rect):
                    self.dog_hit(15)
                    obs.passed = True

    def rect_collision(self, r1: Tuple, r2: Tuple) -> bool:
        """Detectar colisión entre rectángulos"""
        x1, y1, w1, h1 = r1
        x2, y2, w2, h2 = r2
        return (x1 < x2 + w2 and x1 + w1 > x2 and
                y1 < y2 + h2 and y1 + h1 > y2)

    def collect_item(self, item: Collectible):
        """Recoger un item"""
        if item.category == 'natural':
            info = NATURAL_INGREDIENTS[item.type]
            points = info['points']
            if self.dog.double_points > 0:
                points *= 2

            # Combo
            self.dog.combo += 1
            self.dog.combo_timer = 60
            combo_mult = 1 + min(self.dog.combo * 0.1, 2.0)
            points = int(points * combo_mult)

            self.dog.score += points
            self.dog.health = min(self.dog.max_health, self.dog.health + info['health'])
            self.stats['ingredients_collected'] += 1

            if self.dog.combo > self.stats['max_combo']:
                self.stats['max_combo'] = self.dog.combo

            # Efectos
            color = Colors.NATURAL_GREEN.value
            self.create_particles(item.x, item.y, 12, color)
            self.create_floating_text(item.x, item.y - 2, f"+{points}", color)

            # Caja Dogfy especial
            if item.type == 'dogfy_box':
                self.meals_delivered += 1
                self.create_particles(item.x, item.y, 30, Colors.DOGFY_ORANGE.value,
                                     spread=2.0, chars=SPARKLE_CHARS if self.use_emoji else PARTICLE_CHARS)
                self.create_floating_text(item.x - 5, item.y - 4, "¡DOGFY DIET!", Colors.DOGFY_ORANGE.value)

        elif item.category == 'bad':
            if self.dog.invincible <= 0:
                info = BAD_FOOD[item.type]
                self.dog_hit(info['damage'])

        elif item.category == 'powerup':
            info = POWERUPS[item.type]
            self.stats['powerups_used'] += 1

            if item.type == 'invincible':
                self.dog.invincible = info['duration']
            elif item.type == 'magnet':
                self.dog.magnet = info['duration']
            elif item.type == 'double':
                self.dog.double_points = info['duration']
            elif item.type == 'slow':
                self.dog.slow_time = info['duration']

            self.create_particles(item.x, item.y, 20, Colors.GOLD.value,
                                 spread=1.5, chars=SPARKLE_CHARS if self.use_emoji else PARTICLE_CHARS)
            self.create_floating_text(item.x - 3, item.y - 2, info['name'], Colors.GOLD.value)

    def dog_hit(self, damage: int):
        """El perro recibe daño"""
        self.dog.health -= damage
        self.dog.hurt_timer = 30
        self.dog.combo = 0
        self.dog.state = 'hurt' if self.dog.state != 'jumping' else self.dog.state

        self.create_particles(self.dog.x + 6, self.dog.y + 2, 15, Colors.BAD_FOOD.value)
        self.create_floating_text(self.dog.x, self.dog.y - 2, f"-{damage}", Colors.BAD_FOOD.value)

    def draw(self):
        """Renderizar el juego"""
        self.stdscr.erase()

        # Dibujar cielo (gradiente simulado)
        self.draw_sky()

        # Dibujar nubes
        self.draw_clouds()

        # Dibujar elementos de fondo
        self.draw_background_elements()

        # Dibujar suelo
        self.draw_ground()

        # Dibujar trail del perro
        self.draw_trail()

        # Dibujar obstáculos
        self.draw_obstacles()

        # Dibujar coleccionables
        self.draw_collectibles()

        # Dibujar partículas
        self.draw_particles()

        # Dibujar perro
        self.draw_dog()

        # Dibujar textos flotantes
        self.draw_floating_texts()

        # Dibujar UI
        self.draw_ui()

        # Dibujar pausa o game over
        if self.paused:
            self.draw_pause_screen()
        elif self.game_over:
            self.draw_game_over()

        self.stdscr.refresh()

    def draw_sky(self):
        """Dibujar cielo con gradiente"""
        for y in range(min(self.ground_y, self.height - 1)):
            intensity = 1 - (y / self.ground_y)
            char = ' '
            if random.random() < 0.001:  # Estrellas ocasionales
                char = '·'
            try:
                self.stdscr.addstr(y, 0, char * (self.width - 1), curses.color_pair(Colors.SKY.value))
            except curses.error:
                pass

    def draw_clouds(self):
        """Dibujar nubes"""
        for cloud in self.clouds:
            cloud_art = self.get_cloud_art(cloud['type'])
            attr = curses.A_DIM if cloud['layer'] == 0 else (curses.A_NORMAL if cloud['layer'] == 1 else curses.A_BOLD)

            for i, line in enumerate(cloud_art):
                y = cloud['y'] + i
                x = int(cloud['x'])
                self.safe_addstr(y, x, line, curses.color_pair(Colors.DOGFY_WHITE.value) | attr)

    def draw_background_elements(self):
        """Dibujar elementos del fondo"""
        for elem in sorted(self.bg_elements, key=lambda e: e.layer):
            attr = curses.A_DIM if elem.layer == 0 else (curses.A_NORMAL if elem.layer == 1 else curses.A_BOLD)
            self.safe_addstr(elem.y, int(elem.x), elem.char, curses.color_pair(Colors.NATURAL_GREEN.value) | attr)

    def draw_ground(self):
        """Dibujar suelo"""
        biome = BIOMES[self.current_biome]
        color = curses.color_pair(biome['ground_color'].value)

        # Línea principal del suelo
        for y in range(self.ground_y, min(self.height - 2, self.ground_y + 5)):
            ground_line = ""
            for tile in self.ground_tiles:
                if 0 <= int(tile['x']) < self.width:
                    ground_line = biome['ground_char']
                    self.safe_addstr(y, int(tile['x']), ground_line, color | curses.A_BOLD)

        # Decoración del suelo
        for tile in self.ground_tiles:
            x = int(tile['x'])
            if 0 <= x < self.width and tile['variation']:
                self.safe_addstr(self.ground_y - 1, x, tile['variation'], color | curses.A_DIM)

    def draw_trail(self):
        """Dibujar trail del perro"""
        if self.dog.invincible > 0:
            for x, y, life in self.trail:
                alpha = life / 10
                char = '✦' if alpha > 0.5 else '·'
                self.safe_addstr(int(y), int(x), char,
                               curses.color_pair(Colors.DOGFY_ORANGE.value) | curses.A_BOLD)

    def draw_obstacles(self):
        """Dibujar obstáculos"""
        for obs in self.obstacles:
            obs_info = OBSTACLES[obs.type]
            for i, line in enumerate(obs_info['art']):
                y = int(obs.y) + i
                x = int(obs.x)
                self.safe_addstr(y, x, line, curses.color_pair(Colors.BAD_FOOD.value))

    def draw_collectibles(self):
        """Dibujar coleccionables"""
        for item in self.collectibles:
            # Efecto de flotación
            float_y = int(item.y + math.sin(item.float_offset) * 1.5)

            # Obtener arte según categoría
            if item.category == 'natural':
                info = NATURAL_INGREDIENTS[item.type]
                art = info['art'][0] if self.use_emoji else info['alt_art'][0]
                color = Colors.NATURAL_GREEN.value
            elif item.category == 'bad':
                info = BAD_FOOD[item.type]
                art = info['art'][0] if self.use_emoji else info['alt_art'][0]
                color = Colors.BAD_FOOD.value
            else:  # powerup
                info = POWERUPS[item.type]
                art = info['art'][0] if self.use_emoji else info['alt_art'][0]
                color = Colors.GOLD.value

            # Efecto de brillo para items especiales
            attr = curses.A_BOLD
            if item.type == 'dogfy_box' and self.frame % 10 < 5:
                attr |= curses.A_REVERSE

            self.safe_addstr(float_y, int(item.x), art, curses.color_pair(color) | attr)

    def draw_particles(self):
        """Dibujar partículas"""
        for particle in self.particles:
            alpha = particle.life / 25
            attr = curses.A_BOLD if alpha > 0.5 else curses.A_DIM
            self.safe_addstr(int(particle.y), int(particle.x), particle.char,
                           curses.color_pair(particle.color) | attr)

    def draw_dog(self):
        """Dibujar el perro"""
        # Seleccionar frame según estado
        if self.dog.hurt_timer > 0 and self.frame % 4 < 2:
            frames = DOG_HURT_FRAME
        elif self.dog.state == 'jumping':
            frames = DOG_JUMP_FRAME
        elif self.dog.state == 'sliding':
            frames = DOG_SLIDE_FRAME
        elif self.dog.state == 'happy':
            frames = DOG_HAPPY_FRAME
        else:
            frames = DOG_RUN_FRAMES[self.dog.animation_frame]

        # Color según estado
        if self.dog.invincible > 0:
            color = Colors.GOLD.value
            attr = curses.A_BOLD
            if self.frame % 4 < 2:
                attr |= curses.A_REVERSE
        elif self.dog.hurt_timer > 0:
            color = Colors.BAD_FOOD.value
            attr = curses.A_BOLD
        else:
            color = Colors.DOGFY_ORANGE.value
            attr = curses.A_BOLD

        # Efecto de parpadeo cuando está herido
        if self.dog.hurt_timer > 0 and self.frame % 6 < 3:
            return

        for i, line in enumerate(frames):
            y = int(self.dog.y) + i
            x = int(self.dog.x)
            self.safe_addstr(y, x, line, curses.color_pair(color) | attr)

    def draw_floating_texts(self):
        """Dibujar textos flotantes"""
        for text in self.floating_texts:
            alpha = text.life / 40
            attr = curses.A_BOLD if alpha > 0.5 else curses.A_NORMAL
            self.safe_addstr(int(text.y), int(text.x), text.text,
                           curses.color_pair(text.color) | attr)

    def draw_ui(self):
        """Dibujar interfaz de usuario"""
        # ═══════════════════════════════════════════════════════════════════════
        # BARRA SUPERIOR - Logo y puntuación
        # ═══════════════════════════════════════════════════════════════════════

        # Logo Dogfy Diet
        logo = " 🐕 DOGFY DIET " if self.use_emoji else " [D] DOGFY DIET "
        self.safe_addstr(0, 2, logo, curses.color_pair(Colors.DOGFY_ORANGE.value) | curses.A_BOLD)

        # Puntuación
        score_text = f" SCORE: {self.dog.score:,} "
        self.safe_addstr(0, len(logo) + 4, score_text,
                        curses.color_pair(Colors.DOGFY_WHITE.value) | curses.A_BOLD)

        # Combo
        if self.dog.combo > 1:
            combo_text = f" x{self.dog.combo} COMBO! "
            self.safe_addstr(0, len(logo) + len(score_text) + 6, combo_text,
                           curses.color_pair(Colors.GOLD.value) | curses.A_BOLD)

        # Distancia y bioma (derecha)
        dist_text = f" {int(self.distance)}m "
        biome_text = f" {BIOMES[self.current_biome]['name']} "
        self.safe_addstr(0, self.width - len(dist_text) - len(biome_text) - 4, biome_text,
                        curses.color_pair(Colors.NATURAL_GREEN.value))
        self.safe_addstr(0, self.width - len(dist_text) - 2, dist_text,
                        curses.color_pair(Colors.DOGFY_WHITE.value) | curses.A_BOLD)

        # ═══════════════════════════════════════════════════════════════════════
        # BARRA DE SALUD
        # ═══════════════════════════════════════════════════════════════════════

        health_bar_width = 25
        health_filled = int((self.dog.health / self.dog.max_health) * health_bar_width)
        health_empty = health_bar_width - health_filled

        health_color = Colors.HEALTH.value if self.dog.health > 30 else Colors.BAD_FOOD.value

        health_label = " ❤ " if self.use_emoji else " HP "
        health_bar = "█" * health_filled + "░" * health_empty
        health_text = f"{self.dog.health}%"

        self.safe_addstr(1, 2, health_label, curses.color_pair(health_color) | curses.A_BOLD)
        self.safe_addstr(1, 5, f"[{health_bar}]", curses.color_pair(health_color))
        self.safe_addstr(1, 8 + health_bar_width, health_text,
                        curses.color_pair(health_color) | curses.A_BOLD)

        # ═══════════════════════════════════════════════════════════════════════
        # POWER-UPS ACTIVOS
        # ═══════════════════════════════════════════════════════════════════════

        powerups_display = []
        if self.dog.invincible > 0:
            icon = "⭐" if self.use_emoji else "[*]"
            powerups_display.append(f"{icon}{self.dog.invincible // 60}s")
        if self.dog.magnet > 0:
            icon = "🧲" if self.use_emoji else "[M]"
            powerups_display.append(f"{icon}{self.dog.magnet // 60}s")
        if self.dog.double_points > 0:
            powerups_display.append(f"x2:{self.dog.double_points // 60}s")
        if self.dog.slow_time > 0:
            icon = "⏱️" if self.use_emoji else "[T]"
            powerups_display.append(f"{icon}{self.dog.slow_time // 60}s")

        if powerups_display:
            powerup_text = " | ".join(powerups_display)
            self.safe_addstr(1, self.width - len(powerup_text) - 4, powerup_text,
                           curses.color_pair(Colors.GOLD.value) | curses.A_BOLD)

        # ═══════════════════════════════════════════════════════════════════════
        # BARRA INFERIOR - Estadísticas
        # ═══════════════════════════════════════════════════════════════════════

        meals = f" Entregas Dogfy: {self.meals_delivered} "
        ingredients = f" Ingredientes: {self.stats['ingredients_collected']} "
        speed = f" Velocidad: {self.game_speed:.1f}x "

        y_bottom = self.height - 1
        self.safe_addstr(y_bottom, 2, meals, curses.color_pair(Colors.DOGFY_ORANGE.value) | curses.A_BOLD)
        self.safe_addstr(y_bottom, len(meals) + 4, ingredients, curses.color_pair(Colors.NATURAL_GREEN.value))
        self.safe_addstr(y_bottom, self.width - len(speed) - 2, speed,
                        curses.color_pair(Colors.DOGFY_WHITE.value))

    def draw_pause_screen(self):
        """Dibujar pantalla de pausa"""
        self.draw_centered_box("PAUSADO", [
            "",
            "Presiona P para continuar",
            "Q para salir",
            "",
            f"Puntuación: {self.dog.score:,}",
            f"Distancia: {int(self.distance)}m",
        ])

    def draw_game_over(self):
        """Dibujar pantalla de game over"""
        # Determinar mensaje según rendimiento
        if self.dog.score > self.high_score * 0.8:
            message = "¡Increíble! Tu perro está súper sano"
        elif self.dog.score > 5000:
            message = "¡Buen trabajo! Comida natural = perro feliz"
        else:
            message = "¡Sigue intentando! La comida natural es clave"

        lines = [
            "",
            "╔═══════════════════════════════════════╗",
            "║     TU PERRO NECESITA DESCANSAR       ║",
            "╚═══════════════════════════════════════╝",
            "",
            message,
            "",
            f"Puntuación Final: {self.dog.score:,}",
            f"Mejor Puntuación: {self.high_score:,}",
            f"Distancia: {int(self.distance)}m",
            f"Ingredientes: {self.stats['ingredients_collected']}",
            f"Combo Máximo: x{self.stats['max_combo']}",
            f"Entregas Dogfy: {self.meals_delivered}",
            "",
            "─────────────────────────────────────────",
            "",
            "R - Reiniciar    Q - Salir",
            "",
            "🐕 Dogfy Diet - Comida natural cocinada 🐕" if self.use_emoji else "Dogfy Diet - Comida natural cocinada",
        ]

        self.draw_centered_box("GAME OVER", lines)

    def draw_centered_box(self, title: str, lines: List[str]):
        """Dibujar caja centrada"""
        max_width = max(len(title), max(len(l) for l in lines if l)) + 6
        box_height = len(lines) + 4

        start_x = max(0, (self.width - max_width) // 2)
        start_y = max(0, (self.height - box_height) // 2)

        # Fondo semi-transparente (usando caracteres)
        for y in range(start_y, min(start_y + box_height, self.height - 1)):
            self.safe_addstr(y, start_x, " " * max_width,
                           curses.color_pair(Colors.UI_DARK.value) | curses.A_REVERSE)

        # Marco
        self.safe_addstr(start_y, start_x, "╔" + "═" * (max_width - 2) + "╗",
                        curses.color_pair(Colors.DOGFY_ORANGE.value) | curses.A_BOLD)
        self.safe_addstr(start_y + 1, start_x, "║" + title.center(max_width - 2) + "║",
                        curses.color_pair(Colors.DOGFY_ORANGE.value) | curses.A_BOLD)
        self.safe_addstr(start_y + 2, start_x, "╠" + "═" * (max_width - 2) + "╣",
                        curses.color_pair(Colors.DOGFY_ORANGE.value))

        for i, line in enumerate(lines):
            self.safe_addstr(start_y + 3 + i, start_x, "║" + line.center(max_width - 2) + "║",
                           curses.color_pair(Colors.DOGFY_WHITE.value))

        self.safe_addstr(start_y + box_height - 1, start_x, "╚" + "═" * (max_width - 2) + "╝",
                        curses.color_pair(Colors.DOGFY_ORANGE.value) | curses.A_BOLD)

    def safe_addstr(self, y: int, x: int, text: str, attr=0):
        """Añadir texto de forma segura"""
        try:
            if 0 <= y < self.height and 0 <= x < self.width:
                max_len = self.width - x - 1
                if max_len > 0:
                    self.stdscr.addstr(y, x, text[:max_len], attr)
        except curses.error:
            pass

    def restart_game(self):
        """Reiniciar el juego"""
        old_high_score = self.high_score
        self.__init__(self.stdscr)
        self.high_score = old_high_score

    def run(self):
        """Bucle principal del juego"""
        self.show_title_screen()

        while True:
            if not self.handle_input():
                break

            self.update()
            self.draw()

            time.sleep(1/60)  # 60 FPS

    def show_title_screen(self):
        """Pantalla de título"""
        title_art = [
            "╔═══════════════════════════════════════════════════════════════════╗",
            "║                                                                   ║",
            "║   ██████╗  ██████╗  ██████╗ ███████╗██╗   ██╗                     ║",
            "║   ██╔══██╗██╔═══██╗██╔════╝ ██╔════╝╚██╗ ██╔╝                     ║",
            "║   ██║  ██║██║   ██║██║  ███╗█████╗   ╚████╔╝                      ║",
            "║   ██║  ██║██║   ██║██║   ██║██╔══╝    ╚██╔╝                       ║",
            "║   ██████╔╝╚██████╔╝╚██████╔╝██║        ██║                        ║",
            "║   ╚═════╝  ╚═════╝  ╚═════╝ ╚═╝        ╚═╝                        ║",
            "║           ██████╗ ██╗   ██╗███╗   ██╗███╗   ██╗███████╗██████╗    ║",
            "║           ██╔══██╗██║   ██║████╗  ██║████╗  ██║██╔════╝██╔══██╗   ║",
            "║           ██████╔╝██║   ██║██╔██╗ ██║██╔██╗ ██║█████╗  ██████╔╝   ║",
            "║           ██╔══██╗██║   ██║██║╚██╗██║██║╚██╗██║██╔══╝  ██╔══██╗   ║",
            "║           ██║  ██║╚██████╔╝██║ ╚████║██║ ╚████║███████╗██║  ██║   ║",
            "║           ╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═══╝╚═╝  ╚═══╝╚══════╝╚═╝  ╚═╝   ║",
            "║                                                                   ║",
            "║              🐕 Comida Natural Cocinada Para Perros 🐕             ║",
            "║                                                                   ║",
            "╚═══════════════════════════════════════════════════════════════════╝",
        ]

        if not self.use_emoji:
            title_art[15] = "║              [D] Comida Natural Cocinada Para Perros [D]           ║"

        instructions = [
            "",
            "═══════════════════ CÓMO JUGAR ═══════════════════",
            "",
            "   ESPACIO / W / ↑   :  Saltar (doble salto!)",
            "   S / ↓             :  Deslizarse",
            "   P                 :  Pausar",
            "   Q                 :  Salir",
            "",
            "═══════════════════ OBJETIVO ═══════════════════",
            "",
            "   🍗 Recoge ingredientes naturales (+salud +puntos)" if self.use_emoji else "   [N] Recoge ingredientes naturales (+salud +puntos)",
            "   💀 Evita la comida procesada (-salud)" if self.use_emoji else "   [X] Evita la comida procesada (-salud)",
            "   📦 ¡Cajas Dogfy Diet = BONUS!" if self.use_emoji else "   [D] ¡Cajas Dogfy Diet = BONUS!",
            "   ⭐ Power-ups te dan habilidades especiales" if self.use_emoji else "   [*] Power-ups te dan habilidades especiales",
            "",
            "═══════════════════════════════════════════════════",
            "",
            "        Presiona ESPACIO para comenzar",
            "",
            "      © 2024 Dogfy Diet - Barcelona, España",
        ]

        while True:
            self.stdscr.erase()

            # Actualizar y dibujar fondo
            self.update_background()
            self.draw_sky()
            self.draw_clouds()
            self.draw_background_elements()
            self.draw_ground()

            # Título
            start_y = max(1, (self.height - len(title_art) - len(instructions)) // 2)
            for i, line in enumerate(title_art):
                x = max(0, (self.width - len(line)) // 2)
                color = Colors.DOGFY_ORANGE.value if i % 2 == 0 else Colors.DOGFY_WHITE.value
                self.safe_addstr(start_y + i, x, line, curses.color_pair(color) | curses.A_BOLD)

            # Instrucciones
            for i, line in enumerate(instructions):
                x = max(0, (self.width - len(line)) // 2)
                self.safe_addstr(start_y + len(title_art) + i, x, line,
                               curses.color_pair(Colors.DOGFY_WHITE.value))

            # Perro animado en el título
            dog_x = max(0, (self.width - 12) // 2)
            dog_y = self.ground_y - 5
            self.dog.animation_timer += 1
            if self.dog.animation_timer >= 8:
                self.dog.animation_timer = 0
                self.dog.animation_frame = (self.dog.animation_frame + 1) % len(DOG_RUN_FRAMES)

            for i, line in enumerate(DOG_RUN_FRAMES[self.dog.animation_frame]):
                self.safe_addstr(dog_y + i, dog_x, line,
                               curses.color_pair(Colors.DOGFY_ORANGE.value) | curses.A_BOLD)

            self.stdscr.refresh()

            try:
                key = self.stdscr.getch()
                if key == ord(' '):
                    break
                elif key == ord('q') or key == 27:
                    raise KeyboardInterrupt
            except:
                pass

            time.sleep(1/30)


def main(stdscr):
    game = DogfyRunner(stdscr)
    game.run()


if __name__ == "__main__":
    print("""
╔═══════════════════════════════════════════════════════════════════╗
║                                                                   ║
║                    🐕 DOGFY RUNNER 🐕                              ║
║                                                                   ║
║   Un juego de Dogfy Diet - Comida natural cocinada para perros    ║
║                                                                   ║
║   Iniciando...                                                    ║
║                                                                   ║
╚═══════════════════════════════════════════════════════════════════╝
    """)

    try:
        curses.wrapper(main)
    except KeyboardInterrupt:
        pass
    finally:
        print("""
╔═══════════════════════════════════════════════════════════════════╗
║                                                                   ║
║   ¡Gracias por jugar DOGFY RUNNER!                                ║
║                                                                   ║
║   🐕 Dogfy Diet - Comida natural cocinada para perros             ║
║   📍 Barcelona, España                                             ║
║   🌐 dogfydiet.com                                                 ║
║                                                                   ║
║   "La mejor nutrición para tu mejor amigo"                        ║
║                                                                   ║
╚═══════════════════════════════════════════════════════════════════╝
        """)
