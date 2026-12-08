# P31C — auditoría técnica previa a reinserción
Base: P31B, commit 9dcfc620c1960f4e80598b2da1591bc3d7b45c33. No modifica las versiones previas ni los maestros.

## Resultado comprobado en fuentes
- 130 registros contrastados; 21 exactos y 109 diferentes.
- 43 exceden la distancia hasta el siguiente offset auditado (incluido el NUL reservado); no pueden recuperarse mediante ampliación local sin mover otras cadenas.
- 58 requieren medir la reserva binaria real; la cota no garantiza espacio libre.
- 8 contienen U+2014 (raya) no admitida por CP932 ni por CODES de FontB. U+2015 es una alternativa técnica candidata, nunca automática: confirmar glifo y apariencia, conservar maestro.
- P30E limita su despacho a tres direcciones de retorno del menú inicial. No extender globalmente el hook sin identificar llamadores y regresiones.

## Herramienta
AUDITORIA_130.json conserva las 130 comparaciones. auditar_runtime.py exige ISO y EBOOT P31B exactos, comprueba las reservas contiguas, cobertura de glifos y marcadores, mide tinta y enumera llamadas JAL directas candidatas. No modifica binarios. No demuestra referencias interiores, llamadas indirectas, alcance real ni ajuste visual. La propuesta de ancho+1 no constituye un parche.

Desde esta carpeta:
    python auditar_runtime.py --self-test
    python auditar_runtime.py /ruta/P31B.iso --output /ruta/QA_P31C.json

## Estado de validación
Comparación de fuentes ejecutada sobre los CSV y variantes reales del repositorio. Prueba local de CP932: U+2014 no codificable. La ISO P31B exacta y sus archivos temporales de sesiones anteriores no están disponibles en el entorno actual. El nuevo script no se ha ejecutado contra esa ISO ni se ha realizado un nuevo arranque en PPSSPP. No se declara candidata jugable P31C ni corrección visual.
Siguiente paso técnico: obtener P31B exacta, ejecutar el diagnóstico, verificar referencias y reservas; instrumentar llamadores interiores específicos; reubicar textos que excedan reserva solo tras verificar todos los punteros. Validar opciones, combate, tiendas, entrenamiento, fin de partida y DLC en PPSSPP. No fusionar main.
