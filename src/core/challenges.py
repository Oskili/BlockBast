"""
Preset puzzle and challenge levels for BlockBlast.
Each level defines an initial board layout, target goal, and rules.
"""

CHALLENGES = {
    1: {
        "id": 1,
        "name": "Nivel 1: Primera Chispa",
        "description": "Limpia al menos 2 líneas para completar el desafío.",
        "target_type": "clear_lines",
        "target_value": 2,
        "preset_cells": [
            (2, 0), (2, 1), (2, 2), (2, 4), (2, 5), (2, 6), (2, 7),
            (5, 0), (5, 1), (5, 3), (5, 4), (5, 5), (5, 6), (5, 7),
        ],
    },
    2: {
        "id": 2,
        "name": "Nivel 2: Despeje Cuadrado",
        "description": "Limpia 4 líneas aprovechando el patrón central.",
        "target_type": "clear_lines",
        "target_value": 4,
        "preset_cells": [
            (1, 0), (1, 1), (1, 2), (1, 3), (1, 5), (1, 6), (1, 7),
            (6, 0), (6, 1), (6, 2), (6, 4), (6, 5), (6, 6), (6, 7),
            (0, 1), (2, 1), (3, 1), (4, 1), (5, 1), (7, 1),
            (0, 6), (2, 6), (3, 6), (4, 6), (5, 6), (7, 6),
        ],
    },
    3: {
        "id": 3,
        "name": "Nivel 3: Combo Maestro",
        "description": "Alcanza una racha de Combo x3 o superior.",
        "target_type": "combo",
        "target_value": 3,
        "preset_cells": [
            (3, 0), (3, 1), (3, 2), (3, 3), (3, 4), (3, 5), (3, 6),
            (4, 1), (4, 2), (4, 3), (4, 4), (4, 5), (4, 6), (4, 7),
            (5, 0), (5, 1), (5, 2), (5, 4), (5, 5), (5, 6), (5, 7),
        ],
    },
    4: {
        "id": 4,
        "name": "Nivel 4: Puntuación Relámpago",
        "description": "Acumula 600 puntos resolviendo el tablero.",
        "target_type": "score",
        "target_value": 600,
        "preset_cells": [
            (0, 0), (0, 7), (7, 0), (7, 7),
            (2, 2), (2, 5), (5, 2), (5, 5),
            (3, 3), (3, 4), (4, 3), (4, 4),
        ],
    },
    5: {
        "id": 5,
        "name": "Nivel 5: Tablero Limpio",
        "description": "¡Despeja todos los bloques iniciales hasta vaciar el tablero!",
        "target_type": "all_clear",
        "target_value": 1,
        "preset_cells": [
            (3, 2), (3, 3), (3, 4), (3, 5),
            (4, 2), (4, 3), (4, 4), (4, 5),
        ],
    },
}
