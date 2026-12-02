import json
from pathlib import Path


def validate_extraction():

    archivo = Path("data/raw/productos_raw.jsonl")

    if not archivo.exists():
        raise FileNotFoundError(
            f"No se encontró el archivo: {archivo}"
        )

    productos = []

    with open(archivo, "r", encoding="utf-8") as f:
        for numero_linea, linea in enumerate(f, start=1):
            try:
                productos.append(json.loads(linea))
            except json.JSONDecodeError as error:
                raise ValueError(
                    f"JSON inválido en la línea {numero_linea}: {error}"
                )

    campos_esperados = {
        "SKU",
        "Producto",
        "Categoría",
        "Precio (MXN)",
        "Existencias",
        "Proveedor",
        "Ciudad",
        "Fecha de alta",
        "Contacto"
    }

    registros_incompletos = 0

    for producto in productos:
        if not campos_esperados.issubset(producto.keys()):
            registros_incompletos += 1

    skus = [p.get("SKU") for p in productos]
    skus_duplicados = len(skus) - len(set(skus))

    resultado = {
        "total_registros": len(productos),
        "campos_esperados": len(campos_esperados),
        "registros_incompletos": registros_incompletos,
        "sku_duplicados": skus_duplicados
    }

    print("\n--- VALIDACIÓN DE EXTRACCIÓN ---")

    for indicador, valor in resultado.items():
        print(f"{indicador}: {valor}")

    if registros_incompletos > 0 or skus_duplicados > 0:
        raise ValueError(
            "La extracción no superó la validación estructural."
        )

    print("\nVALIDACIÓN ESTRUCTURAL EXITOSA")

    return resultado





def validate_transformation():

    # Archivos generados durante la transformación
    archivo_raw = Path("data/raw/productos_raw.jsonl")
    archivo_clean = Path("data/clean/productos_clean.jsonl")
    archivo_quarantine = Path("data/quarantine/productos_rechazados.jsonl")

    # Comprobar que existan los tres archivos
    for archivo in [archivo_raw, archivo_clean, archivo_quarantine]:
        if not archivo.exists():
            raise FileNotFoundError(
                f"No se encontró el archivo: {archivo}"
            )

    # Leer los registros originales
    with open(archivo_raw, "r", encoding="utf-8") as f:
        productos_raw = [json.loads(linea) for linea in f]

    # Leer los registros transformados
    with open(archivo_clean, "r", encoding="utf-8") as f:
        productos_clean = [json.loads(linea) for linea in f]

    # Leer los registros rechazados
    with open(archivo_quarantine, "r", encoding="utf-8") as f:
        productos_quarantine = [json.loads(linea) for linea in f]

    # Comprobar que los registros estén distribuidos correctamente
    total_raw = len(productos_raw)
    total_clean = len(productos_clean)
    total_quarantine = len(productos_quarantine)

    integridad_registros = (
        total_raw == total_clean + total_quarantine
    )

    # Comprobar que no existan SKU duplicados en los datos limpios
    skus = [p.get("SKU") for p in productos_clean]
    sku_duplicados = len(skus) - len(set(skus))

    # Comprobar que todos los registros limpios tengan los nueve campos
    campos_esperados = {
        "SKU", "Producto", "Categoría", "Precio (MXN)",
        "Existencias", "Proveedor", "Ciudad",
        "Fecha de alta", "Contacto"
    }

    registros_incompletos = sum(
        not campos_esperados.issubset(producto.keys())
        for producto in productos_clean
    )

    # Comprobar que los precios sean numéricos y no negativos
    precios_invalidos = sum(
        not isinstance(p.get("Precio (MXN)"), (int, float))
        or isinstance(p.get("Precio (MXN)"), bool)
        or p.get("Precio (MXN)") < 0
        for p in productos_clean
    )

    # Comprobar que las fechas tengan un formato válido
    from datetime import datetime

    fechas_invalidas = 0

    for producto in productos_clean:
        fecha = producto.get("Fecha de alta")

        try:
            datetime.strptime(fecha, "%Y-%m-%d")
        except (ValueError, TypeError):
            fechas_invalidas += 1

    # Consolidar los resultados
    resultado = {
        "productos_originales": total_raw,
        "productos_limpios": total_clean,
        "productos_en_cuarentena": total_quarantine,
        "integridad_registros": integridad_registros,
        "sku_duplicados": sku_duplicados,
        "registros_incompletos": registros_incompletos,
        "precios_invalidos": precios_invalidos,
        "fechas_invalidas": fechas_invalidas
    }

    # Mostrar el reporte
    print("\n--- VALIDACIÓN DE TRANSFORMACIÓN ---")

    for indicador, valor in resultado.items():
        print(f"{indicador}: {valor}")

    # Detener el proceso si alguna comprobación falla
    if (
        not integridad_registros
        or sku_duplicados > 0
        or registros_incompletos > 0
        or precios_invalidos > 0
        or fechas_invalidas > 0
    ):
        raise ValueError(
            "La transformación no superó la validación de calidad."
        )

    print("\nVALIDACIÓN DE TRANSFORMACIÓN EXITOSA")

    return resultado
