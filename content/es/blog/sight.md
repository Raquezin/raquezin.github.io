---
title: "Por qué le pusimos a Sight un bucle de 16 ms y una salida de emergencia de 5 segundos"
date: 2026-11-16
description: "En DurHack 2026 dividimos la navegación por voz para personas ciegas o con baja visión en un bucle local de profundidad y un modelo en la nube que descarta respuestas tardías."
blurb: "¿Qué pasa si un modelo en la nube dice «sigue recto» un segundo después de que alguien se cruce? Así funcionan la prioridad de audio y las latencias reales de Sight."
image: "projects/sight.webp"
---

Imagina caminar por un pasillo con auriculares mientras una aplicación describe el camino. Un modelo de visión en la nube tarda un segundo entero en responder y, justo antes de que suene la frase, una silla o una persona se cruza delante.

¿Qué debería pasar con la instrucción que ya viene de camino al oído? **¿Y cuánto margen real hay para avisar de un obstáculo antes de que sea tarde para frenar?**

En DurHack 2026, en la Universidad de Durham, Inés Dávila, Marc Altabella y yo construimos [**Sight**]({{< relref "projects/durhack26" >}}) en 24 horas. Un móvil sujeto al pecho envía vídeo a la GPU de un portátil, que devuelve indicaciones por voz. Conseguimos el primer puesto en el reto de Accenture, el tercer puesto en el CTF de Qube Research & Technologies × OpenAI y llegamos a la final de Marshall Wace (4 equipos de más de 90) entre 690 participantes.

## Dos velocidades, porque la física no espera a una API

En nuestro presupuesto de latencia (`docs/latency-budget.md`) fijamos un **límite estricto de 300 ms** desde la captura hasta la primera muestra de audio: 20 ms por debajo de los 320 ms que reportan Gao et al. (2025) para sistemas vestibles de evitación de obstáculos. Eso también descartó el Bluetooth: el códec SBC añade por sí solo unos 220 ms de media (entre 150 y 800 ms en A2DP), así que diseñamos pensando en auriculares con cable.

Ninguna llamada a la nube cabe de forma fiable en 300 ms, así que partimos Sight en dos caminos separados dentro de una arquitectura hexagonal (las pruebas de `tests/architecture/` vigilan las reglas de importación, un máximo de 300 líneas por archivo Python y cero comentarios ni docstrings):

1. **Bucle local de peligros y dirección.** Corre en una GPU portátil RTX 5070 Ti (`da3metric-large` sobre `fastforks`, `mode="kernels"`, lado largo 504, con 0,63 GiB asignados y un pico de 0,78 GiB). Cada fotograma se reduce a una rejilla de 3×15 (45 zonas). Sin red.
2. **Bucle asíncrono en la nube.** Envía un JPEG y la geometría de las zonas a Gemini (`gemini-3.5-flash-lite`) para obtener contexto y etiquetas de objetos, y sintetiza la voz con ElevenLabs (`eleven_flash_v2_5`).

## Reducir un mapa de profundidad a 45 números fiables

Quedarse con el mínimo absoluto de un mapa de profundidad dispara falsas alarmas cada vez que aparece un píxel ruidoso en un borde o en el suelo.

En `zones.py`, Sight primero ajusta el plano del suelo en cada fotograma muestreando 24 filas del 55 % inferior (`FLOOR_TOP = 0.45`), toma el percentil 90 de profundidad de cada fila y vota pares de filas cuya inclinación (`-20°` a `40°`) y altura de montaje (`0,75×`–`1,35×`) sean físicamente plausibles. Todo lo que caiga más allá del `90 %` de la distancia esperada al suelo se descarta.

En cada una de las 45 zonas se ignoran píxeles más allá de 10 m, se marca la zona como no válida si tiene menos del 25 % de píxeles útiles (en lugar de darla por despejada) y se usa el **percentil 5** en vez del mínimo. La calibración importó más de lo previsto: con nuestro ángulo horizontal inicial de `70°`, todas las distancias salían un 20–25 % cortas. Al pasar a `58°` (la cámara gran angular de un iPhone en vertical), el error frente a cinta métrica en 480×640 fue de **+11,8 % a 1 m, −3,5 % a 2 m y +7,1 % a 3 m**.

La regla de peligro vigila el pasillo central (`0,4 m` de semiancho). Emite `CAUTION` por debajo de `3,0 m` y `STOP` por debajo de `1,5 m`, pero solo cuando **2 fotogramas consecutivos** coinciden. Cuando salta `STOP`, `escape()` elige izquierda o derecha según el hueco máximo y acumulado de cada lado, con histéresis para no oscilar entre ambos.

## Interrumpir primero y descartar lo que llega tarde

