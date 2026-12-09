# Uso y cobertura del suelo – provincias de RD

[![Abrir en Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Eliu0731/uso_cobertura/blob/main/mapa_cobertura_colab.ipynb)

Mapas de **uso y cobertura del suelo** de las provincias de la República Dominicana: Esri Land Cover (Sentinel-2, 10 m) sobre relieve Copernicus GLO-30, con los límites oficiales del IGN, gráfico de pastel con el % de cada clase, silueta y leyenda.

Dos diseños, los dos con relieve sombreado en Python o renderizado en Blender (Cycles):
- **Mapa con pastel** (`mapa_cobertura.py`): fondo blanco con sombra, gráfico «% de cobertura», silueta y mosaico de colores.
- **Póster** (`mapa_poster.py`): fondo crema, título a la izquierda, leyenda «porcentaje del territorio», barra de escala y créditos; horizontal o vertical según la forma de la provincia.

## Uso
**Colab:** abre `mapa_cobertura_colab.ipynb` (botón de arriba), ejecuta las celdas en orden (clona el repositorio solo) y cambia `PROVINCIA`.

**Python:**
```python
from mapa_cobertura import generar
from mapa_poster import generar_poster
lim = dict(archivo="provincias.gpkg", campo="TOPONIMIA")
generar("La Vega", limites=lim)                                  # mapa con pastel
generar_poster("La Vega", limites=lim)                           # póster
generar_poster("La Vega", limites=lim, blender=ruta, gpu=True)   # póster con el relieve renderizado en Blender
```
**Terminal:** `python mapa_cobertura.py "La Vega" --limites provincias.gpkg --campo-limites TOPONIMIA --quitar 4 9`

Instalar dependencias: `pip install -r requirements.txt`. Blender se descarga con `mapa_blender.instalar_blender()` (~350 MB, una vez).

## Parámetros principales
`anio` (2017–2024), `quitar_clases` (códigos a ocultar), `titulo`/`subtitulo`, `tinte_relieve`, `exageracion`, `dem`, `pastel`, `limites=dict(archivo=..., campo=...)`. Varias unidades: `"Santo Domingo + Distrito Nacional"` con `titulo="Santo Domingo"`.

Clases: 1 agua · 2 árboles (cobertura boscosa) · 4 vegetación inundada · 5 cultivos · 7 construido · 8 suelo desnudo · 9 nieve/hielo · 10 nubes · 11 pastizal. Los porcentajes del pastel se calculan solo sobre las clases visibles (con `quitar_clases` se renormalizan) y salen de una muestra de la rejilla, no del conteo exhaustivo de píxeles.

`dem`: `"cop30"` (Copernicus GLO-30, por defecto), `"gem15"` (GEM-15 de Google, 15 m), `"terrarium"` (AWS Terrain Tiles/SRTM, ~19 m) o GeoTIFF propios separados por `;`.

Cada provincia tarda varios minutos la primera vez (descarga de cobertura y relieve); queda en caché en `trabajo/`.

## Datos y licencias
- Cobertura: Esri Land Cover 10 m (CC BY 4.0), citar a Esri / Impact Observatory.
- Relieve: Copernicus GLO-30; opcionalmente GEM-15 © Google (CC BY 4.0) o AWS Terrain Tiles.
- Límites: IGN (`provincias.gpkg`, `municipios.gpkg`).
- Tipografía: Fira Sans y Liberation Serif (carpeta `fuentes/`, licencia OFL).

## Cambios
- 27-nov-2026: se quitó la bandera; subtítulo por defecto «Uso y Cobertura»; créditos «Fuente: Esri Land Cover … y Copernicus GLO-30 | Límite: … | Blender+Claude».
- 28-nov-2026: estilo póster (`mapa_poster.py`).
- Después: selector de DEM (`dem=`), niveles de calidad, relieve en Blender y forge3d (experimental).

Los relieves hipsométricos, alpino y de ríos viven en otro repositorio: [Relieve-de-provincias-de-RD-](https://github.com/Eliu0731/Relieve-de-provincias-de-RD-).
