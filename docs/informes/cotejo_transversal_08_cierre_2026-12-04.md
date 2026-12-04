# Cierre del cotejo transversal — octava pasada (2026-12-04)

Base dd4ea8eec95beb63b5a89a590c3c5c9cafab3a8f. Recuento remoto de parejas por offset, posterior a lotes A y B: 1147/1149 coincidencias literales (99,83 %). 162 de 164 diferencias armonizadas. 100 % de los candidatos de esta métrica examinados, no 100 % de traducción integral ni de QA.

| Recurso | Coincidentes | Total | Diferencias |
|---|---:|---:|---:|
| skill.dat | 79 | 80 | 1 |
| kis.dat | 257 | 257 | 0 |
| ritem.dat | 208 | 208 | 0 |
| com.dat | 146 | 146 | 0 |
| magic.dat | 457 | 458 | 1 |
| Total | 1147 | 1149 | 2 |

## Excepciones
- skill.dat, offset 5873, ISO 14622 / DLC 1834: la familia occidental especifica +1, el japonés solo aumento de eficacia. Se conserva la diferencia; verificar valor real en tabla binaria o en combate. No se deduce la mecánica solo del texto.
- magic.dat, ISO 13482 / DLC 671: mismo texto verbal, distinto prefijo 1. Se conserva el prefijo según fuente. Coincidencia verbal de magic.dat 458/458; falta confirmar función del prefijo y representación.

## Ajuste final
Se armonizan HP, SP, ATK, SPD y HIT en las descripciones con los nombres de sus objetos (13343–13358). Se documentan ambas excepciones en las cuatro filas afectadas, sin cambiar sus estados ni textos.

## Límites
Las transcripciones y nombres compuestos señalados en 08a/08b y la mecánica de 必殺攻撃 siguen sujetos a comprobación. No se han ejecutado el validador global de Python, la prueba de capacidad, PPSSPP ni el cotejo de todos los registros sin pareja. No se modifica main ni binarios. La igualdad textual no prueba fidelidad total.
