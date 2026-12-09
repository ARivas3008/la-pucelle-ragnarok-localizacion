# P32H — reinserción de atributos aprobados

Estado: constructor publicado y verificado sobre ISO japonesa original en laboratorio; ISO acumulativa P32H todavía no generada. La P32G exacta no se pudo recuperar como archivo binario en esta sesión. El constructor de producción rechaza la ISO original y cualquier entrada que no coincida con SHA-256 928c8385e6c74268fc4752275556c1237ecba3375308f6033c5add585bdcde09.

Python 3.11+, sin dependencias externas:
```sh
python build_p32h.py P32G.iso P32H.iso
```

Se aplica el delta aprobado por el usuario, sin ajustes artísticos adicionales, a item.txp en START_JP.LZS. Se conserva la paleta, el tamaño de textura y el índice de miembros; se recodifica solo una ventana del flujo comprimido con referencias no solapadas. El nuevo START se agrega al final de la ISO y se actualiza su registro ISO9660 y tamaño de volumen, sin modificar los demás miembros. El constructor compara todos ellos antes de publicar el archivo de salida.

Prueba de laboratorio: ISO JP auténtica, se verificó el rechazo por producción y se cambiaron únicamente las constantes de autenticación en memoria para probar el algoritmo completo. 35/35 miembros restantes de START y 22/22 miembros restantes de ISO idénticos; 230 bytes de textura, 333 píxeles, +1 byte de START comprimido. ISO de prueba eliminada. No publicar ISO ni recursos comerciales. No se ha probado en PPSSPP, ni se ha hecho merge a main. Falta ejecutar con P32G exacta y validar visualmente los ocho iconos.
