---
title: "FactNews (HackEurope 2026)"
description: "FactNews compara la cobertura de más de 20 medios y muestra los fragmentos que sustentan las distintas versiones de una noticia."
blurb: "Compara la cobertura de **más de 20 medios** para mostrar en qué coinciden las fuentes y qué afirmaciones están en disputa."
date: 2026-02-22
image: "projects/factnews.webp"
tags: ["vibecode"]
---

FactNews compara la cobertura de más de 20 medios para mostrar en qué coinciden, dónde discrepan y qué publicó cada uno.

---

**Enlaces:** [Devpost](https://devpost.com/software/consensus-tdv0el) · [GitHub](https://github.com/Raquezin/HackEurope26) · [LinkedIn](https://www.linkedin.com/posts/fgiraldezc_30-hours-3-cities-1000-builders-just-activity-7434889558040866816-X5C5)

## ¿En qué difieren las versiones?

Dos medios pueden coincidir en que se celebró un acto y dar cifras de asistencia distintas. Ese matiz se puede perder fácilmente al resumir la noticia.

En HackEurope, en Dublín, desarrollamos FactNews para comparar afirmaciones concretas y mostrar los fragmentos que las respaldan. Que varios medios repitan una afirmación indica cuánto se ha difundido. Por sí solo, ese consenso no demuestra que sea cierta.

{{< screenshot src="factnews.webp" alt="Prototipo del panel de noticias con resúmenes, número de fuentes y un enlace de verificación en cada tarjeta." caption="En esta primera versión, los lectores podían iniciar la verificación desde la tarjeta de cada noticia." >}}

## Encontrar los fragmentos relevantes

FactNews recoge artículos de medios como la BBC, Reuters y CNN a través de RSS. Divide cada artículo en fragmentos y usa NumPy para localizar los que tienen un significado parecido, aunque estén redactados de forma distinta.

Para evitar calcular dos veces la representación vectorial de un fragmento, el servidor la busca primero en Redis y después en un archivo NPZ local. Solo consulta la API si no la encuentra en ninguno de los dos.

## Comparar las versiones

Modelos de OpenAI, Anthropic, Google y DeepSeek analizan los fragmentos en paralelo. Un último modelo compara sus conclusiones y resume las coincidencias y discrepancias junto a los pasajes que las respaldan. Así el lector puede comprobar qué dijo cada fuente.

## Tecnologías

- **Frontend:** Next.js 16, React 19, TypeScript, Tailwind CSS 4, Zustand
- **Backend:** FastAPI, Python, Uvicorn
- **IA y Datos:** OpenAI, Anthropic, Google, DeepSeek, Redis, NumPy, canales RSS
