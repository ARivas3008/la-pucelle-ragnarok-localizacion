# RC041 BETA04-A — primera candidata de subsanación, no certificada

Fecha: 2026-11-29. Trabajar exclusivamente sobre copias locales de ISO base auténtica y BETA03 Compacta (SHA fijados en el programa). No distribuir recursos comerciales. BETA03 permanece intacta.

## Hallazgo confirmado en el catálogo histórico

`parcheador/app/datos/menus_fuera_corpus.json` contiene Buy → Com en EBOOT_EXTRA_784224. No es una traducción íntegra: la abreviación se introdujo deliberadamente por el límite de tres bytes del reemplazo histórico. La nueva corrección propone ampliar el C-string dentro de relleno cero cotejado en ambas ISO, sin desplazar el ejecutable ni sus punteros. Si no hay espacio suficiente se rechaza; la ausencia de referencias interiores y la legibilidad deben comprobarse adicionalmente en PPSSPP.

| ID | Ancla EBOOT (decimal) | BETA03 esperada | Propuesta | Reserva mínima (NUL incluido) |
|---|---:|---|---|---:|
| B03-011 | 784224 | Com | Compra | 7 |
| B03-012 | 784256 | Vende: | Venta: | 7 |
| B03-013a | 784280 | Resta: | Libres: | 8 |
| B03-013b | 783680 | Rango tienda %s | Rango: %s | 17 |

B03-001: nombre de 20 bytes, más eventual icono de dos bytes, excede 21 bytes al contar NUL. La rutina sólo corrige un registro inequívoco de kis.dat con nombre no terminado, icono preservado, fuente inglesa identificable y descripción Recupera HP./PV. No se ha confirmado que esta sea la distribución real de BETA03. Propuesta Pastilla para tos (17 bytes): con icono y NUL ocupa 20. Si el nombre ya está terminado o no coincide la fuente, no se escribe: examinar el dibujador o ritem.dat.

B03-014: fuentes_es.py asigna 0x0101 a las comillas angulares y fontb_manual.py mantiene ftd. Es una pista, no la demostración de la causa. Se leen fnt/ftd y códigos F050/F051, signos y referencias comparables sin tocar las tablas.
B03-006/007: se auditan las cadenas ASCII y UTF-16LE de EBOOT, START y SCRIPTPACK. Una coincidencia no basta para confirmar el productor del PARAM.SFO. No se parchean estos textos todavía.

## Ejecución local
Python 3.10+; sin dependencias externas. Desde la raíz del repositorio:

```bash
python -m unittest discover -s parcheador/rc041_beta04_candidata -v
python parcheador/rc041_beta04_candidata/subsanar_beta03.py --original "/ruta/base.iso" --beta03 "/ruta/BETA03.iso" --output "/ruta/QA_BETA04_A"
```

La segunda orden es auditoría (sin escritura). Revisar la salida JSON. Para construir una ISO candidata, repetir con `--apply` y un directorio inexistente. Se verifican todos los recursos ISO no afectados, se mantiene el tamaño EBOOT y se comprueba la reversibilidad de START LZS. START sólo se reubica si B03-001 cumple las anclas. El código permite un subconjunto de correcciones; leer **changes** y **blocked** antes de probar. No se cambian los DLC en esta etapa.

## Regresión requerida
1. Repetir inventario, comprar y vender; comparar capturas completas a color de BETA03 y candidata. Confirmar las cuatro cadenas y que no haya truncamiento ni cambios inesperados de moneda/ítems.
2. Si se modificó kis.dat, cotejar la fila y las descripciones en todos los menús; comprobar un consumible en combate.
3. Si falla la reserva de Buy, localizar referencias MIPS al C-string y evaluar reubicación a un hueco autenticado; nunca sobrescribir la siguiente cadena.
4. B03-002/003: distinguir rótulo gráfico de EBOOT; los anclajes históricos Drop→Tira y Skills→Hab. no coinciden con «Desechar» y «Habilidad» observados.
5. B03-004/014: obtener métricas reales, examinar avance/bearing y probar corrección localizada, incluidas comillas seguidas de ?/!. No alterar la fuente global sin evidencia.
6. B03-005: consensuar glosario estadístico antes de sustituciones. B03-008/010: aislar el entorno PSP de errores de ROM.
7. Guardar/cargar una nueva partida con títulos y metadatos corregidos en una iteración posterior. Preservar variables.
8. Restaurar los PNG originales completos a color mediante el script de QA y subirlos sin recomprimir. Sigue pendiente por indisponibilidad del entorno de archivos.

## Estado real
Código candidato y diez pruebas unitarias sintéticas escritas; workflow CI restringido a rama QA. No se ha podido ejecutar Python ni PPSSPP en la sesión del 29 de noviembre. No hay resultados CI confirmados. Ninguna incidencia se declara cerrada; no se ha generado una ISO BETA04 ni ejecutable de distribución.


## BETA04-B — 2026-12-02, avance de subsanación

