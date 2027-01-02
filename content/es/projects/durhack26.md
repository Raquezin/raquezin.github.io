---
title: "Sight (DurHack 2026)"
description: "Sight usa la cámara de un móvil, la GPU de un portátil e indicaciones de voz para ayudar a personas ciegas o con baja visión a esquivar obstáculos."
blurb: "El móvil capta el camino y el sistema avisa por voz de los obstáculos a personas ciegas o con baja visión. **Primer puesto en el reto de Accenture.**"
date: 2026-11-15
tags: ["vibecode"]
---

Sight usa la cámara de un móvil y avisos de voz para ayudar a personas ciegas o con baja visión a esquivar obstáculos.

---

**Enlaces:** [Devpost](https://devpost.com/software/sight-v3qzmw) · [GitHub](https://github.com/raquezin/durhack26)

{{< screenshot src="sight.webp" alt="Vista de un aula, mapa de profundidad y esquema del camino para esquivar una silla." caption="Sight detecta una silla delante y avisa al peatón de que se detenga y gire a la izquierda." >}}

## ¿Qué pasa si cambia el camino?

Inés Dávila, Marc Altabella y yo desarrollamos Sight en 24 horas durante DurHack 2026, en la Universidad de Durham. El usuario lleva un móvil sujeto al pecho que graba el camino y escucha las indicaciones por los auriculares.

Imagina que oyes «sigue recto» justo cuando alguien se cruza delante de ti. ¿Qué aviso debería sonar primero? ¿Qué hacemos con la indicación anterior?

## Cuándo interrumpir una indicación

**Los avisos de obstáculos** se procesan en el portátil. La GPU estima las distancias en cada fotograma e identifica los objetos que hay en el camino. Si algo bloquea el paso, Sight interrumpe la indicación y reproduce un aviso pregrabado.

**Las indicaciones para continuar** tardan más. Cuando cambia la escena, Gemini usa la imagen y las distancias para sugerir por dónde seguir. ElevenLabs convierte la sugerencia en voz. Si el usuario ya ha dejado atrás esa escena, Sight descarta la indicación.

## Qué medimos

Medimos el tiempo desde que el fotograma llegaba al portátil hasta que Sight enviaba el aviso a la salida de audio. La mediana fue de **16 ms**. La medición excluye la captura de la imagen, la transmisión al portátil y la reproducción en los auriculares.

En el [artículo técnico]({{< relref "blog/sight" >}}) detallo el cálculo de profundidad sobre el plano del suelo, el árbitro de prioridades de audio y las mediciones completas de latencia.

## Resultados

DurHack reunió a 690 participantes. Competimos en tres retos.

- **Primer puesto** en el reto de Accenture.
- **Tercer puesto** en el CTF de Qube Research & Technologies × OpenAI.
- **Finalistas en el reto de Marshall Wace**, entre los cuatro equipos seleccionados de más de 90.

## Tecnologías

- **Visión artificial** — Python, PyTorch, Depth Anything 3, RT-DETRv2, SAM 2.1 y DINOv2
- **Guía por voz** — Gemini y ElevenLabs
- **Panel y transmisión de vídeo** — React y WebSockets
