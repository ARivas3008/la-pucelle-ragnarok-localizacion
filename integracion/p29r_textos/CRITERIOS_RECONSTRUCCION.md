# Criterios de reconstrucción confirmados por el usuario

- Fuente editorial exclusiva: maestro consolidado japonés → español. No importar diálogos ni traducciones de la edición inglesa.
- Donante gráfico autorizado para caracteres latinos: romhacking inglés PSP v1.1.2. Recuperar las formas latinas que se incorporaron históricamente, cotejando FNT, GID, TXP, CLUT y correspondencias; no copiar indiscriminadamente atlas, tablas o paletas completas.
- Reproducir después el espaciado proporcional, las correcciones manuales de signos, las métricas P29A y los glifos españoles extendidos. No volver al avance fijo de la fuente japonesa.
- La optimización debe aprovechar la anchura útil original del cuadro, no imponer el límite histórico japonés de caracteres por línea. Conservar palabras completas, contenido, controles, opciones, pausas semánticas y variables.
- El perfil provisional documentado es 320 px, 64 bytes por fila y hasta tres filas por página. No es una medición certificada de la capacidad de todas las cajas; verificar en PPSSPP y reservar espacio para el icono de avance. No confundir tinta de glifo con avance real.
- Refluir los 21 TALK según el perfil nativo comprobado y contrastar filas/páginas, sin perder contenido. SCRIPT 0x32 requiere una prueba y reparación independientes.
- P29R es reconstrucción, no identidad P29A demostrada. Conservar los hashes históricos, comprobar regresiones y publicar fuentes, máscaras/deltas redistribuibles, herramientas y QA en GitHub; no distribuir recursos comerciales completos.

Esta nota fija el requisito; no afirma que las mejoras se hayan implementado o validado en esta sesión.
