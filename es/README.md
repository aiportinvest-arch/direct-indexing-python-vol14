# Direct Indexing: construya su cuenta solo hasta donde llega la evidencia — código de la edición de código en Python, tomo 13

Autor: Jason Lee. Scripts de los experimentos y sus resultados, una carpeta por capítulo.

| Carpeta | Capítulo | Scripts |
|---|---|---|
| `ch01/` | Capítulo 1  Quién elige las acciones de mi cuenta y quién las mantiene | 3 |
| `ch02/` | Capítulo 2  Tres formas de imitar un índice | 3 |
| `ch03/` | Capítulo 3  Tres ramas de la personalización: factores, ESG y elección de una gestora | 3 |
| `ch04/` | Capítulo 4  Rendimiento acumulado y desempeño ajustado por riesgo | 3 |
| `ch05/` | Capítulo 5  Qué tan profundo cayó y qué tan de cerca siguió | 2 |
| `ch06/` | Capítulo 6  Criterios fijados antes de los resultados: desempeño superior, indistinguible y desempeño inferior con el mismo tamaño | 3 |
| `ch07/` | Capítulo 7  Número de acciones y tracking error | 3 |
| `ch08/` | Capítulo 8  El precio de personalizar excluyendo | 2 |
| `ch09/` | Capítulo 9  Cómo funciona la venta con pérdida: primero una simulación | 3 |
| `ch10/` | Capítulo 10  La venta con pérdida en la práctica: dos años de precios | 3 |
| `ch11/` | Capítulo 11  Cuentas pequeñas y el costo de retocar a menudo | 3 |
| `ch12/` | Capítulo 12  Tres enfoques comparados y la ventaja que desaparece tras los costos | 4 |
| `ch13/` | Capítulo 13  Casos públicos y estudios publicados | 3 |
| `ch14/` | Capítulo 14  Qué revisar primero en su propia situación | 3 |
| `ch15/` | Capítulo 15  Construir mi propio criterio: seis pantallas paso a paso | 4 |
| `ch16/` | Capítulo 16  Lo que este sitio no puede decirle | 3 |

## Cómo ejecutar

Python 3.10 o posterior; vea requirements.txt (los scripts del capítulo 2 necesitan scipy). Algunos scripts usan además Node.js.

```
python -B ch01/<script>.py
```

- Los scripts con datos sintéticos funcionan solos. Sus cifras las genera el script y no son rendimiento real.
- Los scripts que leen el código del sitio necesitan la variable de entorno `AIPORT_ROOT` (la carpeta del código del sitio, que no se incluye). Sin ella, lea los resultados guardados en `out/`.
- Material educativo; no es asesoramiento de inversión.

## Licencia

MIT (LICENSE)
