---
title: "Snake Algorithms"
description: "Snake en C11 y SDL3 con un jugador automático que simula el siguiente bocado y comprueba si aún puede llegar hasta la cola."
blurb: "Juega a Snake o mira cómo el algoritmo busca una vía de escape antes de comer cada manzana. **Programado en C con SDL3.**"
date: 2026-01-20
---

Programé Snake en C11 para poder jugar con el teclado o ver cómo un algoritmo decide cuándo ir a por la manzana.

---

**Enlaces:** [GitHub](https://github.com/Raquezin/Snake_algorithms)

{{< screenshot src="snake.png" alt="Una serpiente verde se repliega sobre una cuadrícula oscura. La cabeza está a la izquierda y la manzana roja cerca del borde inferior." caption="El jugador automático comprueba si podrá llegar hasta la cola después de comerse la manzana." >}}

## ¿Qué pasa después del siguiente bocado?

[Este vídeo](https://youtu.be/BCpKJrGHBJA) me animó a programar un algoritmo que jugara al Snake. Lo interesante era decidir qué hacer cuando el camino más corto hasta la manzana dejaba a la serpiente encerrada por su propio cuerpo.

## Simular el siguiente movimiento

En cada turno, el algoritmo sigue tres pasos.

1. **Buscar un camino.** Una búsqueda en anchura (BFS) calcula la ruta más corta hasta la manzana y descarta las que dejarían una casilla aislada.
2. **Simular el bocado.** El algoritmo simula cómo la serpiente recorre la ruta y crece una casilla. Una segunda búsqueda comprueba si la cabeza aún puede llegar hasta la cola. Si puede, da el primer paso hacia la manzana.
3. **Ganar tiempo.** Si no hay camino hasta la manzana o falla la comprobación anterior, el algoritmo busca una ruta hasta la cola. La alarga con desvíos de dos casillas donde haya espacio. Al avanzar, la cola libera casillas que pueden abrir un camino hacia la manzana en otro turno.

## Un juego, cuatro formas de jugar

Tanto en la terminal como en una ventana de SDL3 puedes jugar con el teclado o dejar que juegue el algoritmo. Las cuatro versiones comparten las reglas de `game.c` y el jugador automático de `ai.c`. Las dos versiones gráficas también comparten el código de la ventana. Usé Claude Opus para generar las interfaces.

El cuerpo de la serpiente y las casillas pendientes de explorar en la BFS usan la misma implementación de una cola circular. En `const.h` se pueden configurar el tamaño del tablero, las dimensiones de la ventana y la velocidad de las versiones gráficas.

## Tecnologías

- **Lenguaje:** C11
- **Gráficos:** SDL3
- **Compilación:** CMake
