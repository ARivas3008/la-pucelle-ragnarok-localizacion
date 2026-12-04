# P04 — Integración gráfica parcial FontB JP→ES

Base P03 (610 registros físicos, no candidata acumulativa completa). Recuperadas las máscaras manuales de `parcheador/app/scripts/fontb_manual.py` en 5175f0b680a11e5377900b01bf2855846fb814cd, aplicadas a ranuras gaiji vacías en los cuatro recursos FontB japoneses autenticados por SHA-256. Se preservan todos los glifos preexistentes. No se usaron recursos ingleses. Doce máscaras previas (á é í ó ú Í ñ ü ¿ ¡ « ») y una Á nueva, derivada del glifo A nativo mediante técnica RC041; no se atribuye esta última a una máscara manual recuperada. Cinco caracteres básicos restantes (É Ó Ú Ñ Ü) no se incorporaron en este piloto. Las métricas se heredan de los glifos base, no representan avance proporcional certificado.

Constructor local ejecutado con código 0. Relectura independiente: 62 pares distintos utilizados en las ediciones P02/P03, 11 carecían de asignación, cero después. 5/5 contenedores reconstruidos; por contenedor 3 miembros modificados (fontB.fnt, fontB.ftd, FontB0001.txp), 33 miembros intactos incluyendo FontB0000.txp y talk00.dat. 165 miembros intactos totales. Paletas y cabeceras idénticas. 13 glifos × 5 copias físicas. No se añadió ni modificó texto TALK; los 610 registros previos se conservan.

| Salida local | SHA256 |
|---|---|
| START_JP.LZS | 117c84463e1384438416f025b21cb6b13dcdebeef55088303a104a8563421258 |
| DL_JP_00.EDAT | 1e459e46367473c37555de641513e1601d696d3ae70147b62fe05d797a8fb4eb |
| DL_JP_01.EDAT | 503a2df5468f07fe3d08d88e55971eed1c656894721c268d5f446424c978873a |
| DL_JP_02.EDAT | 29a067707d553478b35e02cca797083854b36609707b83f7804a45eb8c88317b |
| DL_JP_03.EDAT | b6cfc925b489af4a55e739db127f639ffab25755d53a3860578377a35f09940f |

## Alcance y bloqueos
La auditoría gráfica JP del 4 diciembre cbea128ca1cadb49a43d2223da6dafa52daf44fc documenta 86/102 TXP directos, 87 rótulos, 8 títulos JP recuperados: extracción, no deltas editados. Los ZIP privados de gráficos y deltas ROM039 no fueron recuperados en esta sesión. El manifiesto ROM039 ancla 41 intervalos a otra ISO (4360707b251a0f7776a222512926f1f58fb47bda0060b667168de8a1e122e9f5), no a PSN JP. Los títulos GFX007 esperan 8bpp swizzled mientras los títulos japoneses recuperados son 4bpp lineal. No aplicar automáticamente ni importar gráficos ingleses. No se integraron carteles, títulos, introducción ni menús gráficos. No hay ISO completa ni ejecución visual en PPSSPP. No se publica ningún recurso comercial. El ZIP local incluye constructor P03, P04 y QA. Main intacta.
