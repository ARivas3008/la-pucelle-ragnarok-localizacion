# P32AX — corrección acumulativa experimental, 2026-12-28

Base P32AW en la rama de integración. La distribución es un XDelta acumulativo 
sobre la ISO original japonesa PSN (SHA-256 en QA_P32AX.json), no sobre una ISO 
inglesa o sobre P32AW. El máster JP→ES existente no se retraduce automáticamente.
Se han conservado 19 de los 23 miembros ISO idénticos respecto a P32AW.

## Incidencias del usuario: estado comprobable

| Incidencia | Cambio y alcance | Estado |
|---|---|---|
| Tienda: precio 0, saldos y productos anómalos | 22 registros de kis.dat reparados, campos originales de juego comprobados en los 253; cuatro descripciones devueltas a su campo. Vara de apoyo 500, Chaqueta fétida 45000, Coraza paladín 300000, Ojo de tirador 13000. El Protector de 84 con saldo 85 deja 1: ese ejemplo no demuestra cobro de 1. | Integrado, QA binaria; compra real pendiente |
| Corrupción inadvertida de datos | 9 tablas examinadas en los campos identificados; 1 byte adicional de mapinfo restaurado. No implica cobertura de campos desconocidos. | QA estática |
| Sí/No tapados por cursor | Rutinas de opciones de omitir escena: desplazamiento de X de 8 a 43 y eliminación de prefijos de espacio | Integrado, pendiente pantalla real |
| Tildes pegadas a izquierda, separación y números | 76 métricas FTD ajustadas a los píxeles reales, tablas del ejecutable sincronizadas; 13924 pares de letras con separación teórica de 1 px; dígitos anchos 0–9 comparten base y=11. No se redibujó la fuente. | QA métrica; otros rótulos numéricos y rutas de render pendientes |
| Páginas huérfanas y ancho TALK | 17 recursos, 1163 bloques, 235 separadores sobrantes retirados; 37978/38325 líneas medibles, 0 exceden su presupuesto; 347 no medibles (83 con cota superior potencialmente excedida). Se conservan encabezados de eventos y proyección de controles no textuales. | Integrado en bloques seguros; residual no certificado |
| Texto incorrecto en otros eventos | La remaquetación no busca diálogos por longitud; solo opera dentro del mismo evento JP, sin intercambiar hablantes ni controles. No demuestra que el máster previo carezca de errores de asociación. | Protección local verificada |
| Udon y Rosenqueen | Udon Yamasemi y Compañía Rosenqueen en registros, carteles y opciones correspondientes; 162 sustituciones de nombre en TALK cuando el evento JP menciona la entidad. Pot-au-Feu se mantiene del avance anterior. | Integrado para casos identificados; glosario global pendiente |
| Mapa | Recuperado wmap_03_Mapa_pulido.txp del material previamente guardado del usuario; 4316 píxeles indexados distintos, únicamente en el área del rótulo; cabecera y paleta iguales; 284 otros miembros del BGPACK idénticos. | Integrado, no redibujado |
| Armad. | Armaduras, nueva cadena con dos referencias corregidas | Integrado |
| PV/PE superpuestos | Dos rutinas ajustadas: gráfico x+4, cifra x+32, barra x+34, ancho 99 manteniendo borde derecho x+133 | Integrado, verificación visual pendiente |
| MAP CLEAR!! y recompensas | ¡Fase superada!, centro X calculado con nueva anchura; Por vencer enemigos | Integrado |
| Centrado vertical de carteles (Combate, Turno, etc.) | No se certifica una corrección general del eje Y en esta compilación | Abierto |
| Nivel +, ¡Reacción!, Cargando de Disgaea 2 | No se sustituye por un diseño inventado ni por fuentes genéricas. Falta recuperar el donante nativo exacto y validar sus límites/paleta. | Abierto |
| Letras comprimidas/iconos gráficos de estadísticas | Los cambios de métrica son de texto, no redibujo de atlas de estadísticas. No se certifica legibilidad de cada rótulo. | Abierto |
| Traducción directa JP→ES integral, inglés/japonés residual | Se conserva el máster anterior, con intervenciones puntuales cotejadas con JP. No se certifica revisión literaria completa ni ausencia de texto residual. | Abierto |
| Ancho dinámico de todos los cuadros, centrado general | Se corrigen casos identificados, no todas las rutinas de UI. | Abierto |

## Reproducción

Se requiere P32AW exacta, ISO JP exacta, packer y dependencias de la rama
P32AW/P32AU previamente publicadas; y el recurso privado del usuario
wmap_03_Mapa_pulido.txp, SHA-256
3ec3374a867ef2193fe5f907f427b83d9c0361c7a299b66db3d080e09dcc4b21.
No se distribuye aquí la ISO ni los recursos extraídos del juego.

    python build_ax.py P32AW.iso JP.iso P32AX.iso packer work QA_P32AX.json wmap_03_Mapa_pulido.txp
    python ../P32AW_INTEGRAL/emit_aw.py JP.iso P32AU.xdelta P32AU.iso P32AX.iso QA_P32AX.json P32AX.xdelta P32AX_reconstruida.iso
    python sync_dlc_ax.py JP.iso P32AW.iso P32AX.iso DLC_JP DLC_AW work_dlc DLC_AX.rar QA_P32AX_DLC.json packer

El XDelta de 63,470,086 bytes fue decodificado por un lector independiente y la ISO reconstruida coincide en SHA-256 con el binario objetivo. Los cuatro DLC fueron sincronizados por identidad JP; sus 253 registros de metadatos de objetos coinciden con los correspondientes originales, y las métricas coinciden con la ISO AX. No se debe confundir una comprobación estática con un betatest de PSP/Android. El entorno no pudo inicializar PPSSPP (SDL/audio); no existe prueba de que todas las pantallas funcionen. No declarar versión final.
