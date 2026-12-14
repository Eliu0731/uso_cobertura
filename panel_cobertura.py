"""Panel interactivo (ipywidgets) para Colab: elegir la provincia de una lista y generar su mapa de uso y cobertura.

    import panel_cobertura as pc
    pc.mostrar()

Tipos: mapa con pastel (relieve sombreado + gráfico), póster (hoja con leyenda y escala; relieve opcional con Blender) y mapa 3D con Blender.
Capas opcionales sobre el mapa con pastel y el póster: pueblos, picos, montañas, ríos y huella construida (el 3D no las admite todavía).
Fondo a elegir para todos los tipos (blanco, crema, gris claro, arena, gris oscuro, azul noche, negro o un color propio); con fondo oscuro el texto pasa a claro.
Los límites son los oficiales del IGN (provincias.gpkg)."""
import os, shutil, subprocess, time, traceback

AQUI = os.path.dirname(os.path.abspath(__file__))
LIMITES = dict(archivo=os.path.join(AQUI, "provincias.gpkg"), campo="TOPONIMIA")
DEMS = {"Copernicus GLO-30 (30 m)": "cop30", "GEM-15 de Google (15 m, más detalle)": "gem15", "SRTM / Terrarium (~19 m)": "terrarium"}
CALIDAD_POSTER = {"borrador (3000 px)": 3000, "buena (4500 px)": 4500, "impresión 30 cm (6000 px)": 6000}
CALIDAD_3D = {"borrador (1800 px, 16 muestras)": (1800, 16), "buena (3000 px, 32 muestras)": (3000, 32), "alta (3600 px, 40 muestras)": (3600, 40)}
ANIOS = list(range(2025, 2016, -1))
# fondo: None = el de cada tipo (blanco en el mapa con pastel y el 3D, crema en el póster)
FONDOS_PANEL = [("automático (blanco; crema en el póster)", None), ("blanco", "blanco"), ("crema", "crema"), ("gris claro", "gris claro"), ("arena", "arena"),
                ("gris oscuro", "gris oscuro"), ("azul noche", "azul noche"), ("negro", "negro"), ("color propio…", "propio")]


def provincias():
    """Lista [(etiqueta, valor)] de las provincias del IGN, en orden alfabético."""
    from pyogrio import read_dataframe
    d = read_dataframe(LIMITES["archivo"], read_geometry=False)
    nombres = sorted(set(str(v) for v in d[LIMITES["campo"]]), key=lambda s: s.lower())
    return [(n.title().replace(" De ", " de ").replace(" Del ", " del "), n) for n in nombres]


def nombre_gpu():
    try:
        r = subprocess.run(["nvidia-smi", "--query-gpu=name", "--format=csv,noheader"], capture_output=True, text=True, timeout=10)
        return r.stdout.strip().splitlines()[0] if r.returncode == 0 and r.stdout.strip() else None
    except Exception: return None


COMO_PONER_GPU = "Entorno de ejecución → Cambiar tipo de entorno → Acelerador de hardware: GPU T4 → Guardar"
MSG_SIN_GPU = ("Esta sesión de Colab no tiene GPU y este mapa usa Blender, que por CPU tarda muchísimo más. "
               f"Cambia a GPU: {COMO_PONER_GPU}, y vuelve a ejecutar desde la celda 1. "
               "Si de verdad quieres seguir por CPU, marca «Permitir CPU» en el panel y vuelve a generar.")


class SinGPU(RuntimeError):
    """El mapa necesita Blender, no hay GPU y no se permitió seguir por CPU."""


def revisar_gpu(usa_blender, permitir_cpu=False):
    """Devuelve el nombre de la GPU (o None). Si el mapa usa Blender, no hay GPU y permitir_cpu es False, se detiene con SinGPU
    antes de instalar Blender, con un mensaje que explica cómo pasar a GPU T4."""
    g = nombre_gpu()
    if usa_blender and not g and not permitir_cpu: raise SinGPU(MSG_SIN_GPU)
    return g


