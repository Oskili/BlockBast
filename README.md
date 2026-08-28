# Block Blast (Python / Pygame)

Juego estilo puzle de bloques modular desarrollado con Python y Pygame.

## Requisitos e Instalación

1. Clonar o descargar el repositorio.
2. Crear un entorno virtual e instalar dependencias:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Ejecución

```bash
python main.py
```

## Controles

- **Ratón (Click Izquierdo + Arrastrar)**: Seleccionar y colocar piezas en el tablero.
- **Ratón (Click Derecho) / `R` / `ESPACIO`**: Rotar pieza en la bandeja o mientras se arrastra.
- **`F11`**: Alternar pantalla completa.
- **`ESC`**: Pausar / Reanudar la partida.
- **`M`**: Silenciar o activar efectos de sonido y música.

## Características Principales

- **Multijugador Online / LAN en Tiempo Real (Contrarreloj 120s)**:
  - Juega simultáneamente contra un rival por red local o internet.
  - **Mini-Tablero del Rival en Vivo**: Observa las jugadas, combos y puntaje de tu oponente en tiempo real en tu pantalla.
  - Opciones de **Crear Sala (Host)** compartiendo tu IP o **Unirse a Sala**.
- **Ghost Clear Preview**: Resaltado pulsante de las líneas que se van a destruir antes de soltar la pieza.
- **Audio Dinámico Pentatónico**: Escala armónica ascendente a medida que encadenas combos.
- **Modo Fiebre (Fever Mode x2)**: A partir de Combo x4, se activa un multiplicador doble de puntos y borde ardiente.
- **5 Temas Visuales**: Clásico, Oscuro, Neón, Cyberpunk y Pastel.
