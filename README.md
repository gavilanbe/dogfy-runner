<div align="center">

<img src="docs/screenshots/01-title.png" alt="Dogfy Runner" width="640">

# 🐕 Dogfy Runner

**Un endless runner en la terminal: corre, salta y recoge comida natural.**

![lenguaje](https://img.shields.io/badge/Python-3.8+-3776ab?style=flat-square)
![terminal](https://img.shields.io/badge/terminal-TUI-444?style=flat-square)
![deps](https://img.shields.io/badge/curses-2e8038?style=flat-square)
![licencia](https://img.shields.io/badge/licencia-MIT-e8b050?style=flat-square)

</div>

---

## 🐕 Qué es esto

Dogfy Runner es un endless runner que se juega en la terminal: guías a un perro corriendo en arte ASCII animado mientras recoges ingredientes naturales y esquivas la comida procesada para mantenerlo sano y feliz. Cuanto más lejos llegas, más rápido va todo.

El perro puede dar un **doble salto** y **deslizarse** para evitar obstáculos, con partículas de efectos al moverse. Hay barra de salud, puntuación, contador de distancia, cajas Dogfy Diet de bonus, power-ups y estadísticas de la partida (saltos, ingredientes, entregas). Puedes pausar y reiniciar sin salir. Temática de Dogfy Diet, comida natural cocinada para perros.

## 🎮 Cómo se juega

| Tecla | Acción |
|---|---|
| `Espacio` / `W` / `↑` | Saltar (¡doble salto!) |
| `S` / `↓` | Deslizarse |
| `P` | Pausa |
| `R` | Reiniciar (al perder) |
| `Q` / `Esc` | Salir |

## 🚀 Cómo ejecutar

```bash
git clone https://github.com/gavilanbe/dogfy-runner.git
cd dogfy-runner
python3 dogfy_runner.py
```

Requiere Python 3.8+ y una terminal con soporte Unicode.

## 📸 Captura

![gameplay](docs/screenshots/02-play.png)

## 🛠️ Bajo el capó

- Python 3.8+ con la librería estándar `curses` (sin dependencias externas).
- Arte ASCII con animación del perro por frames y física de salto (doble salto + deslizamiento).
- Generación procedural de obstáculos, ingredientes, cajas bonus y power-ups.
- Sistema de puntuación, salud, distancia y velocidad creciente.

## 📦 Créditos

Parte de mi colección de juegos. Publicado por [**@gavilanbe**](https://github.com/gavilanbe).

## 📄 Licencia

[MIT](LICENSE)
