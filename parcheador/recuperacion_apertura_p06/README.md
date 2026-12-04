# P06 — Recuperación de la apertura canónica ROM-038

Se han reunido en esta carpeta cuatro archivos históricos exactos (fuente 6083f35f29b0b8bc8059016eebcf34fb20d8dae3): canon.json (blob 072e8435e5b02ce3acdb77f54abdf50103dbe134), geometria_beta02.json (d44a0c9435740149e0b5befb46a1d20e01113092), historico_intro_beta02.py (91f7a5104385e3d019269675aaaa4dda5fb381cb), APERTURA_CANONICA.md (cbc58cb56e326fb64e601482cce5dab7641dac7d). 11 líneas y 11 sombras, evento 10000, grupo 9208, más rótulo Presenta grupo 9462. Se conserva el texto aprobado sin cambios. El código histórico BETA02 requiere sus datos intermedios y fuente externa; no es un constructor completo de ROM038 ni contiene el rótulo Presenta.

## Evidencia local nueva
ISO japonesa PSN parcial: 392532233 bytes disponibles. ANMPACK.DAT localizado en 392036352, tamaño declarado 97791200, 360 miembros. Directorio NISPACK SHA256 0d87c0a604193b44abf40fc9beb199313de709657315ea2c4068a61d6f42d4aa. anm3000.dat tiene offset relativo 91791360, absoluto 483827712, longitud 283008, final exclusivo 484110720. El miembro entero está fuera del prefijo recuperado; no se ha leído su contenido. La ISO completa esperada tiene 596967424 bytes y SHA256 304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1.

Se buscaron ROM038_Apertura_ES.bps, LaPucelle_ROM035_Graficos_Introduccion.bps, ROM039_Graficos_Apertura_Carteles.bps y compilaciones RC041 en archivos accesibles, ramas, releases y listado de Actions. No se recuperaron sus bytes. ROM038 BPS esperado (según informe histórico) SHA256 3eb71e194dfa09e548b3e735cb0214e252ef7dedb88f012d678b0a796327898c; candidata histórica ROM038 SHA256 fa989bc637103110e756af4b382e08e29b1ef56112c0ddd7582d48701c457032.

## Recuperador
Python 3.11+:
```
python recuperar_apertura.py japonesa.iso
python recuperar_apertura.py japonesa.iso --donor ROM038.iso --out apertura_es.dat
```
El segundo modo exige ISO JP autenticada, coincidencia exacta de miembro fuente con SHA histórico RC036 original (4b985673ab0a62d0907214192674476d6c51750e0261915fad9709c18c9f1de3), donante ROM038 exacto y misma longitud; si difiere, bloquea y requiere reconstrucción directa sobre JP. No usa la ISO inglesa como base, no aplica BPS a JP, no modifica ISO ni P05. El modo de inspección y el rechazo de una ISO truncada se ejecutaron localmente con éxito; el modo de recuperación positiva no pudo ejecutarse. No se certifica que la ISO JP tenga la misma versión del miembro histórico hasta recuperar sus bytes.

Estado: documentación, texto y código histórico recuperados; textura y parche binario pendientes de recuperar. No se ha integrado ninguna apertura nueva en P05, no se ha ejecutado PPSSPP, main intacta. No se publican recursos comerciales.
