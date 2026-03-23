# GitHub Method Name Word Miner

Herramienta en Python para identificar las palabras mas utilizadas en nombres de funciones y metodos de codigo Python y Java publicado en GitHub.

La solucion esta dividida en dos componentes desacoplados:

- `miner`: obtiene repositorios desde GitHub en orden descendente de popularidad, descarga codigo fuente, extrae palabras desde nombres de funciones/metodos y las publica en un stream.
- `visualizer`: consume el stream en tiempo real, acumula frecuencias y muestra un ranking parametrizable.

La comunicacion sigue un modelo productor-consumidor usando Redis Streams.

## Ejecucion

Levantar todo el sistema:
- ejecucion con `docker compose up --build`


- Visualizer: http://localhost:8501
- Redis: puerto 6379