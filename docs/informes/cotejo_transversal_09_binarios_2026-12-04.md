# Novena pasada — cierre de las dos excepciones del cotejo (2026-12-04)

Base: f1f545a1688179fca63ff6a9428e40dee6a665be. Se inspeccionaron localmente, sin modificar los originales, la ISO japonesa PSN, la ISO occidental v1.1.2 y los cuatro EDAT DL_JP_00 a DL_JP_03. Se descomprimió START_JP.LZS y se leyó su índice de 36 entradas (offset base 0x490); para DLC se abrió primero el NISPACK.

## Evidencia binaria

- skill.dat, offset 5873, registro 62 (base cero), stride 94: JP y los cuatro DLC contienen el nombre 浄化パワー＋１ y la descripción 浄化するときの効果がＵＰします（浄化時）; la occidental contiene Purify Power＋１ y Purify power increases by １. Los primeros 16 bytes del registro son idénticos entre ambas ISO: `02 00 00 00 42 0f 09 00 00 00 00 00 01 00 00 00`. SHA256 del recurso japonés y de los cuatro DLC: `34360a3977c48163dd52a7301637372956ca20e4cd763958d632ab83d2cf1dee`. Occidental: `8df0acaff462429663138dc75773a709e1548d5d751ad0649a5283a9c8fc8944`. Se armonizan 1834/14622: «Aumenta la potencia de purificación en 1.». El valor se sustenta en el nombre y la contraparte; no se declara descifrada la fórmula interna ni probado el efecto en combate. La descripción japonesa se repite en otros niveles, por lo que la corrección numérica queda circunscrita al offset 5873.
- magic.dat, offset 6429, registro 55 (base cero), stride 116: JP y cuatro DLC empiezan por `87 40` (① en CP932) y contienen ①プリエとの連携技. La ISO occidental empieza por `41 20` (A y espacio) y contiene A combination attack with Prier. Los primeros 18 bytes no textuales de ambas ISO coinciden: `fc 00 e5 0c 2d 0c 58 04 50 04 04 00 0a 00 5a 00 23 00`. SHA256 JP `c0b62a1a453d88fd9b09c638701012861e91b47bbf7898a5203f055c5035f5c9`; occidental `9018e9c5ea277ad1acd5f9a2a9d10120c3d5864a1ee45d8fe789166b8a138fe3`. NFKC transforma ① en 1, de ahí el prefijo del catálogo. Se conserva 671 con 1 y 13482 sin prefijo; el método conservar_icono recupera ① de los bytes originales. No se ha comprobado su visualización en PPSSPP.

## Métrica de la octava pasada actualizada

Sobre los mismos 1149 pares previamente examinados (no un nuevo inventario completo):

| Recurso | Literal | Equivalencia editorial |
|---|---:|---:|
| skill.dat | 80/80 | 80/80 |
| kis.dat | 257/257 | 257/257 |
| ritem.dat | 208/208 | 208/208 |
| com.dat | 146/146 | 146/146 |
| magic.dat | 457/458 | 458/458 |
| Total | 1148/1149 (99,91 %) | 1149/1149 (100 %) |

No queda ninguna de las dos discrepancias anteriores sin decisión editorial sustentada. La diferencia literal restante es una variante técnica documentada, no una omisión. No se altera el denominador ni se convierte el icono en texto ordinario para alcanzar igualdad artificial.

## Límites

Se tocaron solo cuatro filas de revisión, con dos textos de magia conservados y uno de habilidad armonizado; sin cambios en entradas, maestros, glosario, ISO, DLC o main. No equivale al cierre de registros sin pareja, nombres provisionales, capacidad real con el codificador del juego, revisión integral de activos o betatesting. El QA de corpus del commit base (run 47420471648) pasó en GitHub Actions, sin modo estricto en push; esta pasada requiere su propia ejecución. No se certifica integración ni juego en pantalla.
