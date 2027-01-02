---
title: "Cómo convertí webs de piragüismo en PalistApp"
date: 2026-10-20
description: "Scraping de nueve federaciones, limpieza de acentos rotos con 843 reglas de equivalencia y más de 155.000 resultados servidos con PostgreSQL y Go en un plan gratuito."
blurb: "¿Qué pasa cuando una simple «?» en un apellido parte la carrera de un palista en dos? Así funcionan el scraper, la fusión de duplicados y la API en Go de PalistApp."
image: "projects/palistapp.webp"
---

Imagina a una piragüista que compite en Galicia un sábado y en un campeonato nacional un mes después. En una web su apellido lleva tilde. En otra, un fallo de codificación convierte esa tilde en un signo de interrogación.

Si guardas ambas páginas tal cual en una base de datos, pasa a ser dos deportistas distintas. **¿Cómo mantienes intacto un historial de resultados cuando las fuentes no comparten identificadores, idioma ni codificación?**

Construí [**PalistApp**]({{< relref "projects/palistapp" >}}) para que palistas y entrenadores pudieran consultar sus resultados desde el móvil sin ir abriendo webs autonómicas y PDFs sueltos. En mi archivo local de 2024 a 2026 —nueve webs en total, la española y ocho autonómicas— eso suma **1.036 regatas, 28.366 salidas, 155.855 filas de resultados y 19.705 identificadores únicos de palistas**.

## Scrapear despacio porque manda Cloudflare

Las webs de las federaciones están detrás de Cloudflare. Ráfagas de unas dos peticiones por segundo provocan bloqueos largos, así que el cliente en Python (`WebRequester`) limita el ritmo a **40 peticiones por minuto por dominio** (una cada 1,5 segundos). Si aun así aparece un HTTP `429`, pausa ese dominio al menos **600 segundos** —o lo que pida `Retry-After`— y lo bloquea para el resto de la ejecución tras tres `429` seguidos.

Cuando hay errores de conexión o timeouts, el cliente también puede recurrir a una petición directa por IP manteniendo la cabecera `Host` original.

Repasar todo cada día sería inútil, así que cada pasada usa dos ventanas móviles:

- **Últimos 7 días y próximos 7 días** — refresca resultados recientes y recoge horarios y listas de salida futuros.
- **Últimos 30 días** — rescata salidas cuyos resultados se publican con retraso.

El bucle principal adapta el descanso al calendario de competición. De lunes a jueves duerme 24 horas. El viernes espera hasta el sábado por la mañana. El fin de semana, cuando hay regatas de verdad, se ejecuta **cada hora** y manda la salida de consola por Telegram.

El HTML también tiene sus manías. Varias webs añaden un parámetro `?token=` que cambia en cada visita, así que lo elimino antes de usar la URL como clave. Además, se traducen 14 abreviaturas de estado (`ELI`, `DSQ`, `DNS`, `DNF`, `VOL`, `QFA`, etc.), se recortan las diferencias con `+` en los tiempos y se expanden las etiquetas de barco dragón `[Ti]` y `[Ta]` a `[Timonel]` y `[Tambor]`.

## Cuando una «?» parte un nombre en dos

Lo difícil no fue leer el HTML, sino decidir si dos cadenas representaban a la misma persona o al mismo club.

La clave de cada palista es `(normalizar(nombre), normalizar(club))`, donde `normalizar` quita tildes con `unidecode`, pasa a mayúsculas y colapsa espacios. Incluir el club en la clave es una decisión consciente: evita mezclar a dos personas con el mismo nombre de clubes distintos, aunque implica que un cambio de club crea un segundo perfil.

Aun dentro del mismo club, las tildes dan guerra. De las **843 reglas** de `iguales_nombre.txt`, **841 contienen un «?»**. Un script auxiliar agrupa los deportistas por club, compara los nombres con `?` frente a los nombres limpios de ese mismo club usando `difflib.SequenceMatcher` y propone coincidencias con un **umbral de 0,8** siempre que ambas cadenas midan exactamente lo mismo. Con los clubes pasa lo contrario: `iguales_club.txt` tiene **196 líneas** (347 alias con `=`), pero solo 10 incluyen `?`. La mayoría son variaciones de nombre entre federaciones.

