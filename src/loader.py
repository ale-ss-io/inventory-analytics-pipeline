import json
import sqlite3
import csv
from pathlib import Path


def load_data():

    # Definir las rutas de los archivos
    archivo_clean = Path("data/clean/productos_clean.jsonl")
    archivo_db = Path("data/operacion_altiplano.db")

    # Comprobar que existan los datos limpios
    if not archivo_clean.exists():
        raise FileNotFoundError(
            f"No se encontró el archivo: {archivo_clean}"
        )

    # Crear la conexión con SQLite
    conexion = sqlite3.connect(archivo_db)

    try:
        cursor = conexion.cursor()

        # Crear la tabla de productos si todavía no existe
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS productos (
                SKU TEXT PRIMARY KEY,
                Producto TEXT NOT NULL,
                Categoria TEXT NOT NULL,
                Precio REAL NOT NULL,
                Existencias INTEGER NOT NULL,
                Proveedor TEXT NOT NULL,
                Ciudad TEXT NOT NULL,
                Fecha_alta TEXT NOT NULL,
                Contacto TEXT NOT NULL
            )
        """)

        # Leer los productos limpios
        productos = []

        with open(archivo_clean, "r", encoding="utf-8") as archivo:
            for linea in archivo:
                productos.append(json.loads(linea))

        # Preparar los registros para su inserción
        registros = [
            (
                p["SKU"],
                p["Producto"],
                p["Categoría"],
                p["Precio (MXN)"],
                p["Existencias"],
                p["Proveedor"],
                p["Ciudad"],
                p["Fecha de alta"],
                p["Contacto"]
            )
            for p in productos
        ]

        # Insertar o actualizar los productos según su SKU
        cursor.executemany("""
            INSERT INTO productos (
                SKU, Producto, Categoria, Precio, Existencias,
                Proveedor, Ciudad, Fecha_alta, Contacto
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(SKU) DO UPDATE SET
                Producto = excluded.Producto,
                Categoria = excluded.Categoria,
                Precio = excluded.Precio,
                Existencias = excluded.Existencias,
                Proveedor = excluded.Proveedor,
                Ciudad = excluded.Ciudad,
                Fecha_alta = excluded.Fecha_alta,
                Contacto = excluded.Contacto
        """, registros)

        # Confirmar los cambios
        conexion.commit()

        # Consultar el total de productos almacenados
        cursor.execute("SELECT COUNT(*) FROM productos")
        total = cursor.fetchone()[0]

        print("\n--- CARGA DE DATOS ---")
        print(f"Productos procesados: {len(registros)}")
        print(f"Productos almacenados: {total}")
        print(f"Base de datos: {archivo_db}")

        return total

    except Exception:
        # Revertir los cambios si ocurre algún error
        conexion.rollback()
        raise

    finally:
        # Cerrar la conexión con la base de datos
        conexion.close()



def export_data():

    # --------------------------------------------------
    # 1. CONFIGURACIÓN DE ARCHIVOS
    # --------------------------------------------------

    archivo_db = Path("data/operacion_altiplano.db")
    carpeta_salida = Path("data/consumption")

    archivo_raw = Path("data/raw/productos_raw.jsonl")
    archivo_clean = Path("data/clean/productos_clean.jsonl")
    archivo_quarantine = Path(
        "data/quarantine/productos_rechazados.jsonl"
    )

    carpeta_salida.mkdir(parents=True, exist_ok=True)

    conexion = sqlite3.connect(archivo_db)

    try:
        cursor = conexion.cursor()

        # --------------------------------------------------
        # 2. INVENTARIO POR CATEGORÍA, PROVEEDOR Y CIUDAD
        # --------------------------------------------------

        indicadores = {
            "inventario_por_categoria": {
                "campo": "Categoria",
                "etiqueta": "CATEGORÍA"
            },
            "inventario_por_proveedor": {
                "campo": "Proveedor",
                "etiqueta": "PROVEEDOR"
            },
            "inventario_por_ciudad": {
                "campo": "Ciudad",
                "etiqueta": "CIUDAD"
            }
        }

        for nombre_archivo, configuracion in indicadores.items():

            campo = configuracion["campo"]

            consulta = f"""
                SELECT
                    {campo},
                    COUNT(*) AS Numero_productos,
                    SUM(Existencias) AS Unidades_disponibles,
                    ROUND(SUM(Precio * Existencias), 2)
                        AS Valor_inventario
                FROM productos
                GROUP BY {campo}
                ORDER BY Valor_inventario DESC
            """

            cursor.execute(consulta)
            resultados = cursor.fetchall()

            archivo_csv = (
                carpeta_salida / f"{nombre_archivo}.csv"
            )

            with open(
                archivo_csv, "w", newline="", encoding="utf-8-sig"
            ) as archivo:

                escritor = csv.writer(archivo)

                escritor.writerow([
                    campo,
                    "Numero_productos",
                    "Unidades_disponibles",
                    "Valor_inventario"
                ])

                escritor.writerows(resultados)

            print(
                f"\nArchivo generado: {archivo_csv}"
            )

        # --------------------------------------------------
        # 3. PRODUCTOS AGOTADOS
        # --------------------------------------------------

        cursor.execute("""
            SELECT
                SKU,
                Producto,
                Categoria,
                Proveedor,
                Ciudad,
                Precio,
                Existencias
            FROM productos
            WHERE Existencias = 0
            ORDER BY Categoria, Producto
        """)

        resultados = cursor.fetchall()

        archivo_csv = (
            carpeta_salida / "productos_agotados.csv"
        )

        with open(
            archivo_csv, "w", newline="", encoding="utf-8-sig"
        ) as archivo:

            escritor = csv.writer(archivo)

            escritor.writerow([
                "SKU",
                "Producto",
                "Categoria",
                "Proveedor",
                "Ciudad",
                "Precio",
                "Existencias"
            ])

            escritor.writerows(resultados)

        print(f"\nProductos agotados: {len(resultados)}")
        print(f"Archivo generado: {archivo_csv}")

        # --------------------------------------------------
        # 4. ALTAS DE PRODUCTOS POR MES
        # --------------------------------------------------

        cursor.execute("""
            SELECT
                strftime('%Y-%m', Fecha_alta) AS Mes,
                COUNT(*) AS Productos_agregados
            FROM productos
            WHERE Fecha_alta <= date('now', 'localtime')
            GROUP BY Mes
            ORDER BY Mes
        """)

        resultados = cursor.fetchall()

        archivo_csv = (
            carpeta_salida / "altas_por_mes.csv"
        )

        with open(
            archivo_csv, "w", newline="", encoding="utf-8-sig"
        ) as archivo:

            escritor = csv.writer(archivo)

            escritor.writerow([
                "Mes",
                "Productos_agregados"
            ])

            escritor.writerows(resultados)

        print(f"\nArchivo generado: {archivo_csv}")

        # --------------------------------------------------
        # 5. PRECIOS POR CATEGORÍA
        # --------------------------------------------------

        cursor.execute("""
            SELECT
                Categoria,
                COUNT(*) AS Numero_productos,
                ROUND(AVG(Precio), 2) AS Precio_promedio,
                MIN(Precio) AS Precio_minimo,
                MAX(Precio) AS Precio_maximo
            FROM productos
            GROUP BY Categoria
            ORDER BY Categoria
        """)

        resultados = cursor.fetchall()

        archivo_csv = (
            carpeta_salida / "precios_por_categoria.csv"
        )

        with open(
            archivo_csv, "w", newline="", encoding="utf-8-sig"
        ) as archivo:

            escritor = csv.writer(archivo)

            escritor.writerow([
                "Categoria",
                "Numero_productos",
                "Precio_promedio",
                "Precio_minimo",
                "Precio_maximo"
            ])

            escritor.writerows(resultados)

        print(f"\nArchivo generado: {archivo_csv}")

        # --------------------------------------------------
        # 6. CALIDAD DE DATOS
        # --------------------------------------------------

        # Contar registros en cada etapa del pipeline.
        with open(archivo_raw, "r", encoding="utf-8") as archivo:
            total_raw = sum(1 for _ in archivo)

        with open(archivo_clean, "r", encoding="utf-8") as archivo:
            total_clean = sum(1 for _ in archivo)

        # Contar registros rechazados y motivos.
        total_quarantine = 0
        motivos = {}

        with open(
            archivo_quarantine, "r", encoding="utf-8"
        ) as archivo:

            for linea in archivo:

                registro = json.loads(linea)
                total_quarantine += 1

                for motivo in registro["motivos_rechazo"]:
                    motivos[motivo] = (
                        motivos.get(motivo, 0) + 1
                    )

        # Identificar fechas futuras en los datos limpios.
        cursor.execute("""
            SELECT COUNT(*)
            FROM productos
            WHERE Fecha_alta > date('now', 'localtime')
        """)

        fechas_futuras = cursor.fetchone()[0]

        # Calcular la tasa de aceptación.
        tasa_aceptacion = (
            round((total_clean / total_raw) * 100, 2)
            if total_raw else 0
        )

        # Preparar los indicadores de calidad.
        indicadores_calidad = [
            ["Registros_extraidos", total_raw],
            ["Registros_limpios", total_clean],
            ["Registros_cuarentena", total_quarantine],
            ["Tasa_aceptacion_porcentaje", tasa_aceptacion],
            ["Fechas_futuras", fechas_futuras]
        ]

        # Incorporar el desglose de los motivos de rechazo.
        for motivo, cantidad in sorted(motivos.items()):
            indicadores_calidad.append([
                motivo,
                cantidad
            ])

        archivo_csv = (
            carpeta_salida / "calidad_datos.csv"
        )

        with open(
            archivo_csv, "w", newline="", encoding="utf-8-sig"
        ) as archivo:

            escritor = csv.writer(archivo)

            escritor.writerow([
                "Indicador",
                "Valor"
            ])

            escritor.writerows(indicadores_calidad)

        print("\n--- CALIDAD DE DATOS ---")

        for indicador, valor in indicadores_calidad:
            print(f"{indicador}: {valor}")

        print(f"\nArchivo generado: {archivo_csv}")

        print("\nEXPORTACIÓN DE DATOS COMPLETADA")

    finally:
        conexion.close()
