# Auditoría P30E de menús JP→ES — 07/12/2026

## Método y autenticación
- Original ISO JP PSN 596967424 bytes SHA256 304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1. ZIP privado P29A autenticado y delta ISO reproducido, ISO P29A 684435456 bytes SHA256 f94fe3cda8066ef6be903bb30bb07ff6f9364f937a276ba62a4e5bf9179c5c26.
- EBOOT P29A SHA256 7c2773fc035ec4891c82c1f905c9429ed82f91533fcce56ef1d68c2915b115b7. Aplicadas las métricas del informe P30A y m 0,8 de P30B: SHA256 EBOOT P30B 46feee10685331ffa8fe8a0a7f1d4b42a00bf1859f42548c6b81c9f67b0115bc. Extraídas 52 letras ASCII del atlas nativo, SHA256 concatenado 01d2d9df181d2aed746bf7b16afeb60793d6a5d8a78a0abfe6a2d027d44fff58. Stub y anclaje P30E reproducidos: EBOOT SHA256 8313592b53c6f49a12ff8da1bfd544de8f5ec8c136deb2721271c194edb915c7, idéntico a QA_RUNTIME.md. No se reconstruyó nueva ISO P30E ni se modificó candidata en este turno.
- Se arrancó original en PPSSPP 1.20.4, 480x272, perfil aislado, OpenGL software, audio dummy. En pantalla de opciones se leyó memoria RAM PSP del propio proceso. La cadena はじめから se encontró en 0x088bfeec, coincidente con dirección 0x08804000 + 769856 - 84. Cotejo directo CP932 por offset, no retrotraducción.
- Muestra: cadenas terminadas en NUL, inicio alineado a 4, 2 o más caracteres japoneses de ancho completo, sin medio ancho ni controles, en zonas de texto 766000–770899 y 783600–795999; se excluye alfabeto 768676 y tablas de teclado entre 770900 y 783599. Se incluye BGM (792692) explícitamente. Filtro no exhaustivo; pueden quedar cadenas de un carácter, otros bancos, tablas, textos gráficos, textos de sistema y DLC. Los caracteres privados españoles se presentan normalizados en el CSV.
- El CSV incluye 370 registros, uno por offset; estado binario no significa aprobación lingüística ni accesibilidad visual. Original local CSV SHA256 7538273b1c4b6a34dd6d243a86e92ecf8881a5ee68fb4588545098aa7456d77c (UTF-8 BOM/CRLF). Copia publicada reconstruida del texto del archivo.

## Cobertura
| Rango de offsets ELF [inicio,fin) | Examinadas | Modificadas sin JP | JP intacto | JP parcial |
|---|---:|---:|---:|---:|
| 766000–769856 | 47 | 18 | 29 | 0 |
| 769856–770900 | 58 | 58 | 0 | 0 |
| 783600–789000 | 89 | 63 | 26 | 0 |
| 789000–792632 | 110 | 101 | 8 | 1 |
| 792632–793021 | 20 | 20 | 0 | 0 |
| 793021–796000 | 46 | 31 | 15 | 0 |
| Total | 370 | 291 | 78 | 1 |

## Revisión editorial prioritaria
- Menú inicial: はじめから Jugar, つづきから Seguir, 環境設定 Opciones. Funcionalmente apropiado. Conservar la implementación 1 px ya validada.
- Opciones: デモ音声 (Vol. voz) = voces de escenas, 戦闘音声 (Vol. lucha) = voces de combate, 効果音 (Efectos) = efectos sonoros. 味方戦闘演出 / 敵戦闘演出 (Efecto aliado/enemigo) = animaciones de combate aliadas/enemigas; システム演出 (Sistema) = animaciones/efectos del sistema; 戦闘移動速度 (Paso) = velocidad de movimiento en combate; メッセージ速度 (Texto) = velocidad del texto. Preferir etiquetas breves fieles y medir ancho real antes de insertarlas. ON/OFF se conservan del original, proponer Sí/No o Act./Desact., no clasificarlos como japonés residual. Se observaron en JP valores A/B, ON/OFF, 通常/高速, 通常/速い/最速, y las 20 variantes españolas están presentes en EBOOT. No se ha comprobado audio ni navegación de cada variante española en esta sesión.
- 789500: まだ行動可能なキャラクターがいます → literalmente permanecen personajes que pueden actuar; P30E «まだAún quedan turnos». Defecto mixto real, proponer «Aún hay personajes que pueden actuar». No aplicar sin verificar capacidad y controles.
- 791240 戦闘開始 → Luchar; «Iniciar combate» más precisa. 791324 攻撃登録したユニットが、いっせいに攻撃します → «Todos atacan al mismo tiempo» pierde condición de unidades con ataque registrado. 791472 敵ユニットに対して攻撃を登録します → «Ataca a un enemigo» pierde el registro de ataque. 791696 とくしゅ → Extra; preferir «Especial» o «Técnicas» según contexto y coherencia con スキル. 770540 スキル → Dotes; preferir «Habilidades» si cabe. 770192 物理攻撃力 → Ataque; 770204 魔法攻撃力 → Magia: en descripciones, distinguir ataque físico y mágico. 770116/791264 ギブアップ → Salir; puede significar rendirse/abandonar, comprobar flujo real.
- 78 offsets JP íntegros incluyen nombres/rangos, mensajes de habilidades, tienda/entrenamiento/síntesis, estadísticas, combate, guardado de datos completados y selección de vuelta. Ejemplos en CSV: 769116–769304, 784936, 784960, 785124, 785148, 785168, 785364, 785408, 785460, 785548, 786112, 786164, 786188, 786204, 789232, 789268, 791776–791792, 792452, 793256, 793360, 793392, 793412, 793764, 793920, 793944, 794040. No todos están demostrados visibles durante juego. Resolver por grupos y no parchear tablas de teclado ni nombres sin contexto.
- Otros candidatos fuera de muestra: títulos musicales 709324–711792, tablas de teclado 770900–783599, textos Memory Stick 858164–859044 (incluyen referencias posiblemente heredadas a Etna). Requieren investigar alcanzabilidad y origen; no se suman al denominador ni se modifican. El diálogo de carga del sistema de PSP observado en P30E está en inglés; revisar idioma de sistema por separado, no atribuirlo automáticamente a EBOOT del juego.

## Evidencia visual
Original: JP_title_final.png SHA256 9211df76260f3e4410b703c00d201a4114d7c9ac118a0d2aa23a85be7db756ac; JP_options_open.png a58f8115dd52939a5c6f67f3501d9deb683b0d88076db1ffb535c05c71519fd5; JP_options_alternatives.png 76e4fc14ee22a279588b4b9cda022dce62df2ef6f0175d18d2269057f331d74d; JP_options_max.png 8d722372e60c5a59c237ff26e1e062a35ad1cca5da9974fde93bdf7f55e0f68e. P30E captura previa E_options_test.png 2df22ba84a380c700c6a1a44ea68844fcb4a687104e771de5ead7fce72c995ee, coincide con informe de ejecución anterior. Se conservan capturas completas localmente; no se publican binarios del juego.

## Siguiente fase
Traducir 79 cadenas residuales del conjunto y revisar imprecisiones, preservar formatos %s/%d, botones y códigos, verificar tamaño real de cada campo y reubicar si hace falta. Luego probar menús y submenús con el criterio de separación de 1 px, confirmar acciones con partidas y DLC. No confundir con 100% del juego. Solo auditoría: no modifica ISO ni main.
