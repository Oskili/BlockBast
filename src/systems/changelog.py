"""
In-game version history and structured release notes.
"""

CHANGELOG = [
    {
        "version": "1.4.2",
        "date": "Agosto 2026",
        "title": "Sincronización Multijugador y Detección de Salas",
        "changes": [
            ("[MEJORA]", "Permanencia en la sala tras finalizar partida para revanchas inmediatas.", (80, 220, 120)),
            ("[ARREGLO]", "Sincronización simultánea de inicio de partida para anfitrión e invitados.", (80, 220, 120)),
            ("[ARREGLO]", "Búsqueda automática de salas en red local (LAN) y misma PC.", (80, 220, 120)),
            ("[MEJORA]", "Corrección de superposición de texto en la tabla de resultados versus.", (255, 200, 50)),
            ("[MEJORA]", "Flujo limpio de desconexión y retorno a la sala con un clic.", (255, 200, 50)),
        ],
    },
    {
        "version": "1.4.1",
        "date": "Agosto 2026",
        "title": "Parche de Estabilidad y Limpieza Visual",
        "changes": [
            ("[ARREGLO]", "Solución al congelamiento de pantalla en la selección de Desafíos.", (80, 220, 120)),
            ("[MEJORA]", "Interfaz minimalista limpia: eliminación total de emojis en botones y textos.", (255, 200, 50)),
            ("[MEJORA]", "Optimización del guardado de partidas en Windows evitando bloqueos de archivo.", (255, 200, 50)),
            ("[MEJORA]", "Pantalla de victoria y derrota específica para el Modo Desafíos.", (255, 200, 50)),
            ("[SISTEMA]", "Pruebas de integración de extremo a extremo automatizadas.", (100, 180, 255)),
        ],
    },
    {
        "version": "1.4.0",
        "date": "Agosto 2026",
        "title": "Renovación Visual, Desafíos y Reroll",
        "changes": [
            ("[NUEVO]", "Modo Desafíos y Puzles con 5 niveles temáticos prediseñados.", (80, 220, 120)),
            ("[NUEVO]", "Mecánica de Reroll (Salvavidas estratégico de 1 recambio con tecla [X]).", (80, 220, 120)),
            ("[NUEVO]", "2 Nuevos Temas: 'Océano' (Bioluminiscencia) e 'Infierno' (Magma Solar).", (80, 220, 120)),
            ("[MEJORA]", "Paletas cromáticas calibradas para las 14 figuras en los 7 temas.", (255, 200, 50)),
            ("[MEJORA]", "Game Juice: Rebote físico elástico (Squash & Stretch) al soltar bloques.", (255, 200, 50)),
            ("[MEJORA]", "Glow pulsante dorado al previsualizar líneas a punto de limpiarse.", (255, 200, 50)),
            ("[MEJORA]", "Celebración cinematográfica y bonificación de Tablero Limpio (+500 pts).", (255, 200, 50)),
            ("[MEJORA]", "Escalado responsivo Fullscreen y nitidez nativa Windows High-DPI.", (255, 200, 50)),
            ("[SISTEMA]", "Registro de cambios (Changelog) interactivo integrado.", (100, 180, 255)),
        ],
    },
    {
        "version": "1.3.0",
        "date": "Julio 2026",
        "title": "Actualización Multijugador y Red",
        "changes": [
            ("[NUEVO]", "Multijugador LAN en tiempo real con autodetección de salas (UDP Broadcast).", (80, 220, 120)),
            ("[NUEVO]", "Modalidad de Partida Justa con secuencias de piezas sincronizadas (RNG Seed).", (80, 220, 120)),
            ("[MEJORA]", "Visualización en tiempo real del mini-tablero del rival durante la partida.", (255, 200, 50)),
            ("[SISTEMA]", "Manejo de red ultra-robusto sin congelamiento de hilos ni bloqueos.", (100, 180, 255)),
        ],
    },
    {
        "version": "1.2.0",
        "date": "Junio 2026",
        "title": "Expansión de Modos y Progresión",
        "changes": [
            ("[NUEVO]", "Modo Contrarreloj (120s) con bonificación de tiempo por combos.", (80, 220, 120)),
            ("[NUEVO]", "Modo Zen relajante con rescate automático inteligente.", (80, 220, 120)),
            ("[NUEVO]", "Sistema de Logros desbloqueables y Estadísticas históricas de juego.", (80, 220, 120)),
            ("[MEJORA]", "Audio procedural sintetizado con acordes dinámicos y escalas pentatónicas.", (255, 200, 50)),
        ],
    },
    {
        "version": "1.0.0",
        "date": "Mayo 2026",
        "title": "Lanzamiento Original",
        "changes": [
            ("[NUEVO]", "Mecánica principal de colocación y rotación de figuras geométricas.", (80, 220, 120)),
            ("[NUEVO]", "Sistema de combos encadenados y modo Fiebre x2.", (80, 220, 120)),
            ("[SISTEMA]", "Guardado atómico de récords y configuración en data.json.", (100, 180, 255)),
        ],
    },
]


def get_latest_version():
    return CHANGELOG[0]["version"] if CHANGELOG else "1.4.1"