def generar_una(provincia, tipo="pastel", anio=2025, dem="cop30", calidad=None, titulo=None, subtitulo=None, autor=None, progreso=None, blender=None, gpu=None,
                carpeta="salidas_cobertura", trabajo="trabajo_cobertura", carpeta_datos="datos_capas",
                pueblos=0, picos=0, montanas=0, rios=False, construida=False, relieve_bl=False, orientacion="auto", fondo=None):
    """Genera UN mapa y devuelve la ruta del archivo. tipo: "pastel", "poster" o "3d". Las capas (pueblos…construida) valen para "pastel" y "poster".
    fondo: None = el de cada tipo; o "blanco", "crema", "gris claro", "arena", "gris oscuro", "azul noche", "negro" o "#rrggbb".
    gpu=None (por defecto): Blender usa la GPU siempre que la sesión tenga una."""
    if gpu is None: gpu = bool(nombre_gpu())
    import mapa_cobertura as mc, mapa_poster as mp
    P = progreso or (lambda f, t="": None)
    os.makedirs(carpeta, exist_ok=True); slug = mc._slug(provincia)
    P(0.08, "Descargando cobertura y relieve (la primera vez tarda; después queda en caché)…")
    if tipo == "pastel":
        sal = os.path.join(carpeta, f"mapa_{slug}_cobertura.jpg")
        mc.generar(provincia, salida=sal, trabajo=trabajo, anio=anio, dem=dem, autor=autor, mostrar=False, limites=LIMITES, titulo=titulo or None, subtitulo=subtitulo or None,
                   pueblos=pueblos, picos=picos, montanas=montanas, rios=rios, construida=construida, carpeta_datos=carpeta_datos, fondo=fondo)
    elif tipo == "poster":
        sal = os.path.join(carpeta, f"poster_{slug}_cobertura.jpg")
        ancho_bl, muestras_bl = {"borrador (3000 px)": (2400, 16), "buena (4500 px)": (3000, 32)}.get(calidad, (3600, 40))   # calidad del render de Blender
        mp.generar_poster(provincia, salida=sal, trabajo=trabajo, anio=anio, dem=dem, limites=LIMITES, titulo=titulo or None, subtitulo=subtitulo or "Uso y Cobertura",
                          orientacion=orientacion, lado_largo=CALIDAD_POSTER.get(calidad, 6000), elaboracion=autor or None, mostrar=False,
                          blender=blender if relieve_bl else None, gpu=gpu, ancho_render=ancho_bl, muestras=muestras_bl,
                          pueblos=pueblos, picos=picos, montanas=montanas, rios=rios, construida=construida, carpeta_datos=carpeta_datos, fondo=fondo)
    else:
        import mapa_blender as mb
        ancho, muestras = CALIDAD_3D.get(calidad, (1800, 16))
        sal = os.path.join(carpeta, f"mapa_{slug}_cobertura_blender.jpg")
        mb.generar_blender(provincia, salida=sal, trabajo=trabajo + "_bl", anio=anio, dem=dem, autor=autor, ancho=ancho, muestras=muestras, gpu=gpu, blender=blender,
                           mostrar=False, limites=LIMITES, fondo=fondo)
    P(1.0, "Listo"); return sal


