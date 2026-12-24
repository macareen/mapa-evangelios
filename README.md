# Mapa de los Evangelios

App web en español que muestra dónde pasa cada pasaje de los cuatro Evangelios, en el mapa de entonces y en el de hoy, con ocho viajes. También tiene unos cien lugares del resto de la Biblia y una comparación de los hechos que los Evangelios cuentan en lugares o momentos distintos. Es estática (`web/`), sin dependencias, y funciona sin conexión después de la primera visita.

## Verla
`python -m http.server 8099 --directory web`

## Datos
- `data/escenas.txt`: cada escena, su lugar y cómo se sabe (D lo dice el texto, I se deduce, T tradición, X sin lugar).
- `data/lugares.txt`: coordenadas, certeza (s segura, d discutida, m muy dudosa, r región) y dónde queda hoy. Incluye lugares que solo se nombran o que sirven para ubicarse.
- `data/sobre.txt`: otros nombres y descripción de cada lugar. Tiene que haber una línea por cada lugar de `lugares.txt`.
- `data/biblia.txt`: lugares de los otros libros, con pasajes. Las líneas con `+` agregan pasajes a un lugar de `lugares.txt`. El paso 3 avisa (`revisar`) si OpenBible no tiene el lugar cerca de ese versículo; no siempre es un error.
- `data/paralelos.txt`: el mismo hecho en más de un Evangelio. Cada escena conserva su propio lugar. Con título, aparece en "Comparar los Evangelios".
- `data/viajes.json`, `data/menciones.txt`, `data/lecturas-propias.json`.

Para cambiar un título, un lugar o una nota: editar `data/` y volver a correr `tools/build_data.py`.

Las distancias por camino (`km` en `web/data.js`) salen del paso 2. Los pares sin un camino razonable quedan afuera, y la página muestra solo la línea recta.

## Reconstruir (numpy, Pillow y scipy)
1. `python tools/build_map.py RAW` (alturas para los caminos, con las teselas Terrarium zoom 9 en `RAW/tiles`)
   `python tools/build_world.py RAW` (teselas Terrarium zoom 6 en `RAW/mundo`, Natural Earth 10m en `RAW/ne`)
   `python tools/build_mosaic.py RAW`: suelo, costas y textura del mosaico. `web/mosaico.js` los dibuja en el teléfono
2. `python tools/build_routes.py RAW itinere.gpkg ancient.jsonl`
3. `python tools/build_data.py RAW ancient.jsonl` (lecturas en `RAW/lect/AAAA-MM-DD.json`)

Las lecturas del día llegan hasta el 31/12/2027. Para seguir hay que bajar el año nuevo y repetir el paso 3. Siguen el calendario de Estados Unidos.

## En el teléfono
- La app busca la versión nueva cada vez que se abre con conexión, y también al volver a ella después de una hora. Sin conexión usa la última copia guardada.
- "Mis lugares" se guarda solo en ese teléfono (`mis-lugares` en localStorage): no hay cuentas ni servidor, y se pierde si se borran los datos del navegador. Los `id` de los lugares no se cambian, porque son lo que queda guardado.
- `GUIA.md`: instrucciones para mandar por WhatsApp a quien la usa por primera vez.

## Fuentes
OpenBible.info Bible Geocoding (CC BY 4.0, con datos de OpenStreetMap, ODbL); Itiner-e (CC BY 4.0, zenodo.org/records/17122148); Natural Earth; Terrain Tiles de Mapzen; Catholic Readings API (MIT); Alegreya Sans (OFL). El texto bíblico no se incluye: se enlaza a vatican.va.

## Publicar
La página está en https://macareen.github.io/mapa-evangelios/ (rama `gh-pages`, que es una copia de `web/`). Después de un commit en `main`:
`git push && git subtree push --prefix web origin gh-pages`
