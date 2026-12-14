# Uso y cobertura del suelo – provincias de RD

[![Abrir en Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Eliu0731/uso_cobertura/blob/main/mapa_cobertura_colab.ipynb)

Mapas de **uso y cobertura del suelo** de las provincias de la República Dominicana: Esri Land Cover (Sentinel-2, 10 m) sobre relieve Copernicus GLO-30, con los límites oficiales del IGN, gráfico de pastel con el % de cada clase, silueta y leyenda.

Dos diseños, los dos con relieve sombreado en Python o renderizado en Blender (Cycles):
- **Mapa con pastel** (`mapa_cobertura.py`): fondo blanco con sombra, gráfico «% de cobertura», silueta y mosaico de colores.
- **Póster** (`mapa_poster.py`): fondo crema, título a la izquierda, leyenda «porcentaje del territorio», barra de escala y créditos; horizontal o vertical según la forma de la provincia.

## Uso
**Colab:** abre `mapa_cobertura_colab.ipynb` (botón de arriba) y ejecuta las celdas **1, 2 y 3** en orden (clona el repositorio solo y trae siempre la última versión del código). En la celda 3 eliges la **provincia** en una lista desplegable y el **tipo** de mapa (mapa con pastel, póster, póster con relieve de Blender o mapa 3D con Blender), además de calidad, año, relieve y capas, y se genera **solo ese mapa**. Para otro, cambia la lista y vuelve a ejecutar solo la celda 3. El 3D y el póster con relieve de Blender usan la GPU automáticamente (ábrelo con el botón de arriba para que la sesión tenga GPU T4). Debajo hay un panel con botones (opcional; no genera nada hasta pulsar «Generar mapa») y una sección «Avanzado» (forge3d, experimental) que solo corre si marcas `ACTIVAR`, así que «Ejecutar todo» ya no lanza varios mapas a la vez.

**Capas opcionales (pueblos, picos, montañas, ríos, huella construida)**, en el mapa con pastel y en el póster:
```python
generar("Pedernales", limites=lim, pueblos=6, picos=4, montanas=3, rios=True, construida=True)
generar_poster("Pedernales", limites=lim, pueblos=6, picos=4, construida=True, carpeta_datos="datos_capas")
```
`pueblos`/`picos`/`montanas` = cuántos rótulos de cada tipo (GeoNames; no se pisan entre sí); `rios=True` dibuja los ríos de OpenStreetMap; `construida=True` dibuja los edificios (Overture Maps / OpenStreetMap). Los datos se descargan una vez por provincia y quedan en `carpeta_datos`; si una capa no está disponible el mapa sale sin ella. Las capas activas se añaden a los créditos. En terminal: `--pueblos 6 --picos 4 --montanas 3 --rios --construida`. El mapa 3D de Blender todavía no admite capas.

**Panel en Python/Jupyter:** `import panel_cobertura as pc; pc.mostrar()` (o `pc.generar_una("PEDERNALES", "poster", pueblos=6)` sin interfaz).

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
`anio` (2017–2025; por defecto 2025), `quitar_clases` (códigos a ocultar), `titulo`/`subtitulo`, `tinte_relieve`, `exageracion`, `dem`, `pastel`, `limites=dict(archivo=..., campo=...)`. Varias unidades: `"Santo Domingo + Distrito Nacional"` con `titulo="Santo Domingo"`.

Clases: 1 agua · 2 árboles (cobertura boscosa) · 4 vegetación inundada · 5 cultivos · 7 construido · 8 suelo desnudo · 9 nieve/hielo · 10 nubes · 11 pastizal. Los porcentajes del pastel se calculan solo sobre las clases visibles (con `quitar_clases` se renormalizan) y salen de una muestra de la rejilla, no del conteo exhaustivo de píxeles.

`dem`: `"cop30"` (Copernicus GLO-30, por defecto), `"gem15"` (GEM-15 de Google, 15 m), `"terrarium"` (AWS Terrain Tiles/SRTM, ~19 m) o GeoTIFF propios separados por `;`.

Cada provincia tarda varios minutos la primera vez (descarga de cobertura y relieve); queda en caché en `trabajo/`.

## Datos y licencias
- Cobertura: Esri Land Cover 10 m (CC BY 4.0), citar a Esri / Impact Observatory.
- Relieve: Copernicus GLO-30; opcionalmente GEM-15 © Google (CC BY 4.0) o AWS Terrain Tiles.
- Límites: IGN (`provincias.gpkg`, `municipios.gpkg`).
- Capas opcionales: GeoNames (CC BY 4.0), OpenStreetMap (ODbL), Overture Maps (ver la licencia de cada capa).
- Tipografía: Fira Sans y Liberation Serif (carpeta `fuentes/`, licencia OFL).

## Cambios
- 27-nov-2026: se quitó la bandera; subtítulo por defecto «Uso y Cobertura»; créditos «Fuente: Esri Land Cover … y Copernicus GLO-30 | Límite: … | Blender+Claude».
- 28-nov-2026: estilo póster (`mapa_poster.py`).
- Panel de Colab con lista de provincias y capas opcionales (pueblos, picos, montañas, ríos, huella construida); el cuaderno actualiza el código si ya estaba clonado.
- 13-dic-2026: el cuaderno se abre con GPU T4; sin GPU, el 3D y el póster con relieve de Blender se detienen antes de instalar Blender y explican cómo cambiar a T4 (para seguir por CPU: «Permitir CPU» en el panel o `PERMITIR_CPU` en la celda 3).
- 14-dic-2026: Blender usa **siempre la GPU** cuando la sesión la tiene; se quitó la casilla «Usar GPU» del panel, que ahora solo indica si detectó la GPU. El render imprime «Render de Blender con: GPU OPTIX/CUDA (…)» o avisa si fue por CPU (prioriza OptiX y luego CUDA).
- Antes: selector de DEM (`dem=`), niveles de calidad, relieve en Blender y forge3d (experimental).

Los relieves hipsométricos, alpino y de ríos viven en otro repositorio: [Relieve-de-provincias-de-RD-](https://github.com/Eliu0731/Relieve-de-provincias-de-RD-).
