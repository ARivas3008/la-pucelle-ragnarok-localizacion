# P32H — títulos unificados y borde fino

Se sustituye la propuesta de CAPAS_CAPITULOS_LIMPIAS.md. Maestro provisional: `integracion/p29r_textos/referencia_titulos_usuario_20261206.json`, campo `spanish_p27g`. Las ocho variantes de referencia siguen pendientes de reconciliación editorial. No se cambia el maestro.

16 capas iniciales y 14 cierres (22 apariciones físicas). 12 nombres de cierre cambiados para coincidir exactamente con el título inicial. Mapeo 9441–9451 → at01–11, 9455–9457 → at15–17. at12/at18 sin cierre localizado, no se declara cobertura total.

| Recurso | Título unificado |
|---|---|
| at01 | El oficio de exorcista |
| at02 | La promesa de antaño |
| at03 | Prier y Alouette |
| at04 | Aparece un monstruo gigante |
| at05 | ¡Oh, cabello! |
| at06 | La partida |
| at07 | Danza en el cielo |
| at08 | Rumbo a la tierra legendaria |
| at09 | Los recuerdos de Fátima |
| at10 | El Príncipe de las Tinieblas |
| at11 | La Santa de la Luz |
| at12 | Y así, hacia la leyenda |
| at15 | El nacimiento del Rey Demonio |
| at16 | Fragmentos del corazón |
| at17 | Lo que surge de la desesperación |
| at18 | La Santa Madre de las Tinieblas |

Borde: núcleo alpha>=128; máximo de cuatro vecinos cardinales (sin diagonales); alpha del resalte = round(max(0, vecino−alpha original)×0.28), máximo 71/255. Capa del relleno original compuesta encima. Rasterización Noto Serif Bold; no es fuente nativa certificada. Las bases de cierre anteriores se conservan byte a byte; comprobación RGBA fuera de regiones de texto idéntica en 14/14, sin contornos recortados.

Archivo local `P32H_titulos_unificados_borde_fino.zip`: SHA256 cab1c83375b25b584394035f2269152df1c9c268b859fd25bb6e2f95541a477c; 61 archivos; ZIP verificado. Contiene PNG 1:1, CSV de diferencias y QA. No se suben texturas comerciales. No se han recuperado los fondos limpios dorado y carmesí; capas iniciales transparentes, sin reconstrucción. No se cuantizó a TXP, no se modificó ISO y no se ejecutó PPSSPP. El resultado visual es una propuesta, no candidata acumulativa ejecutable.
