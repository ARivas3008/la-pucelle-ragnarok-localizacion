# P32I — recuperación de base y búsqueda de tarjetas limpias (2026-12-10)

## Resultado real de esta tanda

Se verificó el historial Git P32G → P32H: base d66236e6d44cd26752157a8fa41fd168b999dd67, 19 commits adicionales, cero divergencias. P32I parte de P32H, sin merge a main y sin eliminar correcciones. Se recuperaron los dos originales del proyecto, se verificaron sus hashes y se ejecutó el análisis de solo lectura `audit_openings.py` sobre ambos.

| Medida | JP PSN | Parche inglés 1.1.2 |
|---|---:|---:|
| Tamaño ISO | 596967424 | 858937344 |
| Archivos ISO | 23 | 23 |
| Miembros BGPACK | 285 | 285 |
| Tarjetas at01–12/15–18 | 16 | 16 |
| Dimensiones | 480×170 | 480×170 |
| Formato de tarjeta | 4bpp lineal | 8bpp swizzled |
| Tamaño por TXP | 40880 | 82640 |
| START descomprimido | 11644352 | 11706208 |
| Firma JP en ISO bruta | 16 | 0 |
| Firma EN en ISO bruta | 0 | 16 |
| Coincidencias fuera de las 16 tarjetas conocidas | 0 | 0 |
| Ambas firmas en START expandido | 0 | 0 |

JP SHA256: 304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1.
EN SHA256: 4360707b251a0f7776a222512926f1f58fb47bda0060b667168de8a1e122e9f5.

Firmas TXP de 16 bytes: JP e001aa00100000001000010000000100; EN e001aa00000100000001010001000100.
Se decodificaron y visualizaron muestras de ambas rutas. En EN se comprobó la disposición por teselas de 16 bytes × 8 filas, con las dos filas finales parciales. Los títulos ingleses también están incorporados en la textura; no son fondos limpios. No se afirma que el motor JP acepte el formato EN sin pruebas. No se ha compuesto, reconstruido, retocado ni reinsertado ninguna tarjeta. Esta búsqueda exacta no descarta otros formatos, tamaños o recursos comprimidos no examinados.

Reproducir desde ISOs aportadas por el usuario:
```sh
python parcheador/versiones/P32I/audit_openings.py original_jp.iso referencia_en.iso > QA_openings.json
```
El script autentica las ISO, valida ISO9660, NISPACK, LZS y registra hashes y offsets de las 32 tarjetas. No genera ni distribuye recursos comerciales.

## Bloqueo de la recuperación acumulativa

La auditoría histórica de P32G describe una reconstrucción P32D → E → F → G. P32D se generó previamente con el EXE ultraligero (SHA256 39b8ebfb424ffd594b7a0b41b78c32c24464ab827aeec2eb785d711cd18918e8), entregado por chat y no publicado en GitHub según su README. Los constructores posteriores están en GitHub, pero la base autenticada no está disponible en el entorno actual.

- P32D ISO SHA256 9784afe4eeb34bb7057173795b4be08b0f4f7e210eb646d83ec777f4b24e36fa.
- P32F ISO SHA256 863321fa9ca44f0912e9fe014785403e3d9daf6a58a78e5042f447c456601969.
- P32G ISO SHA256 928c8385e6c74268fc4752275556c1237ecba3375308f6033c5add585bdcde09.
- P32G EBOOT SHA256 c618d97597f53325044af12814f5ab8eced6edfab44d2aad0163a7011841053a.
- P32H closures_delta.json: la consulta del archivo exacto en la rama devolvió 404; SHA256 esperado según QA P32H a8a386e71f572277b44e3ea4c72c69882d472ecaf2e194f0695f98ad166e76d5.
- ZIP de reinserción P32H SHA256 217886c09a8c701e0b892db26e4dff0b74309247673a9cd49c202c8c27af19ad. Buscar este ZIP o el delta y la ISO P32G exacta. Alternativamente recuperar el EXE P32D y reconstruir en orden con los constructores y comprobaciones de cada versión. No usar la ISO JP ni EN como sustituto de P32G.

Se consultó el proyecto y la biblioteca por los artefactos P32G/P32H sin resultados. Los dos juegos aportados no tienen los hashes de la base acumulativa. No se desactiva ninguna comprobación del constructor P32H.

## Estado de integración y pruebas
Sin nueva ISO ni nueva sesión PPSSPP en esta tanda. Los 14 cierres/22 apariciones y ocho iconos de P32H mantienen su estado histórico de laboratorio; no se reclasifican como integrados en la acumulativa. Pendientes: recuperar artefactos, ejecutar build_combined.py sobre P32G exacta, cotejar aislamiento y comprobar los cierres y atributos durante partida. Las 16 aperturas siguen pendientes; el mapa permanece intacto. No certificar cobertura ni betatesting adicional.
