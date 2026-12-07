# P30D — ajuste exclusivo de i en el menú
Base binaria requerida: P30B SHA256 00b7d5f9f42facde25efb9889363a43c3d681d9cd1df9674bc0d78645d1b539f. La rama conserva P30C como historia, pero el constructor exige P30B para no arrastrar el cambio de todas las letras del menú.

Decisión del usuario: recortar el espacio de i sin mover c. Solo ASCII 0x69 en las tres llamadas del menú toma la ruta proporcional CP932 0x8289 (i de P30B: izquierda 0, tinta 2 px, avance 3 px). Todos los demás caracteres conservan la ruta P30B, sin cambios de atlas ni cadenas; Jugar no contiene i y no recibe la conversión. El cambio de avance puede desplazar las letras posteriores a i; no debe mover c ni las letras anteriores, si el origen de dibujo se mantiene fijo. Esto último debe comprobarse en pantalla.

Prueba sintética realizada con el mismo ensamblador y simulador local: 1280 combinaciones (256 valores de byte por 5 retornos, tres de menú y dos externos), todas alcanzan la ruta prevista y conservan los argumentos del glifo salvo i en menú. Stub 88 bytes. No se ejecutó el resto del renderizador ni el juego. Repetir con python test_menu.py desde esta carpeta.

Bloqueo: P30B.iso y P30C.iso no están disponibles en el entorno actual; ZIP japonés disponible truncado, cabecera local anuncia fin de datos comprimidos en 350463450, tamaño observado 343932928 bytes, zipfile no lo abre. No se generó ISO P30D ni SHA de salida ni captura nueva.

Siguiente: recuperar ISO P30B exacta o reconstruir desde originales íntegros, aplicar build_p30d.py, iniciar partida nueva y capturar menú 480x272 (o 2x sin suavizado), comparar posición de c y prefijo Opc con P30B, medir márgenes a ambos lados de i, cotejar Jugar y Seguir, comprobar selección y Culotte. No declarar corrección visual hasta entonces. No fusionar a main.
