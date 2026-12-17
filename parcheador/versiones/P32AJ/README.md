# P32AJ — Arranque sin cargar DLC JP incompatibles

## Corrección
Se conservan todos los datos P32AI. En EBOOT.BIN (LBA 345527) se modifican seis bytes: offsets 762392/3, 762424/5, 762456/7, JP por ES. Las tres rutas DL_JP_%02d.EDAT pasan a DL_ES_%02d.EDAT. El ID de juego y el directorio de guardado no se modifican. No se enmascaran accesos nulos. Los EDAT originales permanecen intactos y el ejecutable no los encuentra por nombre.

## Reproducción sin ISO en repositorio
Desde parcheador/versiones:

```sh
python P32AJ/fix.py P32AI/payload/ISO.gz P32AJ/ISO.gz
python P32AI/xdelta/convertir_xdelta.py P32AJ/ISO.gz P32AJ/P32AJ_JP_ES.xdelta
```

Aplicar al original JP SHA256 304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1.

- ISO destino: 716703744 bytes, SHA256 14cd96fceb36f90f3341c479d751e2caeed3c2bbecbd52e153bf9235090e2b1e, CRC32 4454B7E1.
- EBOOT SHA256 86f0ae3713933cc64fe43564944cba5d4bbe763124c12047962c6858a6a83a0d.
- LPCOPY03 gzip SHA256 26c619d4af1bb305626bddd4ca5df62dd892d671081b80572ca7e55f344a7247 (la cabecera gzip puede variar según la versión de Python).
- VCDIFF SHA256 06f1d0aac64b1c854806199909f6dd0b282aa72ab980d6d9e6ee252b62ef535f, 31727427 bytes. Decodificación independiente a ISO, SHA256 exacto, 1652 ventanas.

## QA
PPSSPP 1.20.4 Linux x64, OpenGL software, SDL audio deshabilitado por interposición local, perfil privado con los cuatro DLC originales en PSP/GAME/ULJS00244, FastMemory=False e IgnoreBadMemAccess=False. El log registra búsqueda DL_ES_00 a 09 y arranque hasta introducción; cero mensajes Bad memory access durante prueba. Android ARM64 PPSSPP 2.0 aún no validado. No se prueba campaña completa ni compatibilidad con EDAT traducidos renombrados DL_ES_*. No se publica ISO comercial. El XDelta se entrega por separado; el repositorio permite reconstruirlo desde los deltas existentes.

Para usuarios que quieran únicamente la ISO: no instalar ni renombrar DLC. Si se desean DLC posteriormente, la nueva convención de nombres necesita pruebas específicas antes de recomendar su instalación.
