# P32W — Auditoría diferencial de gráficos de los DLC (2026-12-11)

Base de código: P32V. Se inspeccionó el archivo original ULJS00244 (1).7z, SHA256 d123086474877893de8e788cf1adbbed1272ab416a95a2fb2ae46575873b8823. Cada EDAT contiene NISPACK con start_jp.lzs; se descomprimieron los cinco START (incluido el de la ISO JP original, LZS SHA256 fdaa31cbdebf34369eed3d560e9c20a1b656a582a5b12af4f5d4289f5cce340f), se interpretaron sus 36 miembros y se cotejaron bytes, no solo nombres.

## Resultado
- 4/4 DLC tienen los mismos 36 nombres de miembros que el START base; 30/36 miembros son idénticos por DLC (120/144).
- Los 15 TXP son idénticos en los cuatro DLC (60/60): item, sys2, sys3, sys4, sys5, sys6, sys7, waku, wbg01, wbg, FontB0000, FontB0001, panel, waku2 y waku2bg. También fontB.fnt y fontB.ftd son idénticos.
- Las seis diferencias por DLC son anm0000.dat, face.dat, char.dat, magic.dat, script00.dat y talk00.dat. Las cuatro últimas son tablas/guion; su integración textual no se certifica con esta auditoría gráfica.
- Los 84 grupos ANM comunes son idénticos byte a byte. Se añaden los grupos 400, 410, 420, 430 progresivamente. Los nuevos grupos contienen 3+5+3+4=15 texturas únicas 4bpp; inspección visual de índices en gris: sprites de personajes, armas, efectos y símbolos musicales, sin rótulos japoneses identificados. No se modifican.
- Los 133 retratos comunes de face.dat son idénticos. Cuatro nuevos retratos 64×64 8bpp (IDs 5001, 5101, 5201, 5301); inspeccionados visualmente. Hay 4/3/2/1 registros de reserva no indexados por DLC, todos idénticos y con un retrato de animal, no textos. Preservar.
- ANM y retratos añadidos se repiten exactamente en los DLC siguientes.

| EDAT | SHA256 original | Grupos ANM | Retratos nuevos | Reserva |
|---|---|---|---|---:|
| 00 | 723720fb885a092d1adb71b7ca24b90b6b03e828460669edb662ae6f38dfef00 | 400 | 5001 | 4 |
| 01 | fc2bcc6cdb9ff84d0a365b1f873e12d7d4546b5215a165473eb292a8d72ce17d | 400,410 | 5001,5101 | 3 |
| 02 | bd88a3409a1d78b810ff1a07f1eb0d4ded05b9056bea874e720dbdca64bc329e | 400,410,420 | 5001,5101,5201 | 2 |
| 03 | bb879fc608d42e326f41d1e460f97a6beacf6ead86b5734e2c200e515847175e | 400,410,420,430 | 5001,5101,5201,5301 | 1 |

## Único texto gráfico exclusivo encontrado
PARAM.PBP (22103 bytes, SHA256 25f4966d083bd683cc92f845863ff5f77a1c744349709579db82b2f73dc2a9e1): ICON0.PNG 144×80, offset 448, longitud 21623, SHA256 5bf397e64d0dd73eb65bfa8fbfe765a82685f7ff28ba87863f41e3866017820c. El original muestra el logo y el texto 追加コンテンツ (Contenido adicional). Conservar el logo y el fondo. Buscar primero si hay arte aprobado histórico; si no, editar solo el rótulo con manipulación de píxeles, sin IA generativa. PARAM.SFO contiene TITLE = ラ・ピュセル†ラグナロック 追加パッケージ (La Pucelle: Ragnarok — Paquete adicional). Es metadato, no gráfico, y requiere conservar estructuras y límites. Los demás bloques multimedia están vacíos; el final de 32 bytes se conserva. Este icono corresponde al contenedor compartido de instalación, no a una textura de combate.

## Integración
Reutilizar deltas base sobre fuentes idénticas en los cuatro EDAT con comprobación de hashes y de todos los otros miembros. No duplicar deuda editorial: sys3 ampliada requiere UV, sys5 requiere conservar BONO+, sys6 requiere conservar abreviaturas; no aplicar automáticamente candidatos bloqueados. Reutilizar fuente española validada cuando se recupere la acumulativa. Mantener EDAT progresivos y PARAM.PBP. No se modificaron los DLC ni la ISO, ni se ejecutó PPSSPP en esta auditoría. No se certifica ausencia de texto generado dinámicamente, traducción de guiones DLC o visibilidad en juego. El inventario completo local P32W_inventario_DLC.json (42493 bytes, SHA256 4ab1464b1a44cd07b4efc0d13460ea1e3dbc40c97af51b106ae158b1b6896689) detalla hashes y ubicaciones. No se suben recursos originales completos a GitHub. Sin merge a main.
