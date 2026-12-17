# P32AI — exportación acumulativa XDelta / VCDIFF

Conversión determinista de los cinco payloads LPCOPY03 existentes a VCDIFF RFC 3284. No altera P32AI. ISO japonesa original ULJS00244; no ISO inglesa. Desde este directorio:

```sh
for k in ISO DLC0 DLC1 DLC2 DLC3; do
  python xdelta/convertir_xdelta.py payload/$k.gz $k.xdelta
done
```

Aplicación: `xdelta3 -d -s original.iso ISO.xdelta salida.iso`. Cada DLC se aplica al EDAT original correspondiente. PARAM.PBP se conserva intacto.

Verificación local: los cinco destinos se reconstruyeron a partir de los originales con decodificador VCDIFF independiente y coincidieron con los SHA-256 de P32AI. CLI xdelta3 y Delta Patcher no estaban instalados, por lo que no se ejecutaron. Estado experimental, sin cambios gráficos nuevos.

| Parche | Bytes | SHA-256 |
|---|---:|---|
| ISO.xdelta | 31727409 | 291bd4fefa189d4115b39016b2598c0ccaaa2a1d57c6800e4c318d5432f01c37 |
| DLC0.xdelta | 341489 | 601c508601febdb172d6808f00a1473b837550f84660ccab994c4e3148d05042 |
| DLC1.xdelta | 345466 | 3a1ce6819c5543013b1bc2f7a675a866b242df8b9b2acbb9d583a5d0a40bd93a |
| DLC2.xdelta | 349254 | 06b6d9edc8f88044f13db5a3950ffdc1a56126d47a39a560815ad6548ccf1a85 |
| DLC3.xdelta | 353065 | 8b0bc64615b9534a1b904992b2e45020aff0a9ccd0e3e0c63005ee2ca7691ffa |

Los binarios VCDIFF se distribuyen en el ZIP entregado; este repositorio conserva los cinco payloads originales y su conversor reproducible.