def mostrar(carpeta="salidas_cobertura"):
    import ipywidgets as W
    from IPython.display import display, Image as IPImage, clear_output
    estado = dict(blender=None, gpu=nombre_gpu())
    est = {"description_width": "120px"}
    ancho = lambda: W.Layout(width="440px")          # un Layout propio por control: si lo compartieran, ocultar uno los ocultaría a todos
    import mapa_cobertura as mc
    dd_prov = W.Dropdown(options=provincias(), description="Provincia", layout=ancho(), style=est)
    t_otra = W.Text(value="", description="Unir (opcional)", placeholder="p. ej. Santo Domingo + Distrito Nacional", layout=ancho(), style=est)
    tb_tipo = W.ToggleButtons(options=[("Mapa con pastel", "pastel"), ("Póster", "poster"), ("3D (Blender)", "3d")], description="Tipo", style={"description_width": "120px", "button_width": "150px"})
    dd_anio = W.Dropdown(options=ANIOS, value=2025, description="Año (Esri)", layout=W.Layout(width="260px"), style=est)
    dd_dem = W.Dropdown(options=list(DEMS.items()), value="cop30", description="Relieve (DEM)", layout=ancho(), style=est)
    dd_cal = W.Dropdown(options=list(CALIDAD_POSTER), value="impresión 30 cm (6000 px)", description="Calidad", layout=ancho(), style=est)
    dd_ori = W.Dropdown(options=[("automática", "auto"), ("vertical", "vertical"), ("horizontal", "horizontal")], description="Orientación", layout=W.Layout(width="300px"), style=est)
    t_tit = W.Text(value="", description="Título", placeholder="vacío = nombre de la provincia", layout=ancho(), style=est)
    t_sub = W.Text(value="", description="Subtítulo", placeholder="vacío = el de cada tipo de mapa", layout=ancho(), style=est)
    t_aut = W.Text(value=mc.AUTOR, description="Elaboración", placeholder="vacío = sin firma en los créditos", layout=ancho(), style=est)
    dd_fondo = W.Dropdown(options=FONDOS_PANEL, value=None, description="Fondo", layout=ancho(), style=est)
    cp_fondo = W.ColorPicker(value="#f5f0e4", description="Color propio", concise=False, layout=W.Layout(width="300px", display="none"), style=est)
    def cambia_fondo(_): cp_fondo.layout.display = "" if dd_fondo.value == "propio" else "none"
    dd_fondo.observe(cambia_fondo, names="value")
    cb_pueblos = W.Checkbox(value=False, description="Pueblos", indent=False); cb_picos = W.Checkbox(value=False, description="Picos", indent=False)
    cb_mont = W.Checkbox(value=False, description="Montañas", indent=False); cb_rios = W.Checkbox(value=False, description="Ríos", indent=False)
    cb_cons = W.Checkbox(value=False, description="Huella construida", indent=False)
    n_pue = W.BoundedIntText(value=6, min=1, max=20, description="cuántos", layout=W.Layout(width="150px"), style={"description_width": "60px"})
    n_pic = W.BoundedIntText(value=4, min=1, max=15, description="cuántos", layout=W.Layout(width="150px"), style={"description_width": "60px"})
    capas_lbl = W.HTML("<span style='font:12px sans-serif;color:#555'>Capas opcionales (GeoNames / OpenStreetMap / Overture Maps; se descargan una vez por provincia):</span>")
    capas_caja = W.VBox([capas_lbl, W.HBox([cb_pueblos, n_pue, cb_picos, n_pic]), W.HBox([cb_mont, cb_rios, cb_cons])])
    cb_bl = W.Checkbox(value=False, description="Relieve del póster renderizado con Blender (más realista, más lento)", indent=False, layout=W.Layout(width="520px"))
    cb_cpu = W.Checkbox(value=False, description="Permitir CPU (mucho más lento)", indent=False)
    cb_desc = W.Checkbox(value=True, description="Descargar al terminar", indent=False)
    # sin casilla: Blender usa siempre la GPU cuando la sesión la tiene; esto solo informa
    html_gpu = W.HTML(f"<span style='font:12px sans-serif;color:#2a7'><b>GPU detectada: {estado['gpu']}</b>. Blender la usará.</span>" if estado["gpu"] else
                      "<span style='font:12px sans-serif;color:#b00'><b>Sin GPU en esta sesión.</b> El 3D y el relieve de Blender se detendrán antes de empezar. "
                      f"Para usar la GPU: {COMO_PONER_GPU}, y vuelve a ejecutar desde la celda 1. Para seguir por CPU a propósito, marca «Permitir CPU».</span>")
    b_gen = W.Button(description="Generar mapa", button_style="primary", icon="map", layout=W.Layout(width="200px"))
    barra = W.FloatProgress(value=0, min=0, max=1, description="Progreso", bar_style="info", layout=W.Layout(width="520px"), style=est)
    etq = W.HTML("<span style='font:12px sans-serif;color:#555'>En espera</span>")
    out = W.Output()
    hist = W.Dropdown(options=[], description="Ya generados", layout=W.Layout(width="520px"), style=est)
    b_redesc = W.Button(description="Descargar", icon="download", layout=W.Layout(width="130px"))

    def prog(f, t=""):
        barra.value = max(0.0, min(1.0, f)); etq.value = f"<span style='font:12px sans-serif;color:#333'><b>{int(barra.value * 100)} %</b> · {t}</span>"

    def cambia_tipo(_):
        t = tb_tipo.value
        usa_bl = t == "3d" or (t == "poster" and cb_bl.value)
        dd_cal.layout.display = "none" if t == "pastel" else ""
        if t == "poster": dd_cal.options = list(CALIDAD_POSTER); dd_cal.value = "impresión 30 cm (6000 px)"
        elif t == "3d": dd_cal.options = list(CALIDAD_3D); dd_cal.value = "borrador (1800 px, 16 muestras)"
        dd_ori.layout.display = cb_bl.layout.display = "" if t == "poster" else "none"
        capas_caja.layout.display = "none" if t == "3d" else ""
        html_gpu.layout.display = "" if usa_bl else "none"
        cb_cpu.layout.display = "" if usa_bl and not estado["gpu"] else "none"
        t_sub.placeholder = {"pastel": "vacío = «Uso y Cobertura» + año", "poster": "vacío = «Uso y Cobertura»", "3d": "vacío = «Uso y Cobertura» + año"}[t]
    tb_tipo.observe(cambia_tipo, names="value"); cb_bl.observe(cambia_tipo, names="value"); cambia_tipo(None)

    def descargar(arch):
        try:
            from google.colab import files
            for a in arch:
                if os.path.exists(a): files.download(a)
        except ImportError: print("(fuera de Colab: los archivos quedan en", os.path.abspath(carpeta), ")")

    def refrescar_hist():
        hist.options = sorted(f for f in os.listdir(carpeta) if f.endswith((".png", ".jpg")) and not f.startswith("_")) if os.path.isdir(carpeta) else []

    def generar(_):
        b_gen.disabled = True; barra.bar_style = "info"; prog(0.0, "Iniciando…")
        with out:
            clear_output(); prov, tipo, t0 = dd_prov.value, tb_tipo.value, time.time()
            necesita_bl = tipo == "3d" or (tipo == "poster" and cb_bl.value)
            if necesita_bl and not estado["gpu"] and not cb_cpu.value:        # se detiene antes de instalar Blender
                barra.bar_style = "warning"; barra.value = 0
                etq.value = "<span style='font:12px sans-serif;color:#b00'><b>Detenido: no hay GPU.</b> Cambia a GPU T4 o marca «Permitir CPU».</span>"
                print(MSG_SIN_GPU); b_gen.disabled = False; return
            try:
                if necesita_bl and estado.get("blender") is None:
                    import mapa_blender as mb
                    print("Instalando Blender (una sola vez por sesión, ≈1 min)…"); estado["blender"] = mb.instalar_blender()
                fondo = cp_fondo.value if dd_fondo.value == "propio" else dd_fondo.value
                if t_otra.value.strip(): prov = t_otra.value.strip()          # unir unidades: "Santo Domingo + Distrito Nacional"
                print(f"Generando {dict(pastel='mapa con pastel', poster='póster').get(tipo, '3D')} de {t_otra.value.strip() or dd_prov.label} ({dd_anio.value})…")
                sal = generar_una(prov, tipo, dd_anio.value, dd_dem.value, dd_cal.value, t_tit.value.strip() or None, t_sub.value.strip() or None, t_aut.value.strip() or None,
                                  progreso=prog, blender=estado["blender"], gpu=bool(estado["gpu"]), carpeta=carpeta,
                                  pueblos=(n_pue.value if cb_pueblos.value else 0), picos=(n_pic.value if cb_picos.value else 0), montanas=(3 if cb_mont.value else 0),
                                  rios=cb_rios.value, construida=cb_cons.value, relieve_bl=cb_bl.value, orientacion=dd_ori.value, fondo=fondo)
                from PIL import Image
                Image.MAX_IMAGE_PIXELS = None
                im = Image.open(sal); im.thumbnail((1200, 1500)); vp = os.path.join(carpeta, "_vista.jpg"); im.convert("RGB").save(vp, quality=90); display(IPImage(vp))
                print(f"Listo en {(time.time() - t0) / 60:.1f} min: {os.path.basename(sal)}")
                refrescar_hist(); barra.bar_style = "success"; prog(1.0, f"Listo en {(time.time() - t0) / 60:.1f} min")
                if cb_desc.value: descargar([sal])
            except BaseException as e:
                if isinstance(e, KeyboardInterrupt): raise
                barra.bar_style = "danger"; etq.value = "<span style='font:12px sans-serif;color:#b00'>Falló (ver detalle abajo)</span>"
                print("Falló:", repr(e)[:300]); traceback.print_exc()
        b_gen.disabled = False
    b_gen.on_click(generar)

    def redescargar(_):
        with out:
            if hist.value: descargar([os.path.join(carpeta, hist.value)])
    b_redesc.on_click(redescargar); refrescar_hist()
    panel = W.VBox([W.HTML("<h3>Mapas de uso y cobertura</h3><div style='font:12px sans-serif;color:#555'>Elige la provincia de la lista, el tipo de mapa y las capas que quieras, y pulsa <b>Generar mapa</b>. Puedes repetir con otra provincia las veces que quieras.</div>"),
                    dd_prov, t_otra, tb_tipo, W.HBox([dd_anio]), dd_dem, dd_cal, dd_ori, dd_fondo, cp_fondo, t_tit, t_sub, t_aut, capas_caja, cb_bl, html_gpu, W.HBox([cb_cpu, cb_desc]),
                    b_gen, barra, etq, out, W.HBox([hist, b_redesc])])
    display(panel); return dict(provincia=dd_prov, tipo=tb_tipo, generar=generar, panel=panel)
