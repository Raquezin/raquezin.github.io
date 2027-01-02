---
title: "Blue Lobster (HackUPC 2026)"
description: "Blue Lobster, creado en HackUPC 2026: un gemelo digital y copiloto de mantenimiento predictivo para la impresora 3D HP Metal Jet S100."
blurb: "Un gemelo digital de la impresora HP Metal Jet S100 permite revisar las lecturas previas a un fallo simulado. **Desarrollado en 36 horas.**"
date: 2026-04-26
image: "projects/blue-lobster.webp"
tags: ["vibecode"]
---

Blue Lobster simula el desgaste de una impresora 3D HP Metal Jet S100. El operador puede retroceder en la simulación para revisar las lecturas previas a una avería.

---

**Enlaces:** [Devpost](https://devpost.com/software/blue-lobster) · [GitHub](https://github.com/Raquezin/HackUPC26)

{{< screenshot src="blue-lobster.webp" alt="Modelo 3D de la HP Metal Jet S100 con una línea de tiempo debajo y un panel de alertas a la derecha." caption="La línea de tiempo permite retroceder en la simulación para revisar el estado de la impresora antes de una avería." >}}

## ¿Cuándo conviene cambiar una pieza?

Inés Dávila, Marc Altabella, Pablo Cobos y yo desarrollamos Blue Lobster en 36 horas durante HackUPC en Barcelona. Queríamos estudiar una decisión de mantenimiento. Si cambias una pieza demasiado pronto, desaprovechas parte de su vida útil. Si esperas demasiado, te arriesgas a que se averíe la impresora.

## Probar distintas estrategias de mantenimiento

Construimos un gemelo digital en PyTorch para simular el desgaste de los componentes. Así pudimos probar distintas decisiones sin dañar una impresora real. Una Deep Q-Network aprendió cuándo intervenir teniendo en cuenta el coste del mantenimiento y el riesgo de avería.

## Reconstruir una avería

Desde un panel 3D hecho con React Three Fiber, el operador puede retroceder en la simulación. Al elegir un instante, puede inspeccionar el estado de la impresora o preguntarle al asistente qué cambió antes del fallo.

El servidor de FastAPI recupera de SQLite las lecturas de los pasos seleccionados. Usamos `pytoony` para comprimir la serie temporal antes de enviársela a Gemini. Así redujimos el número de tokens y le dimos al modelo los mismos datos que el operador veía en pantalla.

## Tecnologías

- **Frontend:** Next.js 16, Tailwind CSS, React Three Fiber, Three.js
- **Backend:** FastAPI, SQLite, Google Gemini API
- **Machine Learning:** PyTorch, Deep Q-Network, tabular Q-learning
