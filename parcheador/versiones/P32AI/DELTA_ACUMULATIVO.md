# P32AI — delta acumulativo directo

Paquete de entrega: `P32AI_delta_acumulativo_JP_ES.zip` (1962859 bytes), SHA-256 `22974efd095823a31f98e4aefbe09758e7e45486673522588f8c420b6c040dc9`. Es un empaquetado de los cinco deltas existentes, no una nueva revisión de la ISO.

Los cinco blobs de `payload/` se cotejaron con los blobs Git calculados desde el paquete local:

| Archivo | Blob Git SHA-1 |
|---|---|
| ISO.gz | 892af28ede8b9ed483c8935a8e2716cd4442798b |
| DLC0.gz | e2b5943b15b2a7ef309f5cfc39284b3540fc2af9 |
| DLC1.gz | 5f3b1b64fbbb8c2de55f6fe24172f853d6a6dcaa |
| DLC2.gz | 5c010b4293d7f548b361582ed155d8b8d7992cad |
| DLC3.gz | 4ac6a3b3ef0e6f1c0cc92cf86fbc156c53911893 |

Instalación desde ISO JP original y carpeta ULJS00244 original (incluye PARAM.PBP):

```sh
python instalar.py original.iso ULJS00244 salida --experimental
```

Formato LPCOPY03 + gzip. No requiere ninguna versión anterior. `manifest.json` fija SHA-256 de origen, delta y destino. La reconstrucción 5/5 consta en QA.json. Se conserva la candidata experimental P32AI, incluido todo el avance efectivamente integrado. El cotejo editorial gráfico del usuario se considera aprobado; no se incorporan datos históricos no recuperados del mapa, epílogo, cartel de cueva e indicadores amarillos. No se afirma una nueva prueba PPSSPP ni se modifica main.
