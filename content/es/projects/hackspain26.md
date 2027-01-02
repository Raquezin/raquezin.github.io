---
title: "Anti-Ultron (HackSpain 2026)"
description: "En HackSpain Madrid creamos Anti-Ultron para detectar secuencias de acciones peligrosas en agentes de IA y avisar a la persona de guardia."
blurb: "Anti-Ultron relaciona las acciones de un agente de IA a lo largo del tiempo y llama a la persona de guardia si detecta un riesgo crítico."
date: 2026-09-20
image: "projects/anti-ultron.webp"
---

Marc Altabella, Pablo Cobo, Jon Ortega, Carlos Eduardo Domínguez y yo creamos **Anti-Ultron** para el reto de HappyRobot en [HackSpain 2026](https://hackspain.com/), que se celebró del 18 al 20 de septiembre en la Escuela Técnica Superior de Ingenieros de Telecomunicación de la UPM, en Madrid.

---

**Enlaces:** [GitHub](https://github.com/carlosedm10/agi-jev-containment)

{{< screenshot src="anti-ultron.webp" alt="Panel de AngryRobot con el grafo de actividad del agente a la izquierda y cuatro medidas de protección completadas sobre el registro de los contenedores a la derecha." caption="En este simulacro, el panel muestra el apagado del entorno aislado de Atlas y la llamada a la persona de guardia." >}}

## ¿Qué ve la persona de guardia?

Imagina que te llaman porque un agente de IA ha enviado un correo. Lo primero que querrías saber es qué ha enviado y de dónde ha sacado esa información. Una línea en el registro que diga «correo enviado» te sirve de poco.

Nuestro panel permite reproducir cuatro escenarios grabados. Al elegir uno, puedes recorrer las llamadas del agente a sus herramientas en orden cronológico, ver cómo cambió el nivel de riesgo y reconstruir la secuencia que provocó la alerta.

## ¿Cuándo suena el teléfono?

Jev evalúa la secuencia de acciones. Si el riesgo alcanza el nivel crítico, el sistema puede aislar a un agente y pedir a HappyRobot que llame a la persona de guardia. Desconectar todo el entorno requiere su autorización. En la demo simulamos el apagado para que puedas revisar la respuesta sin perder el acceso al panel.

## Cómo lo probamos

Comparamos cuatro modelos con ocho secuencias. Jev acertó tanto el intervalo de gravedad como la decisión de escalar el incidente en **los ocho casos**. Tardó **1,85 segundos de media por llamada**. En el [artículo técnico]({{< relref "blog/anti-ultron" >}}) explico los dos errores que cometió otro modelo y qué consecuencias tendría cada uno para la persona de guardia.

Usamos Python y FastAPI para el sistema de supervisión, Neo4j para el grafo de eventos y React con Vite para el panel.
