# P30A — ensayo tipográfico sobre P29A auténtica

Base ISO SHA-256: f94fe3cda8066ef6be903bb30bb07ff6f9364f937a276ba62a4e5bf9179c5c26
Destino local ISO SHA-256: ecd0984416987c578b380d610b9c6d21cd4817854334fec015f0190232ce15ab
Tamaño: 693428224 bytes. No se publica la ISO.

## Estado de esta compilación histórica
- Referencia o→p: 1 píxel calculado en las métricas y límites del glifo, aún no validado para todas las parejas por captura.
- Se retira la incidencia 03 (signo ¡) por decisión del usuario; no se altera su dibujo.
- Se prueba avance de letras basado en primer/último píxel con alfa no nula. Los acentos pueden conservar un avance mayor; no se garantiza separación exacta universal.
- La m se redujo de 11 a 10 píxeles mediante reescalado. Esto NO cumple aún el requisito de copiar la m inglesa sin deformación.
- Modelo de ancho 352 px, frente a 320. El límite de 64 bytes permanece en reflow_safe.py. No se ha ampliado la capacidad nativa ni comprobado 352 px en ejecución.
- 17 TALK del juego base: 14 grupos modificados, 4 filas eliminadas, ninguna página eliminada. DLC no actualizados; conservar P29A hasta sincronizar sus atlas.
- No hubo betatesting visual de P30A. No promover a main ni tratar como candidata definitiva.

## Archivos
build_p30a.py es el constructor histórico ejecutado en el entorno local; tiene rutas absolutas /mnt/data y requiere los módulos originales de P29A (p27/dependencias y p27/reflow_safe.py), NumPy, Pillow, g++. QA_P30A.json es su salida original. Para repetirlo, recuperar primero la ISO P29A exacta con su extractor, situar las fuentes P29A y la ISO en las rutas que especifica el constructor (o adaptarlas explícitamente), crear /mnt/data/p30a y ejecutar Python. Conservar el hash de destino como criterio de reproducción. No se han ejecutado de nuevo los archivos descargados de GitHub.

La rama P29A auténtica se conserva sin modificaciones. Esta rama documenta el ensayo P30A, no reemplaza la base estable de trabajo.
