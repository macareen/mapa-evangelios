# Mapa de la Biblia

App web en español que muestra dónde pasa cada pasaje de la Biblia, del Génesis al Apocalipsis, en el mapa de entonces y en el de hoy, con ocho viajes. También tiene un buscador con los lugares de toda la Biblia (más de mil), "Mis lugares" para guardar los que interesan, y una comparación de los hechos que los Evangelios cuentan en lugares o momentos distintos. Es estática (`web/`), sin dependencias, y funciona sin conexión después de la primera visita.

## Verla
`python -m http.server 8099 --directory web`

## Datos
- `data/escenas.txt` (Evangelios), `escenas-at1.txt` a `-at4.txt`, `escenas-sal.txt` y `escenas-nt.txt` (el resto, en el orden de El Libro del Pueblo de Dios): cada escena, su lugar y cómo se sabe (D lo dice el texto, I se deduce, T tradición, X sin lugar).
- `data/lugares.txt`: coordenadas, certeza (s segura, d discutida, m muy dudosa, r región) y dónde queda hoy. Incluye lugares que solo se nombran o que sirven para ubicarse.
- `data/sobre.txt`: otros nombres y descripción de cada lugar. Tiene que haber una línea por cada lugar de `lugares.txt`.
- `data/biblia.txt`: lugares de los otros libros, con pasajes. Las líneas con `+` agregan pasajes a un lugar de `lugares.txt`. El paso 3 avisa (`revisar`) si OpenBible no tiene el lugar cerca de ese versículo; no siempre es un error.
- `data/paralelos.txt`: el mismo hecho en más de un Evangelio. Cada escena conserva su propio lugar. Con título, aparece en "Comparar los Evangelios".
- `data/nombres.txt`: el nombre en castellano de cada lugar de OpenBible, otros nombres y qué es. `=id` es otro nombre de un lugar de `lugares.txt` o `biblia.txt`; `>id`, de otra línea del mismo archivo.
- `data/otros.txt`: lugares que OpenBible no tiene, de Tobías, Judit y Macabeos. Coordenadas vacías: no se sabe dónde quedaba.
- `data/hoy.txt`: nombres actuales en castellano. `=id` reemplaza el texto entero de "Hoy".
- `data/citas.txt`: dónde se nombra cada lugar, con la numeración de El Libro del Pueblo de Dios. Sale de `tools/citas.py`; no se edita a mano. `data/citas-no.txt` saca las coincidencias falsas (personas y palabras comunes).
- `data/lecturas.txt`: el Evangelio de cada día, según el calendario litúrgico de la Conferencia Episcopal Argentina. Sale de `tools/lecturas.py`; no se edita a mano. Si una memoria solo sugiere lecturas propias ("optativas"), va primero la de la feria. Las otras lecturas que se pueden elegir ese día van después, con su nombre, y aparecen como botones en el inicio.
- `data/lecturas-propias.json`: las otras misas de Navidad.
- `data/anclas.txt`: de cada capítulo, su página en vatican.va, cuántos versículos tiene y la marca de cada uno, para que "Leer" abra justo ahí. Sale de `tools/anclas.py`; no se edita a mano.
- `data/viajes.json`, `data/menciones.txt`.

Para cambiar un título, un lugar o una nota: editar `data/` y volver a correr `tools/build_data.py`.

Si cambian los nombres, antes hay que rehacer las citas: `python tools/citas.py ancient.jsonl CARPETA > data/citas.txt`. `CARPETA` tiene las páginas del texto publicado en vatican.va, más `books.json` (libro, capítulo y archivo). El texto tiene derechos de autor: se usa para controlar las citas y no se guarda en el repositorio.

`tools/nuevos.py` arma los lugares de `nombres.txt` y `otros.txt`. Necesita `RAW/ne/paises.json` (países de Natural Earth 10m, con `NAME_ES`).

Las distancias por camino (`km` en `web/data.js`) salen del paso 2. Los pares sin un camino razonable quedan afuera, y la página muestra solo la línea recta.

## Reconstruir (numpy, Pillow y scipy)
1. `python tools/build_map.py RAW` (alturas para los caminos, con las teselas Terrarium zoom 9 en `RAW/tiles`)
   `python tools/build_world.py RAW` (teselas Terrarium zoom 6 en `RAW/mundo`, Natural Earth 10m en `RAW/ne`)
   `python tools/build_mosaic.py RAW`: suelo, costas y textura del mosaico. `web/mosaico.js` los dibuja en el teléfono
2. `python tools/build_routes.py RAW itinere.gpkg ancient.jsonl`
3. `python tools/build_data.py RAW ancient.jsonl`

Las lecturas del día llegan hasta el 31/12/2027. Siguen el calendario de la Argentina. Para seguir: bajar el PDF del año nuevo (`https://curas.com.ar/Calendario/Calendario_litúrgico_AAAA_para_la_Argentina.pdf`), pasarlo a texto con `pdftotext -layout`, correr `python tools/lecturas.py 2027.txt 2028.txt > data/lecturas.txt` y repetir el paso 3.

## En el teléfono
- La app busca la versión nueva cada vez que se abre con conexión, y también al volver a ella después de una hora. Sin conexión usa la última copia guardada.
- "Mis lugares" se guarda solo en ese teléfono (`mis-lugares` en localStorage): no hay cuentas ni servidor, y se pierde si se borran los datos del navegador. Los `id` de los lugares no se cambian, porque son lo que queda guardado.
- "Tamaño de la letra" (abajo, en el inicio y en "Acerca de este mapa") agranda todo, también los nombres del mapa. Se guarda en ese teléfono.
- `GUIA.md`: instrucciones para mandar por WhatsApp a quien la usa por primera vez.

## Accesibilidad
Cada pantalla se revisa con axe-core (dequelabs/axe-core, MPL-2.0), con letra normal y muy grande, a 360 px de ancho. axe-core no se publica con la app. El mapa no se recorre con teclado: todos los lugares están también en "Buscar lugar".

El ícono sale de `python tools/icono.py > icono.svg`; los PNG de `web/` son capturas de ese SVG a 512 y 192 px.

## Autoría
© 2026 macareen. Se puede usar, copiar y adaptar, nombrando a quien la hizo: el código con licencia MIT (`LICENSE`), los textos y dibujos propios con CC BY 4.0 (`LICENSE-TEXTOS.md`). Los datos de las fuentes conservan sus licencias.

## Fuentes
OpenBible.info Bible Geocoding (CC BY 4.0, con datos de OpenStreetMap, ODbL); Itiner-e (CC BY 4.0, zenodo.org/records/17122148); Natural Earth; Terrain Tiles de Mapzen; Calendario litúrgico de la Conferencia Episcopal Argentina (solo las citas); Alegreya Sans (OFL). El texto bíblico no se incluye: se enlaza a vatican.va y, para el Evangelio del día, a Vatican News.

## Publicar
La página está en https://macareen.github.io/mapa-evangelios/ (rama `gh-pages`, que es una copia de `web/`). Después de un commit en `main`:
`git push && git subtree push --prefix web origin gh-pages`
