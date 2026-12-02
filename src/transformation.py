import json
import re
from pathlib import Path
from datetime import datetime


def transform_data():

    # --------------------------------------------------
    # 1. CONFIGURACIÓN DE ARCHIVOS
    # --------------------------------------------------

    # Archivo original: nunca se modifica.
    archivo_raw = Path("data/raw/productos_raw.jsonl")

    # Archivo de salida con los registros corregidos.
    archivo_clean = Path("data/clean/productos_clean.jsonl")

    # Archivo donde se almacenan los registros rechazados.
    archivo_quarantine = Path(
        "data/quarantine/productos_rechazados.jsonl"
    )

    # Creamos las carpetas de salida si todavía no existen.
    archivo_clean.parent.mkdir(parents=True, exist_ok=True)
    archivo_quarantine.parent.mkdir(parents=True, exist_ok=True)

    if not archivo_raw.exists():
        raise FileNotFoundError(
            f"No se encontró el archivo original: {archivo_raw}"
        )

    # --------------------------------------------------
    # 2. CATÁLOGO DE CATEGORÍAS
    # --------------------------------------------------

    # Definimos las siete categorías oficiales.
    # Las variantes de escritura se asignan a su categoría correcta.
    equivalencias_categorias = {

        "seguridad": "Seguridad",
        "seguuridad": "Seguridad",
        "segurridad": "Seguridad",

        "ferretería": "Ferretería",
        "ferreteria": "Ferretería",
        "ferretera": "Ferretería",
        "ferrettería": "Ferretería",
        "frretería": "Ferretería",

        "herramienta": "Herramienta",
        "herramiennta": "Herramienta",
        "herramieenta": "Herramienta",
        "h reramienta": "Herramienta",
        "herreramienta": "Herramienta",
        "herrammienta": "Herramienta",
        "hreramienta": "Herramienta",

        "construcción": "Construcción",
        "construccion": "Construcción",
        "constucción": "Construcción",
        "cosntrucción": "Construcción",
        "consstrucción": "Construcción",
        "construucción": "Construcción",
        "constrcución": "Construcción",
        "constrrucción": "Construcción",

        "eléctrico": "Eléctrico",
        "electrico": "Eléctrico",
        "elétrico": "Eléctrico",
        "eléctrcio": "Eléctrico",
        "elctrico": "Eléctrico",
        "elétcrico": "Eléctrico",

        "plomería": "Plomería",
        "plomeria": "Plomería",
        "ploería": "Plomería",
        "ploemría": "Plomería",

        "acabados": "Acabados",
        "aabados": "Acabados",
        "acbados": "Acabados",
        "acabaods": "Acabados",
        "acabaados": "Acabados",
        "acaados": "Acabados"
    }


    # --------------------------------------------------
    # 3. CATÁLOGO DE CIUDADES
    # --------------------------------------------------

    # Definimos las ciudades oficiales y sus equivalencias.
    equivalencias_ciudades = {

        # Oaxaca
        "oaxaca": "Oaxaca",
        "oaxaca de juárez": "Oaxaca",
        "oaaxca": "Oaxaca",
        "oax": "Oaxaca",

        # Veracruz
        "veracruz": "Veracruz",
        "ver.": "Veracruz",

        # San Luis Potosí
        "san luis potosí": "San Luis Potosí",
        "san luis potosi": "San Luis Potosí",
        "san luis pootsí": "San Luis Potosí",
        "san lluis potosí": "San Luis Potosí",
        "san  luis potosí": "San Luis Potosí",
        "s.l.p.": "San Luis Potosí",

        # Toluca
        "toluca": "Toluca",
        "tol.": "Toluca",
        "tolúca": "Toluca",
        "touca": "Toluca",

        # Mazatlán
        "mazatlán": "Mazatlán",
        "mazatlan": "Mazatlán",
        "mazatlan sin.": "Mazatlán",
        "maazatlán": "Mazatlán",
        "maztlán": "Mazatlán",

        # Monterrey
        "monterrey": "Monterrey",
        "monterrrey": "Monterrey",
        "montterrey": "Monterrey",
        "monterry": "Monterrey",
        "mnterrey": "Monterrey",
        "mty": "Monterrey",

        # Guadalajara
        "guadalajara": "Guadalajara",
        "gudalajara": "Guadalajara",
        "guaadalajara": "Guadalajara",
        "guadalajaar": "Guadalajara",
        "gdl": "Guadalajara",
        "gdl.": "Guadalajara",
        "guadlaajara": "Guadalajara",
        "guuadalajara": "Guadalajara",

        # Tijuana
        "tijuana": "Tijuana",
        "tj": "Tijuana",
        "tijuna": "Tijuana",

        # Mérida
        "mérida": "Mérida",
        "merida": "Mérida",
        "merida yuc.": "Mérida",
        "méida": "Mérida",
        "mérdia": "Mérida",

        # Ciudad de México
        "ciudad de méxico": "Ciudad de México",
        "ciudad de mexico": "Ciudad de México",
        "ciudad de  méxico": "Ciudad de México",
        "cdmx": "Ciudad de México",
        "mexico df": "Ciudad de México",
        "ciudad de méxio": "Ciudad de México",

        # Querétaro
        "querétaro": "Querétaro",
        "queretaro": "Querétaro",
        "qeurétaro": "Querétaro",
        "queréatro": "Querétaro",

        # Hermosillo
        "hermosillo": "Hermosillo",
        "hermosilo": "Hermosillo",
        "hmo": "Hermosillo",

        # León
        "león": "León",
        "leon": "León",
        "leon gto": "León",
        "lein": "León",
        "lóen": "León",

        # Puebla
        "puebla": "Puebla",
        "pebla": "Puebla",
        "pue.": "Puebla",

        # Torreón
        "torreón": "Torreón",
        "torreon": "Torreón",
        "trc": "Torreón",
        "toreon": "Torreón",
        "trreón": "Torreón"
    }
    

    # --------------------------------------------------
    # 3. LECTURA DE LOS DATOS ORIGINALES
    # --------------------------------------------------

    productos = []

    with open(archivo_raw, "r", encoding="utf-8") as archivo:
        for numero_linea, linea in enumerate(archivo, start=1):

            try:
                productos.append(json.loads(linea))

            except json.JSONDecodeError as error:
                raise ValueError(
                    f"JSON inválido en la línea {numero_linea}: {error}"
                )

    # Contadores para el reporte de transformación.
    productos_limpios = 0
    productos_rechazados = 0

    # --------------------------------------------------
    # 4. PROCESAMIENTO DE CADA PRODUCTO
    # --------------------------------------------------

    with open(archivo_clean, "w", encoding="utf-8") as clean, \
         open(archivo_quarantine, "w", encoding="utf-8") as quarantine:

        for producto_original in productos:

            # Creamos una copia para no modificar los datos originales.
            producto = producto_original.copy()

            # Lista de motivos por los que un registro podría rechazarse.
            motivos_rechazo = []

            # ------------------------------------------
            # 4.1 NORMALIZACIÓN DE CATEGORÍAS
            # ------------------------------------------

            # Eliminamos espacios externos y normalizamos mayúsculas.
            categoria_original = str(
                producto.get("Categoría", "")
            ).strip().lower()

            # Buscamos la categoría oficial correspondiente.
            categoria_normalizada = equivalencias_categorias.get(
                categoria_original
            )

            if categoria_normalizada is None:
                motivos_rechazo.append(
                    "Categoría no reconocida"
                )
            else:
                producto["Categoría"] = categoria_normalizada


            # ------------------------------------------
            # 4.2 NORMALIZACIÓN DE CIUDADES
            # ------------------------------------------

            # Eliminamos espacios externos y normalizamos mayúsculas.
            ciudad_original = str(
                producto.get("Ciudad", "")
            ).strip().lower()

            # Buscamos la ciudad oficial correspondiente.
            ciudad_normalizada = equivalencias_ciudades.get(
                ciudad_original
            )

            if ciudad_normalizada is None:
                motivos_rechazo.append(
                    "Ciudad no reconocida"
                )
            else:
                producto["Ciudad"] = ciudad_normalizada


            # ------------------------------------------
            # 4.2 NORMALIZACIÓN DE PRECIOS
            # ------------------------------------------

            precio_original = str(
                producto.get("Precio (MXN)", "")
            ).strip()

            # Los guiones representan precios desconocidos.
            if precio_original in ["—", "-", "N/D", ""]:
                motivos_rechazo.append(
                    "Precio faltante o desconocido"
                )

            else:
                try:
                    # Eliminamos símbolos monetarios, moneda y comas.
                    precio_limpio = re.sub(
                        r"(?i)MXN|\$|,|\s",
                        "",
                        precio_original
                    )

                    # Convertimos el precio a número decimal.
                    precio = float(precio_limpio)

                    # Un precio negativo no es válido comercialmente.
                    if precio < 0:
                        motivos_rechazo.append(
                            "Precio negativo"
                        )
                    else:
                        producto["Precio (MXN)"] = precio

                except ValueError:
                    motivos_rechazo.append(
                        "Formato de precio no reconocido"
                    )

            # ------------------------------------------
            # 4.3 NORMALIZACIÓN DE FECHAS
            # ------------------------------------------

            fecha_original = str(
                producto.get("Fecha de alta", "")
            ).strip()

            # Formatos que encontramos durante el perfilado.
            formatos_fecha = [
                "%Y-%m-%d",
                "%d/%m/%Y",
                "%m-%d-%Y",
                "%d-%m-%Y"
            ]

            fecha_normalizada = None

            # Intentamos interpretar la fecha con cada formato.
            for formato in formatos_fecha:

                try:
                    fecha_normalizada = datetime.strptime(
                        fecha_original,
                        formato
                    )

                    break

                except ValueError:
                    continue

            if fecha_normalizada is None:
                motivos_rechazo.append(
                    "Fecha inválida o desconocida"
                )

            else:
                # Guardamos todas las fechas con formato ISO.
                producto["Fecha de alta"] = (
                    fecha_normalizada.strftime("%Y-%m-%d")
                )

            # ------------------------------------------
            # 4.4 CLASIFICACIÓN DEL REGISTRO
            # ------------------------------------------

            if motivos_rechazo:

                # Conservamos el registro original y documentamos
                # los motivos por los que no puede pasar a datos limpios.
                registro_rechazado = {
                    "producto_original": producto_original,
                    "motivos_rechazo": motivos_rechazo
                }

                quarantine.write(
                    json.dumps(
                        registro_rechazado,
                        ensure_ascii=False
                    ) + "\n"
                )

                productos_rechazados += 1

            else:

                # Los registros que superan las reglas se guardan
                # en la capa limpia.
                clean.write(
                    json.dumps(
                        producto,
                        ensure_ascii=False
                    ) + "\n"
                )

                productos_limpios += 1

    # --------------------------------------------------
    # 5. REPORTE FINAL DE TRANSFORMACIÓN
    # --------------------------------------------------

    print("\n" + "=" * 50)
    print("REPORTE DE TRANSFORMACIÓN")
    print("=" * 50)

    print(f"Productos originales: {len(productos)}")
    print(f"Productos limpios: {productos_limpios}")
    print(f"Productos en cuarentena: {productos_rechazados}")

    print("\nArchivos generados:")
    print(f"Datos limpios: {archivo_clean}")
    print(f"Cuarentena: {archivo_quarantine}")

    print("\nTRANSFORMACIÓN COMPLETADA")

    # Devolvemos los resultados para utilizarlos posteriormente
    # en el pipeline principal.
    return {
        "productos_originales": len(productos),
        "productos_limpios": productos_limpios,
        "productos_rechazados": productos_rechazados
    }