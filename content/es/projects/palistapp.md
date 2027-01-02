---
title: "PalistApp"
description: "Cómo reuní los resultados del piragüismo español en PalistApp para consultar el historial de cada palista con Go, PostgreSQL y React."
weight: 1
blurb: "Permite comparar resultados de regatas españolas entre temporadas. La web recibió **más de 100.000 solicitudes en sus primeros cuatro días**."
date: 2025-04-10
---

Quería saber cómo habían evolucionado mis tiempos a lo largo de varias temporadas. Para averiguarlo tenía que localizar los resultados de cada regata, abrir un PDF y buscar mi nombre. Creé PalistApp para que palistas y entrenadores pudiéramos consultar todo ese historial en un solo sitio.

---

**Enlaces:** [Web](https://www.palistapp.com)

{{< screenshot src="palistapp.webp" alt="Pantalla de inicio de PalistApp con accesos a Palistas, Regatas y Créditos." caption="Busca a un palista para consultar su trayectoria o elige una regata para comparar resultados." >}}

## Un mismo palista, dos fichas

Basta una errata en un apellido para que los resultados de un palista acaben repartidos entre dos fichas. Con un identificador duplicado puede pasar lo contrario y que se mezclen los tiempos de dos personas. En ambos casos, la comparación entre temporadas deja de ser fiable.

Escribí un programa para recopilar los resultados publicados en varias fuentes. Antes de cargarlos en PostgreSQL, unifiqué los formatos de fecha, corregí las variaciones en los nombres y comprobé si había identificadores duplicados.

## Del archivo a la orilla del río

En una regata quiero consultar los resultados desde el móvil. En casa quizá quiera comparar diez años de competiciones. Esos dos usos guiaron las decisiones técnicas.

- **PostgreSQL** almacena las relaciones entre palistas, pruebas y resultados. Añadí índices para agilizar las consultas que abarcan varias temporadas.
- **Go** es el lenguaje que elegí para la API de resultados. Mi objetivo era responder en menos de 100 ms con el plan gratuito de Render.
- **React y TypeScript** son la base de la interfaz. Diseñé las tablas para que los tiempos y los puestos se leyeran bien en el móvil.

## Los primeros cuatro días

PalistApp procesó **más de 100.000 solicitudes** en sus primeros cuatro días con ese plan gratuito. La han utilizado palistas, entrenadores y la federación española de piragüismo para consultar resultados.

En el [artículo técnico]({{< relref "blog/palistapp" >}}) detallo el scraper, las 843 reglas de equivalencia de nombres, las comprobaciones de integridad y la API en Go.