La rama separada conserva BETA04-A. El constructor incluye ahora medidas de tinta de FontB y un parche condicionado de metadatos de guardado (B03-006/007). Los títulos se toman de GFX-007; se abrevia el encabezado o el artículo inicial si la reserva no permite el título íntegro. El formato conserva los cinco marcadores numéricos. No se ha probado la generación de PARAM.SFO de una nueva partida.

Prueba local sobre ISO base autenticada SHA-256 4360707b251a0f7776a222512926f1f58fb47bda0060b667168de8a1e122e9f5: 16 títulos y un bloque de detalle de 96 bytes aceptados; 521 bytes cambiados en EBOOT, 22 recursos restantes idénticos, ISO piloto SHA-256 2a71b4d40a287ec568fb43de3926ebf29612cacade3b3e42976b5dd49b299d48. PPSSPP 1.20.4 registró Booted tras ejecutar su cargador interno con audio dummy, pero la captura fue negra; no se considera PASS visual. La ISO BETA03 exacta no está disponible en el entorno, por lo que no se reconstruyó la candidata completa ni el EXE.

B03-011: se confirmó en EBOOT base que el intervalo 784224..784230 es 42757900814600. El NUL de Buy está en 784227 y el siguiente signo 8146 en 784228; el reemplazo de siete bytes debe permanecer bloqueado. Se localizó un par MIPS LUI/ADDIU en 346688/346708 que forma 0x088c370c, dirección virtual de Buy. No se reubica sin validar todas las referencias y una reserva real.

B03-001: kis.dat base, 154 registros. Filas 141 y 142, nombres Cough Drop y Lozenge, ambos con descripción de recuperación HP. No se atribuye el fallo a un registro sin disponer de BETA03. B03-014: la tinta manual de F050/F051 ocupa 10×9 en celdas de 14×14; el piloto acerca los dos trazos 2 px y ocupa 8×9, sin cambiar altura, intensidades, tablas ni CLUT. Ambas pruebas de ida y vuelta sobre una fixture manual y CLUT original pasan; el guard rechaza avance de 8 px y exige al menos 9 px MEDIDOS. No activar automáticamente quote_patch: confirmar el avance real y el gid/alias en la fuente efectiva, y reproducir en PPSSPP. No se han cambiado texturas de BETA03. No se ha cerrado ninguna de las 14 incidencias.

B03-002/003: el auditor mide la tinta y ofrece validate_layout para detectar recortes/colisiones usando posiciones reales proyectadas. No presupone que los valores FTD sean anchura o avance. Falta captura de los botones en BETA03 y determinar su recurso efectivo.

## Auditoría de regresión 2026-12-02

Se amplía la suite sintética de BETA04-B: metadatos (16 títulos y detalle, rechazo de anclas), caso Lozenge con ancla única, rechazo de ambigüedad, geometría y edición de comillas en fixture TXP y estado por incidencia. El workflow específico incluye ahora la rama BETA04-B. Se conserva el bloqueo de Buy, no se activa automáticamente quote_patch y no se modifican DLC ni corpus. El informe distingue anclas aceptadas de certificación visual. No se atribuye la compilación general v0.19.0 a BETA04-B. Las pruebas de esta suite no requieren recursos comerciales ni demuestran que una corrección se vea en PPSSPP. La ISO BETA03 exacta sigue siendo requisito para construir la versión acumulativa.

B03-009: se añade reparación atómica de dos renglones del aviso de reinicio, offsets 791688 y 791720, propuesta «Al reiniciar perderás / los datos.» conservando «¿Seguro?». Se cotejan el EBOOT base autenticado y las dos anclas completas de BETA03; si falla cualquiera no se aplica ninguna. Se mantiene la codificación FontB de á (F040). Basado en ROM-030_eboot_cotejo.json y menus_fuera_corpus.json. No certificado visualmente; confirmar que los saltos y el aviso encajan y que cancelar/aceptar mantienen sus funciones.

## B03-014 — desplazamiento nativo experimental, sin redimensionar

El actualizador admite `--quote-shift -2` (también -1, 1, 2) para desplazar rígidamente el sprite de cierre F051 dos píxeles hacia la izquierda, conservando todos sus índices CLUT, dimensiones de tinta 10×9, FNT/FTD, cabecera TXP y demás glifos. Se autentica la ISO BETA03 y el GID no compartido, la celda manual y paleta; si no coinciden, se bloquea. No se activa por defecto porque falta medir la separación con la letra anterior y el signo siguiente en PPSSPP. No se desplaza el interrogante global ni se modifica la fuente de otros caracteres. El constructor combina la modificación con las reparaciones textuales y recomprime START una sola vez, verificando relectura e índice. El workflow compila un actualizador Windows independiente que exige ISO base y BETA03 exacta, no el parcheador general v0.19.0 ni un instalador desde cero. Ejemplo: `LaPucelle_BETA04B_Actualizador.exe --original base.iso --beta03 beta03.iso --output QA_BETA04_GFX --quote-shift -2 --apply`. Omitir --apply para auditoría. Probar ambos signos adyacentes, diálogo original y restantes apariciones del cierre; no considerar PASS visual hasta capturas. No se distribuyen ISO/DLC.
