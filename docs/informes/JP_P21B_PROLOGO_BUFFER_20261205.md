# P21B — recuperación del prólogo y reparación de TALK

## Base y alcance
JP PSN original SHA256 `304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1`. P19B SHA256 `bba2750c5250734d8256e89f403d26f955bfc40fa5eb8612564af21d4ef2ada8`. Se preservan las 75 499 inserciones físicas y los contenedores START/SCRIPTPACK de P19B. Solo se alteran EBOOT.BIN y ANMPACK.DAT; comprobación de identidad fuera de los intervalos autorizados.

## Causa y reparación
Reserva original TALK de 155000 bytes (0x25D78), insuficiente frente a talk01_jp.dat traducido de 231628 bytes y máximo de 249679 bytes. Se adaptaron al ejecutable JP nueve puntos equivalentes de la reparación RC041: 0x0884250c, 0x08844ec8, 0x0884667c, 0x088466f4, 0x08846894, 0x088468d4, 0x088475d0, 0x08847b30 y 0x08853814. Instrucción 0x3c020002 -> 0x3c020004, nueva reserva 286072 bytes (0x45D78); resto de las ventanas cotejado.

## Prólogo
Reconstrucción a partir del texto P07 de once líneas, geometría nativa y sombras, con Noto Serif Condensed Bold; rótulo Presenta con Liberation Serif Bold. No se recuperó el delta exacto P09, por lo que no se declara identidad binaria con P09. Miembro anm3000.dat de 283008 bytes, offset ISO 483827712, 64395 bytes modificados. SHA256 nuevo `512565c67f7ec9a73386fbe40443e4b4c4632b8a23ab965bcc11478595d6c4ca`. P21 y P21B tienen el mismo recurso gráfico.

## Pruebas
PPSSPP: Presenta y narración visible en P21; en P21B, partida nueva, transición correcta al patio de la iglesia, tres personajes y tres intervenciones en español. Cero mensajes Bad memory access en la ejecución P21B, frente a 99 en el ensayo anterior P20. P21B se ejecutó con perfil limpio, sin DLC cargados durante la prueba. No equivale a un recorrido completo. Se observa solapamiento residual de los caracteres finales de una tercera línea con el icono de avance; requiere ajuste de ancho y tipografía. No se recuperaron los otros atlas históricos ni menús EBOOT.

## Entrega privada
ISO P21B 652230656 bytes, SHA256 `7e232b003977f22a861347fcbaa3d41b088279d893ce8df94c858fde61ee566e`. EBOOT SHA256 `8336e0f106537023255d16246d53495609a826b6edf6f797bf7c997072a30335`. Parcheador Windows x64 compilado, motor equivalente Linux probado reproduciendo los cinco hashes de ISO y cuatro EDAT. EXE verificado en cuanto a payloads embebidos, no ejecutado en Windows. ZIP privado experimental de 40426560 bytes, SHA256 `3ef97c6833a4f5b4595177266d08842d2cb7206fba81c65af80c9a7186aa420c`. Incluye código, instrucciones y evidencia. No se distribuye la ISO ni se publican recursos comerciales completos. Base main intacta. QA integral pendiente.
