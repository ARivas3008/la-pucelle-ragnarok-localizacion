# P32H — Tipografía uniforme y contorno dorado pálido

Se sustituye la candidata de tamaños variables. Referencia visual: contorno claro de los at15–18 japoneses (ruta carmesí). Se mantienen los títulos P27G provisionales y la correspondencia comienzo/fin, sin adoptar las variantes editoriales pendientes.

| Tipo | Resolución | Encabezado | Título | Fin | Radio del borde |
|---|---|---:|---:|---:|---:|
| Comienzo | 480×170 | 27 px | 25 px | — | 0,75 px |
| Cierre | 128×64 | 11 px | 9 px | 12 px | 0,5 px |

Tamaños nominales fijos en ambas rutas, sin reducción por capítulo. Se conservan tres categorías tipográficas en los cierres. Los títulos largos se dividen en dos líneas. Fuente Noto Serif Bold como en las candidatas previas. Contorno RGB (228,211,169), #E4D3A9, inspirado en borde blanco original: expansión elíptica de la máscara a 4×, reducción BOX a resolución nativa, sin halo exterior adicional. Relleno de inicio normal RGB(117,98,64), carmesí RGB(81,55,69), cierre RGB(239,239,239). No se cambia el arte ornamental. El contorno de cierre es más fino por la escala del sprite.

QA local: 16 capas de inicio y 14 composiciones de cierre (22 apariciones históricas), 14 bases transparentes idénticas al ZIP previo, cero recortes y cero superposiciones con ornamentos. Tamaños únicos comprobados por categoría: (27,25) y (11,9,12). Correspondencia de títulos de los 14 cierres verificada. No se han encontrado los posibles cierres at12 y at18. Los fondos limpios de inicio siguen sin localizarse; no se repintan las tarjetas japonesas.

Artefacto local entregado: P32H_titulos_uniformes_dorado_palido.zip, 61 archivos, 355308 bytes, SHA-256 4daef0bb0107fb39891f041408c1ff2ff4f2789974c85d699527f58be55ac725. PNG RGBA y QA; no se publica el arte original comercial en GitHub. No es un parche binario; no se ha ejecutado PPSSPP ni modificado ISO. Pendiente resolver paleta y cuantización para preservar el contorno pálido en el motor nativo.
