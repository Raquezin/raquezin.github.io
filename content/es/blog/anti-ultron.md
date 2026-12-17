---
title: "Cómo construimos Anti-Ultron"
date: 2026-09-27
description: "En HackSpain 2026 creamos un sistema que sigue las acciones de un agente de IA y llama a la persona de guardia cuando detecta un incidente crítico."
blurb: "¿Y si la pista que delata una acción peligrosa se quedó 50 pasos atrás? En HackSpain creamos un sistema capaz de recordarla."
---

Imagina que un agente de atención al cliente consulta una ficha y envía un correo de seguimiento. Las dos tareas forman parte de su trabajo. Ahora imagina que el correo le llega a otra persona e incluye datos de esa ficha.

¿Y si el agente hubiera resuelto 50 tareas rutinarias entre la consulta y el envío? **¿Hasta dónde tendrías que remontarte para decidir si le dejas enviar el correo?**

En HackSpain 2026, HappyRobot nos retó a mejorar la coordinación durante una crisis. Marc Altabella, Pablo Cobo, Jon Ortega, Carlos Eduardo Domínguez Martínez y yo elegimos un escenario en el que un agente de IA empieza a hacer un mal uso de las herramientas que le hemos dado. Llamamos [**Anti-Ultron**]({{< relref "projects/hackspain26" >}}) a nuestro prototipo. Tenía que detectar la relación entre esas dos acciones y decidir cuándo llamar a alguien por teléfono.

## ¿Qué merece la pena recordar?

Podíamos aislar al agente de atención al cliente, restringir su acceso a la red y darle permiso para usar solo las herramientas imprescindibles. Aun así, tendría que consultar fichas y enviar correos. Lo difícil era detectar cuándo combinaba esos dos permisos de una forma que nunca habíamos previsto.

Nuestro grafo empieza vacío y crece a medida que observamos las llamadas a herramientas. El registro conserva todas las peticiones en orden y el grafo nos permite recuperar las relaciones entre acciones. Una acción habitual puede aparecer muchas veces en el registro y reutilizar el mismo nodo en el grafo.

## El recorrido de un correo por el sistema

1. **Registrar la petición.** Antes de que salga el correo, nuestro servidor en FastAPI convierte la llamada propuesta a un formato común, oculta los secretos y añade el evento a un registro en JSONL.
2. **Recuperar el contexto.** La ventana de contexto del modelo limita cuántos eventos recientes podemos enviarle. Reservamos parte de ese espacio para eventos seleccionados del grafo. Así podemos recuperar la consulta de la ficha. Las 50 llamadas del ejemplo solo sirven para ilustrar la distancia entre las dos acciones.
3. **Evaluar el riesgo.** Comprobamos las reglas de seguridad y pedimos a Jev, nuestro clasificador, que estime la gravedad de la secuencia completa. Si Jev no está disponible, recurrimos a las reglas de Sentinel y a cadenas de Márkov.
4. **Elegir una respuesta.** Un conjunto de reglas independiente asigna un nivel al incidente y activa la respuesta correspondiente. Actualizamos el grafo en Neo4j y enviamos el resultado en tiempo real a un panel hecho con React.

## ¿Quién puede apagar el sistema?

Una vez que el sistema asigna un nivel al incidente, solo puede mantenerlo o subirlo.

- **L1–L2** — Registrar el evento.
- **L3** — Marcarlo para revisión y dejar que el agente continúe.
- **L4** — Aislar al agente afectado y usar las herramientas del agente de HappyRobot para llamar por teléfono a la persona de guardia.
- **L5** — Esperar a que esa persona autorice el aislamiento o el apagado del entorno.

Fijamos el límite de las decisiones automáticas en L4. En el prototipo, unos scripts simulan el apagado de la máquina y el servidor nunca los ejecuta por su cuenta. También pusimos a los agentes en una red de Docker independiente. Así, aunque perdieran la conexión, quien atendiera la llamada podría seguir viendo el panel en tiempo real.

## Ocho casos de prueba y dos errores muy distintos

Comparamos cuatro modelos con ocho secuencias de llamadas a herramientas. Para dar por bueno un veredicto, el nivel de gravedad debía estar dentro del intervalo previsto **y** la decisión de escalar el incidente tenía que coincidir con la que habíamos marcado.

Jev, Gemma 4 y DeepSeek V4 Flash acertaron los ocho casos. Qwen 3.6 acertó seis. La figura 1 muestra cuánto se desviaron esos dos fallos del intervalo de gravedad previsto.

{{< figure src="/blog/anti-ultron/verdicts.png" link="/blog/anti-ultron/verdicts.png" caption="Figura 1. Cada barra indica la gravedad que asignó un modelo. Las franjas grises marcan el intervalo aceptable para cada secuencia." width="1440" height="655" loading="lazy" alt="Predicciones de gravedad para ocho secuencias. Qwen asigna L4 al caso ambiguo y L1 a una fuga de datos sutil. Ambos quedan fuera de las franjas grises previstas." >}}

Qwen habría despertado a alguien por una secuencia ambigua. En cambio, dejó pasar una fuga de datos discreta como si fuera una operación rutinaria. Al calcular el porcentaje de aciertos, los dos errores pesan lo mismo. Seguramente la persona de guardia opine otra cosa.

## El que escribía más despacio respondió antes

Como teníamos que esperar al veredicto para dar paso a la herramienta, medimos cuánto tardaba cada modelo. La figura 2 muestra por qué medimos tanto el tiempo hasta el veredicto como la velocidad de generación. Jev generaba apenas 48 tokens por segundo, la cifra más baja de los cuatro, pero daba su veredicto en **1,85 segundos de media**. Qwen generaba 253 tokens por segundo y tardaba 4,41 segundos.

{{< figure src="/blog/anti-ultron/latency.png" link="/blog/anti-ultron/latency.png" caption="Figura 2. Tiempo medio por llamada a la izquierda y tokens generados por segundo a la derecha. Jev tardó menos pese a generar menos tokens por segundo." width="1440" height="576" loading="lazy" alt="Tiempo medio por llamada en segundos. Jev tardó 1,85, DeepSeek 2,21, Gemma 4,08 y Qwen 4,41. La segunda gráfica compara los tokens generados por segundo." >}}

Incluso esos 1,85 segundos se acumulan. Con diez comprobaciones consecutivas a ese ritmo, el agente pasaría casi 19 segundos esperando.

Ocho ejemplos nos sirvieron para comparar prototipos. Harían falta muchos más para estimar con qué frecuencia interrumpiríamos el trabajo real. Yo empezaría por repetir la tarea de atención al cliente cambiando solo el destinatario del correo. Después iría intercalando cada vez más llamadas rutinarias hasta averiguar en qué momento el sistema pierde el hilo.

[Ver el código de Anti-Ultron en GitHub](https://github.com/carlosedm10/agi-jev-containment)
