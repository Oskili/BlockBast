"""
Vibrant, high-contrast visual themes with tailored piece color palettes.
Each theme is designed with color harmony, saturation balance, and crisp visibility.
"""

THEMES = {
    "classic": {
        "name": "Clásico",
        "bg": (22, 24, 35),
        "board_bg": (35, 38, 52),
        "board_border": (75, 85, 120),
        "empty_cell": (28, 30, 42),
        "text": (245, 245, 250),
        "highlight": (255, 215, 0),
        "pieces": {
            "dot": (255, 215, 0),       # Oro Real
            "line2": (0, 230, 230),      # Cian Aguamarina
            "line3": (30, 180, 255),     # Azul Cielo
            "I": (0, 135, 255),          # Zafiro Intenso
            "line5": (65, 95, 255),      # Índigo Real
            "O": (255, 225, 45),         # Limón Brillante
            "sq3": (255, 140, 20),       # Ámbar Fuego
            "L": (255, 115, 0),          # Mandarina
            "J": (110, 110, 255),        # Bígaro
            "T": (175, 75, 255),         # Amatista
            "S": (0, 225, 115),          # Esmeralda Menta
            "Z": (255, 65, 75),          # Rubí Carmesí
            "corner2": (255, 115, 175),  # Rosa Coral
            "corner3": (220, 45, 130),   # Granate Magenta
        },
    },
    "neon": {
        "name": "Neón",
        "bg": (6, 6, 14),
        "board_bg": (14, 14, 26),
        "board_border": (0, 255, 170),
        "empty_cell": (10, 10, 20),
        "text": (255, 255, 255),
        "highlight": (0, 255, 220),
        "pieces": {
            "dot": (255, 255, 0),       # Amarillo Láser
            "line2": (0, 255, 255),      # Cian Eléctrico
            "line3": (0, 215, 255),      # Azul Neón
            "I": (0, 165, 255),          # Láser Cobalto
            "line5": (140, 60, 255),     # Plasma Púrpura
            "O": (170, 255, 0),          # Lima Radioactiva
            "sq3": (255, 110, 0),        # Naranja Eléctrico
            "L": (255, 70, 20),          # Coral Hiper
            "J": (70, 110, 255),         # Índigo Láser
            "T": (255, 0, 230),          # Magenta Láser
            "S": (0, 255, 120),          # Verde Tóxico
            "Z": (255, 30, 80),          # Rojo Neón
            "corner2": (255, 0, 165),    # Rosa Neón
            "corner3": (195, 0, 255),    # Ultravioleta
        },
    },
    "cyberpunk": {
        "name": "Cyberpunk",
        "bg": (14, 8, 24),
        "board_bg": (26, 14, 40),
        "board_border": (255, 0, 135),
        "empty_cell": (18, 10, 30),
        "text": (255, 235, 255),
        "highlight": (255, 0, 190),
        "pieces": {
            "dot": (255, 230, 20),       # Cyber Gold
            "line2": (0, 240, 255),      # Glitch Cyan
            "line3": (40, 185, 255),     # Hologram Blue
            "I": (0, 235, 190),          # Matrix Turquoise
            "line5": (155, 40, 255),     # Night City Violet
            "O": (50, 255, 135),         # Acid Green
            "sq3": (255, 95, 10),        # Synthwave Orange
            "L": (255, 60, 40),          # Flare Red
            "J": (95, 75, 255),          # Neon Indigo
            "T": (255, 0, 145),          # Hot Fuchsia
            "S": (130, 255, 0),          # Biohazard Lime
            "Z": (255, 35, 75),          # Cyber Crimson
            "corner2": (255, 25, 185),   # Glitch Pink
            "corner3": (180, 25, 255),   # Cyber Purple
        },
    },
    "pastel": {
        "name": "Pastel",
        "bg": (28, 30, 42),
        "board_bg": (42, 45, 60),
        "board_border": (170, 185, 225),
        "empty_cell": (34, 36, 48),
        "text": (245, 248, 255),
        "highlight": (255, 195, 160),
        "pieces": {
            "dot": (255, 230, 140),      # Crema Vainilla
            "line2": (125, 235, 215),    # Menta Suave
            "line3": (145, 215, 255),    # Azul Pastel
            "I": (155, 190, 255),        # Bígaro Bebé
            "line5": (180, 165, 250),    # Niebla Lavanda
            "O": (175, 240, 145),        # Pistacho Dulce
            "sq3": (255, 180, 135),      # Sorbete Melocotón
            "L": (255, 165, 125),        # Albaricoque Suave
            "J": (160, 175, 250),        # Hortensia Pastel
            "T": (220, 165, 250),        # Macaron Lavanda
            "S": (145, 235, 180),        # Espuma Marina
            "Z": (255, 150, 170),        # Fresa con Nata
            "corner2": (255, 165, 210),  # Algodón de Azúcar
            "corner3": (230, 150, 230),  # Malvavisco Violeta
        },
    },
    "dark": {
        "name": "Oscuro",
        "bg": (8, 8, 14),
        "board_bg": (18, 18, 28),
        "board_border": (65, 70, 95),
        "empty_cell": (12, 12, 20),
        "text": (215, 220, 235),
        "highlight": (255, 190, 50),
        "pieces": {
            "dot": (245, 195, 45),       # Ámbar Luminoso
            "line2": (40, 205, 225),     # Cian Hielo
            "line3": (35, 160, 230),     # Azul Zafiro
            "I": (40, 135, 240),         # Cobalto Profundo
            "line5": (80, 90, 225),      # Índigo Oscuro
            "O": (220, 220, 45),         # Oro Lima
            "sq3": (235, 120, 30),       # Bronce Fuego
            "L": (230, 100, 25),         # Naranja Ascua
            "J": (100, 100, 230),        # Violeta Medianoche
            "T": (170, 75, 235),         # Amatista Nocturna
            "S": (35, 210, 115),         # Jade Luminoso
            "Z": (240, 65, 75),          # Carmesí Oscuro
            "corner2": (230, 100, 160),  # Cuarzo Rosa
            "corner3": (190, 55, 145),   # Orquídea Profunda
        },
    },
    "ocean": {
        "name": "Océano",
        "bg": (6, 16, 30),
        "board_bg": (14, 28, 50),
        "board_border": (0, 210, 225),
        "empty_cell": (10, 22, 40),
        "text": (235, 245, 255),
        "highlight": (0, 245, 220),
        "pieces": {
            "dot": (255, 215, 60),       # Estrella de Mar
            "line2": (0, 245, 220),      # Aqua Bioluminiscente
            "line3": (0, 210, 240),      # Turquesa Tropical
            "I": (0, 170, 255),          # Azul Laguna
            "line5": (35, 95, 250),      # Fosa Abisal
            "O": (230, 245, 65),         # Anémona Dorada
            "sq3": (255, 130, 50),       # Coral Naranja
            "L": (255, 105, 65),         # Coral Solar
            "J": (65, 125, 255),         # Azul Pacífico
            "T": (165, 90, 255),         # Medusa Violeta
            "S": (25, 235, 145),         # Alga Marina
            "Z": (255, 70, 100),         # Coral Rojo
            "corner2": (255, 125, 185),  # Perla Rosa
            "corner3": (215, 45, 155),   # Sirena Magenta
        },
    },
    "inferno": {
        "name": "Infierno",
        "bg": (22, 10, 10),
        "board_bg": (40, 16, 16),
        "board_border": (255, 85, 20),
        "empty_cell": (28, 12, 12),
        "text": (255, 240, 230),
        "highlight": (255, 140, 20),
        "pieces": {
            "dot": (255, 225, 0),        # Oro Solar
            "line2": (255, 245, 160),    # Llama Blanca
            "line3": (255, 185, 0),      # Ámbar Ígneo
            "I": (255, 125, 0),          # Mandarina Fundida
            "line5": (235, 55, 15),      # Magma Volcánico
            "O": (255, 240, 45),         # Fuego Solar
            "sq3": (255, 95, 20),        # Lava Ardiente
            "L": (255, 75, 0),           # Tormenta de Fuego
            "J": (185, 55, 255),         # Supernova Violeta
            "T": (225, 45, 205),         # Plasma Fucsia
            "S": (165, 255, 35),         # Fuego de Dragón
            "Z": (255, 35, 55),          # Carmesí Infernal
            "corner2": (255, 45, 135),   # Llamarada Rosa
            "corner3": (195, 30, 80),    # Ascua de Obsidiana
        },
    },
}


def get_theme(name):
    return THEMES.get(name, THEMES["classic"])
