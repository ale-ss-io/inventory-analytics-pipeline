from datetime import datetime
import json
from pathlib import Path
from collections import Counter


def profile_data():

    # --------------------------------------------------
    # 1. CARGA DE LOS DATOS EXTRAÍDOS
    # --------------------------------------------------

    # Definimos la ubicación del archivo original.
    # Este archivo se conserva intacto: no modificamos los datos.
    archivo = Path("data/raw/productos_raw.jsonl")

    # Comprobamos que exista el archivo antes de continuar.
    if not archivo.exists():
        raise FileNotFoundError(
            f"No se encontró el archivo: {archivo}"
        )

    # Leemos los registros almacenados en formato JSONL.
    with open(archivo, "r", encoding="utf-8") as f:
        productos = [json.loads(linea) for linea in f]

    if not productos:
        raise ValueError("El archivo no contiene registros.")

    # --------------------------------------------------
    # 2. RESUMEN GENERAL
    # --------------------------------------------------

    print("\n" + "=" * 55)
    print("PERFIL EXPLORATORIO DEL CATÁLOGO")
    print("=" * 55)

    print(f"\nTotal de productos: {len(productos)}")

    # --------------------------------------------------
    # 3. DISTRIBUCIÓN POR CATEGORÍA
    # --------------------------------------------------

    # Contamos cuántos productos pertenecen a cada categoría.
    categorias = Counter(
        p.get("Categoría") for p in productos
    )

    print("\n--- CATEGORÍAS ---")

    for categoria, cantidad in categorias.most_common():
        print(f"{categoria}: {cantidad}")

    # --------------------------------------------------
    # 4. DISTRIBUCIÓN POR PROVEEDOR
    # --------------------------------------------------

    # Identificamos los proveedores y su número de productos.
    proveedores = Counter(
        p.get("Proveedor") for p in productos
    )

    print("\n--- PROVEEDORES ---")
    print(f"Proveedores diferentes: {len(proveedores)}")

    # Mostramos los diez proveedores con más productos.
    for proveedor, cantidad in proveedores.most_common(10):
        print(f"{proveedor}: {cantidad}")

    # --------------------------------------------------
    # 5. DISTRIBUCIÓN POR CIUDAD
    # --------------------------------------------------

    # Contamos los productos asociados con cada ciudad.
    ciudades = Counter(
        p.get("Ciudad") for p in productos
    )

    print("\n--- CIUDADES ---")
    print(f"Ciudades diferentes: {len(ciudades)}")

    # Mostramos las diez ciudades con más productos.
    for ciudad, cantidad in ciudades.most_common(10):
        print(f"{ciudad}: {cantidad}")

    # --------------------------------------------------
    # 6. EXPLORACIÓN DE VARIABLES NUMÉRICAS Y FECHAS
    # --------------------------------------------------

    # Mostramos ejemplos para identificar los formatos originales.
    print("\n--- EJEMPLOS DE PRECIOS ---")

    for producto in productos[:10]:
        print(producto.get("Precio (MXN)"))

    print("\n--- EJEMPLOS DE EXISTENCIAS ---")

    for producto in productos[:10]:
        print(producto.get("Existencias"))

    print("\n--- EJEMPLOS DE FECHAS ---")

    for producto in productos[:10]:
        print(producto.get("Fecha de alta"))

    # --------------------------------------------------
    # 7. IDENTIFICACIÓN DE VALORES VACÍOS
    # --------------------------------------------------

    # Revisamos cada campo para identificar registros sin información.
    print("\n--- VALORES VACÍOS ---")

    campos = productos[0].keys()

    for campo in campos:

        vacios = sum(
            1
            for producto in productos
            if producto.get(campo) is None
            or not str(producto.get(campo)).strip()
        )

        print(f"{campo}: {vacios}")

    # --------------------------------------------------
    # 8. DETECCIÓN DE FORMATOS INVÁLIDOS
    # --------------------------------------------------

    # Revisamos si los precios pueden convertirse a números.
    precios_invalidos = []

    for producto in productos:
        try:
            # Eliminamos las comas utilizadas como separadores de miles.
            float(producto["Precio (MXN)"].replace(",", ""))
        except (ValueError, AttributeError):
            precios_invalidos.append(producto["SKU"])

    # Revisamos si las existencias son números enteros.
    existencias_invalidas = []

    for producto in productos:
        try:
            int(producto["Existencias"])
        except (ValueError, TypeError):
            existencias_invalidas.append(producto["SKU"])

    # Comprobamos que las fechas existan realmente en el calendario.
    fechas_invalidas = []

    for producto in productos:
        try:
            datetime.strptime(
                producto["Fecha de alta"],
                "%Y-%m-%d"
            )
        except (ValueError, TypeError):
            fechas_invalidas.append({
                "SKU": producto["SKU"],
                "Fecha": producto["Fecha de alta"]
            })

    print("\n--- DETECCIÓN DE FORMATOS INVÁLIDOS ---")

    print(f"Precios inválidos: {len(precios_invalidos)}")
    # Mostramos los valores originales de los precios inválidos
    # para identificar qué tipo de error de captura presentan.
    print("\nDetalle de precios inválidos:")

    for producto in productos:
        try:
            float(producto["Precio (MXN)"].replace(",", ""))
        except (ValueError, AttributeError):
            print({
                "SKU": producto["SKU"],
                "Precio": producto["Precio (MXN)"]
            })
    print(f"Existencias inválidas: {len(existencias_invalidas)}")
    print(f"Fechas inválidas: {len(fechas_invalidas)}")

    # Mostramos ejemplos para facilitar la investigación.
    print("\nDetalle de fechas inválidas:")

    for registro in fechas_invalidas:
        print(registro)

    print("\nPERFILADO EXPLORATORIO COMPLETADO")