Ambos archivos alimentan un diccionario que resuelve cadenas de forma transitiva (`A = B`, `B = C` lleva `A` directo a `C`) con un conjunto de visitados para evitar ciclos. Si al editar esas tablas aparecen palistas duplicados, el cargador se niega a seguir hasta que ejecuto `fusionar_palistas.py`:

1. Agrupa los IDs duplicados en todos los años a la vez y se queda con el **ID numérico más bajo** como canónico.
2. Prefiere el nombre visible que no contenga `?`.
3. Reescribe `salidas.json` y `resultados.csv`, eliminando filas repetidas por `(id_salida, ids_palista)`.
4. Genera un `fusion_palistas.sql` con el `DELETE` de los IDs antiguos para ejecutar *después* de reinsertar todos los años en PostgreSQL.

## No entra nada roto en PostgreSQL

Antes de cargar un año en la base de datos, `verificar_integridad` lanza **10 comprobaciones** sobre los archivos locales:

- Enlaces duplicados en regatas o salidas.
- Salidas que apuntan a una regata inexistente o cuyo ID en la URL no coincide con el de su regata.
- Listas de salida o resultados que referencian un palista o una salida inexistente.
- Filas de resultados duplicadas por `(id_salida, ids_palista)`.
- Historiales de palista que apuntan a una salida inexistente.
- Unicidad global de `_id` entre regatas, salidas y palistas, y que el máximo no supere el contador compartido.

Si cualquiera de esas comprobaciones falla, el bucle diario cancela la inserción en PostgreSQL y avisa por Telegram. Estas invariantes y los casos raros del parser están cubiertos por **1.716 líneas de tests en pytest** repartidas en cinco archivos.

## Una columna array y cuatro idiomas

PostgreSQL tiene cuatro tablas: `regatas`, `salidas`, `palistas` y `resultados`. Como hay embarcaciones de equipo (K2, K4 o barcos dragón de 12 personas), `resultados` guarda la tripulación en un `ids_palista INT[]` con `(id_salida, ids_palista)` como clave primaria. Si una salida todavía no tiene tiempos publicados, se cargan las filas desde la lista de salida para que la prueba ya sea visible.

En cada actualización, `regatas`, `salidas` y `palistas` entran con `ON CONFLICT DO UPDATE`, mientras que para las salidas modificadas se borran y reinsertan sus filas de `resultados`.

La API es un servicio pequeño en Go 1.26 con Gin y `pgx/v5`. Expone seis rutas bajo `/api/v1` (más `HEAD /ping`), restringe CORS a `https://www.palistapp.com`, pagina de **15 en 15** y construye consultas SQL dinámicas parametrizadas. No hay caché de respuestas: solo un pool `pgxpool` con un minuto de espera máxima de inactividad.

Un problema muy propio del deporte en España es la mezcla de idiomas. Cada federación nombra la misma disciplina en castellano, gallego, catalán o euskera: `"Aguas Tranquilas"`, `"Augas Tranquilas"`, `"Aigües Tranquil les"` y `"Ur Lasaiak"` son lo mismo. En lugar de machacar el texto original, la API agrupa **12 disciplinas canónicas** y busca sus variantes con `disciplina ILIKE ANY(ARRAY[...])`. Los nombres de la tripulación se resuelven en línea con `UNNEST(resultados.ids_palista)`, y el endpoint de fecha devuelve las dos regatas más cercanas ordenando por `ABS(EXTRACT(EPOCH FROM (fecha - $1)))`.

## Lo que medí y lo que descubrí al releer el código

En el plan gratuito de Render, [PalistApp](https://www.palistapp.com) atendió **más de 100.000 peticiones en sus primeros cuatro días**. No guardé registros de latencia por percentiles de la API en Go, así que no puedo dar un p50 ni un p99: solo que el objetivo eran respuestas por debajo de 100 ms.

Al revisar las consultas SQL para escribir esto también salió un fallo real: el esquema crea un **índice GIN** sobre `resultados.ids_palista`, pero la consulta de historial filtra con `$1 = ANY(resultados.ids_palista)`. En PostgreSQL, la clase de operadores GIN acelera la contención con `@>` (`resultados.ids_palista @> ARRAY[$1]`), no `ANY(...)`. Cambiar esa línea es una mejora sencilla pendiente para el próximo despliegue.

Si rehiciera el modelo de identidad desde cero, separaría el club de la persona para que cambiar de equipo no partiera una trayectoria en dos; aunque antes habría que resolver los homónimos sin depender de un número de licencia federativa.
