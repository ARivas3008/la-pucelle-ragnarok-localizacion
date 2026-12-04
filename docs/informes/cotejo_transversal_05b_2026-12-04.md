# Quinta pasada transversal — lote B (2026-12-04)

Base: 4f581def28e2144d834e67f2d616e9b51c16997a. Continuación del lote A. 34 nuevas parejas armonizadas en las tablas de objetos y acciones.

| Recurso | Antes | Armonizadas | Restantes |
|---|---:|---:|---:|
| kis.dat | 145 | 10 | 135 |
| ritem.dat | 117 | 12 | 105 |
| com.dat | 99 | 12 | 87 |

Acumulado quinta pasada: 94 parejas y 97 grupos editados. Diferencias restantes en las cinco tablas: 577. Se conserva skill.dat (1 diferencia) y magic.dat (249). Se deja el nombre けうけ剣 sin armonizar por incertidumbre sobre su juego de palabras; se recupera su descripción de espada maldita. Se preserva Excálibur (grafía española) frente a Excalibur, pendiente de decisión terminológica. No se deducen efectos mecánicos de las descripciones.

## Cambios exactos

| ID | Anterior | Revisado | Fuente |
|---|---|---|---|
| 13153 | Puño machote | Puño ardiente | DLC_00/kis.dat, grupo 348, offset 3116 |
| 13154 | Rebosa poder viril. | Su puño alberga llamas y aumenta el ataque. | DLC_00/kis.dat, grupo 349, offset 3137 |
| 13156 | Es potente y también te deja bien afeitado. | Una espada maldita tan horrenda que da miedo hablar de ella. | DLC_00/kis.dat, grupo 351, offset 3285 |
| 13158 | Una espada con el poder de Odín. | Imbuida del poder del dios del viento. ¡Menuda espada! | DLC_00/kis.dat, grupo 353, offset 3433 |
| 13160 | Una espada con el poder de Thor. | Imbuida del poder del dios del trueno. ¡Menuda espada! | DLC_00/kis.dat, grupo 355, offset 3581 |
| 13162 | Un ejemplar de flora desértica. | Artesanía del desierto hecha de cactus. | DLC_00/kis.dat, grupo 357, offset 3729 |
| 13164 | Vuelve a quien la usa muy poderoso, pero también muy tonto. | Una espada mágica potentísima, pero quien la empuña se vuelve tonto. | DLC_00/kis.dat, grupo 359, offset 3877 |
| 13166 | Aumenta muchísimo el poder de quien la usa. | Una pieza legendaria que mejora mucho los atributos. | DLC_00/kis.dat, grupo 361, offset 4025 |
| 13168 | Una espada que empuñó alguien importante. | Una espada que perteneció a alguien muy importante. | DLC_00/kis.dat, grupo 363, offset 4173 |
| 13170 | Una espada que utilizó cierto príncipe o arquero. | Una espada que empuñó cierto príncipe. | DLC_00/kis.dat, grupo 365, offset 4321 |
| 14354 | Sospechoso | Crecepelo | DLC_00/ritem.dat, grupo 1506, offset 1760 |
| 14355 | Aquí hay algo raro. | Huele a timo. | DLC_00/ritem.dat, grupo 1507, offset 1773 |
| 14356 | De oferta | De venta por catálogo | DLC_00/ritem.dat, grupo 1508, offset 1852 |
| 14357 | ¡Como lo anuncian en televisión! | Suele venderse por catálogo. | DLC_00/ritem.dat, grupo 1509, offset 1865 |
| 14358 | Barato | Económico | DLC_00/ritem.dat, grupo 1510, offset 1944 |
| 14359 | ¿Una ganga? | Es bastante barato. | DLC_00/ritem.dat, grupo 1511, offset 1957 |
| 14360 | Desvelador | Buenos días | DLC_00/ritem.dat, grupo 1512, offset 2036 |
| 14361 | Está cargado de cafeína. | No te deja dormir. | DLC_00/ritem.dat, grupo 1513, offset 2049 |
| 14362 | Somnífero | Buenas noches | DLC_00/ritem.dat, grupo 1514, offset 2128 |
| 14363 | Adormece a los enemigos. | Te entra sueño. | DLC_00/ritem.dat, grupo 1515, offset 2141 |
| 14364 | Buhonero | Venta agresiva | DLC_00/ritem.dat, grupo 1516, offset 2220 |
| 14365 | Vuelve molesto a quien lo usa. | Es una molestia para los demás. | DLC_00/ritem.dat, grupo 1517, offset 2233 |
| 12995 | Lavar la espalda | Lavarle la espalda | DLC_00/com.dat, grupo 195, offset 1756 |
| 12996 | Lavarle la espalda al personaje en la bañera. | Le lavas la espalda en el baño. | DLC_00/com.dat, grupo 196, offset 1779 |
| 12998 | Animar al personaje con un regalo. | Le haces un regalo para levantarle el ánimo. | DLC_00/com.dat, grupo 198, offset 1871 |
| 12999 | Suplicar de rodillas | Postrarse | DLC_00/com.dat, grupo 199, offset 1940 |
| 13000 | Pedirle perdón al personaje de rodillas. | Te postras de rodillas para pedir disculpas. | DLC_00/com.dat, grupo 200, offset 1963 |
| 13001 | Confesar | Confesar las faltas | DLC_00/com.dat, grupo 201, offset 2032 |
| 13003 | Arrepentirse de tus pecados ante el personaje. | Te arrepientes de tus actos pasados. | DLC_00/com.dat, grupo 204, offset 2147 |
| 13004 | Charla larga | Hablar hasta el amanecer | DLC_00/com.dat, grupo 205, offset 2216 |
| 13005 | Hablar con el personaje hasta el amanecer. | Conversas hasta el amanecer. | DLC_00/com.dat, grupo 206, offset 2239 |
| 13006 | Fiesta | Beber hasta el amanecer | DLC_00/com.dat, grupo 207, offset 2308 |
| 13007 | Irse de fiesta toda la noche. | Bebes hasta el amanecer. | DLC_00/com.dat, grupo 208, offset 2331 |
| 13008 | Desahogo | Escuchar sus quejas | DLC_00/com.dat, grupo 209, offset 2400 |

## QA
IDs, orden y columnas conservados en los cinco corpus consultados; sin duplicados en ese subconjunto; marcadores explícitos comprobados contra fuente y versión anterior; serialización reversible; filas no editadas sin reserializar. Excluidos: []. Sin ejecución del validador Python, auditoría binaria ni PPSSPP. No se modifica main, entradas, glosario ni binarios.
