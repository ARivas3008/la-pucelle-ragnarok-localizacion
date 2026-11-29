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
