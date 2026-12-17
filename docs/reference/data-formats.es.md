# Formatos de datos

Todas las exportaciones tabulares usan texto UTF-8 separado por comas; al leer archivos se descartan filas con valores no finitos (`NaN` o `Inf`).

## CSV de contornos

Exportado por `ContourCreator` y leído por `CloudGenerator` o `CloudViewer`.

=== "Región única"

    ```csv
    x,y
    0.4571,0.8178
    0.4559,0.8166
    0.4547,0.8166
    ```

    Si falta la columna `region`, `read_cloud_data` asigna la Región `1` con etiqueta `boundary`.

=== "Múltiples regiones (recomendado)"

    ```csv
    x,y,region
    0.4571,0.8178,1
    0.4559,0.8166,1
    0.3120,0.4480,2
    ```

    La Región `1` representa la frontera exterior; las regiones `2+` corresponden a islas o polígonos desconectados.

## CSV de nube clasificada

Generado por `CloudGenerator` para su uso en `CloudViewer`, `NeighborsCalculator` y `mGFD`.

```csv
x,y,region,classification
0.123400,0.567800,1,boundary
0.222200,0.333300,1,interior
0.310500,0.451200,2,boundary
```

| Columna | Tipo | Valores admitidos |
|---|---|---|
| `x` | flotante | Coordenada horizontal |
| `y` | flotante | Coordenada vertical |
| `region` | entero o cadena | Identificador de partición |
| `classification` | cadena | `boundary` o `interior` |

## CSV de vecinos

Generado por `NeighborsCalculator` como `<nombre>_n<k>_<marca>_neighbors.csv`:

```csv
point_idx,neighbor_1,neighbor_2,neighbor_3,neighbor_4,neighbor_5,neighbor_6
0,14,1,28,15,2,29
1,0,15,2,14,16,3
```

Los índices corresponden a filas base cero del CSV original. En regiones pequeñas o de un solo nodo, las ranuras sobrantes llevan `-1`.

## Formatos vectoriales y de proyecto en ContourCreator

- **Proyecto JSON (`.mgfd`)**: guarda metadatos de la imagen, polígonos confirmados, colores de visualización, nombres de región y opciones de normalización para reanudar sesiones.
- **GeoJSON (`.geojson`)**: objeto `FeatureCollection` conforme a RFC 7946 con anillos poligonales cerrados y propiedad `region`.
- **SVG (`.svg`)**: documento vectorial con elementos `<path>` o `<polygon>` en `ContourCreator`, o círculos `<circle>` por región en `CloudViewer`.
- **DXF (`.dxf`)**: archivo ASCII CAD con entidades `LWPOLYLINE` cerradas por región.
