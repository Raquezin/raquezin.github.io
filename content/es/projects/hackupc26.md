---
title: "Blue Lobster (HackUPC 2026)"
description: "Blue Lobster, creado en HackUPC 2026: un gemelo digital y copiloto de mantenimiento predictivo para la impresora 3D HP Metal Jet S100."
blurb: "Un gemelo digital de la impresora HP Metal Jet S100 permite revisar las lecturas previas a un fallo simulado. **Desarrollado en 36 horas.**"
date: 2026-04-26
tags: ["vibecode"]
---

Un sistema de mantenimiento predictivo y Co-Piloto Digital para la impresora 3D HP Metal Jet S100.

---

**Enlaces:** [Devpost](https://devpost.com/software/blue-lobster) · [GitHub](https://github.com/Raquezin/HackUPC26)

## Resumen

Inés Dávila, Marc Altabella, Pablo Cobos y yo construimos Blue Lobster en 36 horas durante HackUPC en Barcelona. El gemelo digital simula el desgaste de los componentes de la impresora 3D HP Metal Jet S100. Desde el panel, un operador puede revisar las lecturas previas a un fallo y preguntarle al copiloto qué ocurrió.

## Arquitectura del Sistema

El proyecto está estructurado en tres capas integradas para manejar telemetría de máquinas complejas y razonamiento de mantenimiento:

- **Física y Machine Learning:** En lugar de depender de una máquina física, construimos un gemelo digital usando PyTorch que simula la degradación de componentes críticos. Un agente Deep Q-Network (DQN) aprende estrategias de mantenimiento equilibrando los costos de intervención contra los riesgos de falla.
- **Backend del Co-Piloto Digital:** Una aplicación FastAPI que sirve de puente entre la base de datos y la IA. Utiliza Google Gemini como agente de diagnóstico, estrictamente anclado a instantes específicos de la base de datos. La telemetría de series temporales se comprime usando `pytoony` para optimizar el uso de tokens.
- **Frontend Interactivo 3D:** Un panel construido con Next.js App Router y Tailwind CSS que proporciona la interfaz para el operador. Cuenta con un gemelo digital 3D construido con React Three Fiber, permitiendo a los usuarios retroceder o avanzar en el tiempo, inspeccionar fallos de hardware e interactuar con el copiloto de IA flotante.

## Tecnologías

- **Frontend:** Next.js 16, Tailwind CSS, React Three Fiber, Three.js
- **Backend:** FastAPI, SQLite, Google Gemini API
- **Machine Learning:** PyTorch, Deep Q-Network, tabular Q-learning
