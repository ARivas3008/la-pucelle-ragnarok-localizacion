# P32X — consolidación gráfica de laboratorio, 2026-12-13

Base P32W, manifiesto P32V reutilizado sin sustituir los candidatos aprobados. Restauración de BONO+ (310 bytes adicionales) y Nv/Pv/Pe/Mv/Sal (644 bytes adicionales) desde imágenes del usuario, cuantización acotada a paleta nativa; WebP no equivale a textura binaria exacta. No redibujar ni utilizar IA generativa. Conservación del HP inferior tal como se recibió. No se modifican los originales.

## Pruebas reales
- ISO JP fuente 304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1; salida de laboratorio 44e869a8cfe24adb4542e3512bdba9e3b7152bd9eb1069527a1d7cadaba18cd4, 602019840 bytes.
- START: sys4 P05 (8686 bytes), item P32H (230), sys5 P32S+BONO (839), sys6 P32U+abreviaturas (10319). 4 atlas × 5 contenedores. Los otros 32 miembros de cada START permanecen idénticos; 21 archivos ISO ajenos a START/ANMPACK conservados. 17 placas y 19 apariciones P32N verificadas.
- SHA256 destino sys4 527bbe052ca292e739d79951b49cadee40476c0c412ec328b90a6bff4566cc7a; item 5a3eda459d4d3e5bb8e8b960b0ef7c5a33413ed70fc1dc4cf805e4e6e18b088e; sys5 525aab7db73a9f82213976dcea68e27836459b276b932aa5d93ee81253781130; sys6 6ab838d2dc34eddd1cad7f6b348eb2c7fc19bc0a408bc0b92a930b074eb665ec.
- EDAT 00: 641f8e560872cabf1a274a86e79b47268cb663740e13a6eec2bb93d4e578d4a5 (5122292 bytes).
- EDAT 01: 72adf7235fac9e259ca161437ce98861a404c248e0f7719ff5aa503dede40863 (5199072 bytes).
- EDAT 02: bb0a5b3a120d680cbb5c21ca56b0c39a13f5263f83a20789067503e63364f0d2 (5263066 bytes).
- EDAT 03: 242da31da2f4fa2b751b91304a6f0b1e58b4472eaa702911f5a711d868f076d2 (5343948 bytes).
- PARAM.PBP intacto. NISPACK conserva prefijo salvo longitud del miembro, índice releído. LZS roundtrip exacto. Seis pruebas negativas: cuatro cabeceras incompatibles y dos preimágenes regionales corruptas rechazadas.
- PPSSPP SDL 1.20.4, Xvfb/OpenGL software y audio dummy: Booted P32X_lab.iso, ventana NPJH50201, introducción visible. No se comprobó carga efectiva de DLC, combate ni audio.
- Paquete local P32X_parche_graficos_DLC.zip (566769 bytes, SHA256 beea7a25ef3540951c18578297aed946137ad51f4e2739e4622e504629b4c8b3) contiene únicamente código y deltas, no ISO/EDAT. Se ejecutó su CLI extremo a extremo (exit 0) y se reprodujeron los cinco hashes de salida. El código de GitHub usa los helpers de P32V del repo; el checkout GitHub separado no se ejecutó. El JSON publicado usa formato diferente al local, pero las mismas filas y hashes destino.

## Bloqueos técnicos
No se recuperó P32G exacta ni sus cuatro DLC traducidos. La candidata parte de JP y no contiene toda la traducción textual ni correcciones MIPS previas. No sustituir una versión acumulativa con esta ISO. sys3 ampliada aprobada bloqueada: requiere UV/quad; EBOOT JP tiene cabecera ~PSP, no modificar a ciegas. Falta recuperar deltas exactos de aperturas/cierres, mapa, prólogo, epílogo, cartel cueva, e identificar indicadores amarillos nativos. No rehacer el arte. Revisar recortes y visibilidad de sys5/sys6 y nombres de localizaciones en juego. No se afirma cierre del romhacking, ni betatesting completo. No merge a main.
