# SYS6 — edición exclusiva de los 12 rótulos japoneses aportados por el usuario

Trabajo de preparación, posterior a P32AU, **no es una ISO ni un parche P32AV integrado**.
El archivo fuente es el WebP de 256×256 aportado por el titular (hash en QA).
Se obtiene FontB del START_JP.LZS de la ISO japonesa del usuario; los cuatro SHA-256 de fuente coinciden exactamente con P11. Se construyen glifos a partir de las máscaras nativas (q estrecha derivada de p nativa y tildes manuales P11); se conserva la paleta del SYS6 nativo para la tinta nueva. Cuando es imprescindible se usa una escala proporcional uniforme dentro del campo; no se estira horizontalmente ni se utilizan imágenes generativas. Se conserva RGBA fuera de los 12 rectángulos con texto japonés. No se modifica el HP inglés inferior ni Nv/Pv/Pe/Mv/Sal porque el usuario pidió exclusivamente japonés.

Traducciones compactas de HUD: «Ef. atrib.» = efectos de atributos, «cas.» = casillas, «Portal» = portal oscuro, «Corr. osc.» = corriente de energía oscura. No tocar las posiciones numéricas entre los fragmentos. Los estados de reclutamiento mantienen su gradación. La imagen PNG se conserva de forma privada; no se añade una textura del juego al repositorio. El WebP de entrada ya tiene compresión; el PNG no es una CLUT TXP ni una integración binaria. Para usarlo en una ISO debe verificarse el mapeo de índices, UV y posición en ejecución.

## Reproducción

Desde este directorio, con la fuente exacta y la ISO japonesa aportada:

```sh
PYTHONPATH=../P29A/p27/dependencias python translate_sys6.py /ruta/sys6.webp /ruta/JP.iso sys6_ES_solo_JP.png QA_SYS6.json
python audit_banner.py /ruta/captura.webp QA_SYS6.json
```

Pillow y NumPy. Verificar el hash de entrada con QA. La prueba compara píxel por píxel la imagen decodificada, incluido su canal alfa, y vuelve a leer el PNG.

## Estado del centrado vertical

P32AT tiene centrado de tinta en ciertos rótulos ANM, y centrado proporcional de textos; P32AS centró SYS4 en X. P32AU corrigió geometría de estadísticas y coordenadas X, no un centrado vertical global de los carteles. En la captura que aportó el usuario el centro de los separadores está en y=356,5; la tinta completa de ¡COMBATE! en y=355,5 (1 píxel desplazado hacia arriba). El cuerpo sin la exclamación inicial está en y=347 (9,5 px arriba en la captura). La altura óptica no es necesariamente la altura del bounding box; aplicar una corrección global sin medir cada tipo de cartel podría producir recortes o descentrados nuevos. No se modifica ningún cartel ajeno a SYS6 en este lote.

## Estado de nombres

P32AM normalizó etiquetas/mapas duplicados; P32AT confirmó que 光の聖女 (Santa de la Luz, título) y 聖女会 (organización) son entidades distintas y no sinónimos; P32AU corrigió términos de estadísticas, nombres de objetos y la mecánica Reacción en TALK. No equivale a auditoría exhaustiva de nombres por identidad en TALK, tablas, mapas, gráficos y DLC. Persiste el rótulo gráfico SYS7 Re-Action frente al término Reacción en TALK. Se mantiene el nombre canónico «Portal oscuro» y «Corriente de energía oscura» y se registran abreviaturas compactas para esta textura. No se editan maestros ni glosario central en este lote.

Pendiente: integración del recurso y prueba PPSSPP; centro Y de todos los carteles y unificación por entidad multi-recurso.