Todo el audio pasa por `SpeechArbiter`, que ordena los mensajes con tres prioridades enteras: `HAZARD (0)`, `GUIDANCE (1)` y `DESCRIPTION (2)`. Gana el número más bajo.

- **Interrupción con contador de generación.** Si llega un peligro mientras ElevenLabs está sonando o recibiendo fragmentos, el árbitro llama a `sink.interrupt()`, incrementa `_generation` bajo un candado y la corrutina de streaming se corta en cuanto detecta el cambio.
- **Cero síntesis en los avisos.** Las 15 frases fijas (`"Stop."`, `"Stop. Turn left."`, `"Road crossing ahead. Stop."`, etc.) más `"Continue for 0..9 metres."` —25 en total— están pregrabadas en caché. Además, cualquier frase nueva que devuelve ElevenLabs se guarda en memoria tras sonar una vez. Los enfriamientos evitan repeticiones (`2,0 s` para peligros, `5,0 s` para guía).
- **Doble filtro de caducidad para la nube.** Solo hay una petición a Gemini en vuelo a la vez, separada al menos `2,0 s` si cambia ≥ 20 % de las zonas en un factor `1,25×` (o cada `8,0 s` si no cambia), y se cancela a los `5,0 s`. Cuando llega una respuesta, `still_valid()` la descarta si ≥ 40 % de las zonas han cambiado en `1,6×` desde la captura, y `permits()` comprueba que la geometría *actual* siga permitiendo esa maniobra.
- **Bloqueo por paso de peatones.** Si las etiquetas detectan un cruce, Sight silencia `"Keep going straight."` y `"Path is clear."` durante **12 segundos**, aunque la profundidad parezca despejada.

## Qué midieron realmente las pruebas

Cada fotograma se marca con `time.monotonic_ns()` al llegar y cada etapa se registra en `LatencyTrace`. Estos son los resultados en la RTX 5070 Ti Laptop en noviembre de 2026:

| Etapa | p50 | p95 | p99 / máx |
| --- | --- | --- | --- |
| Percepción (10 min tapada, 17.779 frames, 0 perdidos) | 14,99 ms | 15,45 ms | 15,66 ms |
| Percepción (paseo en bucle 150 s, nube real) | 15,32 ms | 15,90 ms | 16,25 ms |
| Aviso de peligro (bucle 150 s, 43 clips) | 15,91 ms | 16,37 ms | 22,10 ms |
| `age_ms` de peligro (móvil en vivo, 47 clips) | 17 ms | 18 ms | 37 ms máx |
| `age_ms` de peligro (vídeo en replay, 41 clips) | 16 ms | 16 ms | 22 ms máx |
| ElevenLabs `eleven_flash_v2_5` (20 frases, stream HTTP) | 192 ms | 206 ms | 206 ms |
| Gemini `gemini-3.5-flash-lite` (12 frames nuevos) | 1.037 ms | 11,4 s | — |

El dato de Gemini nos enseñó a desconfiar de las demos en bucle. Con un paseo grabado de 10,7 segundos repetido durante 150 segundos, Gemini respondía en **784 ms p50 / 941 ms p95 / 1.018 ms p99**, una cifra engañosa porque veía las mismas imágenes una y otra vez. Con **12 fotogramas nuevos** (prueba G2), el p50 subió a 1.037 ms y el p95 se disparó a **11,4 segundos**, fallando nuestro límite de 700 ms p50 (solo el 42 % bajó de 1,0 s). En ElevenLabs, mantener abierto el stream HTTP fue más rápido que abrir un WebSocket por frase (192 / 206 / 206 ms frente a 248 / 272 / 380 ms). En la prueba en bucle de 150 segundos, la etapa `tts` ni siquiera tuvo muestras porque todas las respuestas coincidieron con las 25 frases en caché.

También hicimos dos simulacros de fallo en la nube: con Gemini devolviendo HTTP `429` durante 60 segundos, Sight emitió 17 avisos de peligro en ≤ 17 ms y 11 indicaciones locales sin caerse. Arrancado en un espacio de red vacío durante 45 segundos (con la caché ya en disco), emitió 12 avisos en ≤ 20 ms y 9 indicaciones locales.

## Lo que el cronómetro no midió

Nuestras cifras empiezan cuando el fotograma **llega** al portátil y terminan cuando el audio **se entrega** a la salida. La exposición de la cámara, la compresión JPEG y subida desde el móvil y el retardo del DAC al auricular quedan fuera. Preparamos una prueba con un LED y cámara lenta para medir ese desfase y restarlo del límite de 300 ms (`deadline_offset_ns`), pero no dio tiempo a ejecutarla en el hackathon. Tampoco probamos un corte de red a mitad de sesión ni hicimos pruebas reales con peatones ciegos: es un prototipo de 24 horas, no una ayuda médica.

[Ver el código de Sight en GitHub](https://github.com/raquezin/durhack26)
