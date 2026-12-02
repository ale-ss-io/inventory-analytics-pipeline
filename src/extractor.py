import requests
import json
import logging
import time

from pathlib import Path
from datetime import datetime
from bs4 import BeautifulSoup
from urllib.parse import urljoin


# ==========================================
# 1. CONFIGURACIÓN
# ==========================================

BASE_URL = "https://prueba-data-lead-pqhwvrn6bq-uc.a.run.app"

PROJECT_DIR = Path(__file__).resolve().parent.parent

RAW_DIR = PROJECT_DIR / "data" / "raw"
LOG_DIR = PROJECT_DIR / "logs"

RAW_DIR.mkdir(parents=True, exist_ok=True)
LOG_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = RAW_DIR / "productos_raw.jsonl"

PAUSE_SECONDS = 0.25


# ==========================================
# 2. CONFIGURACIÓN DE LOGS
# ==========================================

logger = logging.getLogger(__name__)


# ==========================================
# 3. EXTRAER PRODUCTO
# ==========================================

def extract_product(soup):

    tabla = soup.find("table", id="ficha")

    if tabla is None:
        raise ValueError("No se encontró la tabla de productos.")

    producto = {}

    for fila in tabla.find_all("tr"):

        campo = fila.find("th")
        valor = fila.find("td")

        if campo is None or valor is None:
            continue

        producto[campo.get_text(strip=True)] = valor.get_text()

    return producto


# ==========================================
# 4. EJECUTAR EXTRACCIÓN
# ==========================================

def run_extraction():

    session = requests.Session()

    session.headers.update({
        "User-Agent": "OperacionAltiplanoDataPipeline/1.0"
    })

    url_actual = urljoin(BASE_URL, "/registro/1")

    urls_visitadas = set()
    total_productos = 0

    inicio = time.perf_counter()

    logger.info("INICIO DE EXTRACCIÓN")

    try:

        # Iniciar un archivo nuevo para esta ejecución
        with open(
            OUTPUT_FILE,
            "w",
            encoding="utf-8"
        ) as archivo:

            while url_actual:

                if url_actual in urls_visitadas:
                    raise RuntimeError(
                        f"Ciclo de navegación detectado: {url_actual}"
                    )

                urls_visitadas.add(url_actual)

                response = session.get(
                    url_actual,
                    timeout=30
                )

                response.raise_for_status()

                soup = BeautifulSoup(
                    response.text,
                    "html.parser"
                )

                producto = extract_product(soup)

                # Escritura incremental JSONL
                archivo.write(
                    json.dumps(
                        producto,
                        ensure_ascii=False
                    ) + "\n"
                )

                archivo.flush()

                total_productos += 1

                # Registrar progreso cada 100 productos
                if total_productos % 100 == 0:
                    logger.info(
                        f"Productos extraídos: {total_productos}"
                    )

                # Buscar siguiente registro
                siguiente = soup.find("a", rel="next")

                if siguiente:

                    url_actual = urljoin(
                        BASE_URL,
                        siguiente["href"]
                    )

                    time.sleep(PAUSE_SECONDS)

                else:

                    url_actual = None

        duracion = time.perf_counter() - inicio

        logger.info("EXTRACCIÓN FINALIZADA")
        logger.info(f"Total de productos: {total_productos}")
        logger.info(f"Duración: {duracion:.2f} segundos")
        logger.info(f"Archivo generado: {OUTPUT_FILE}")

    except Exception:

        logger.exception("ERROR DURANTE LA EXTRACCIÓN")

        raise

    finally:

        session.close()


# ==========================================
# 5. PUNTO DE ENTRADA
# ==========================================

if __name__ == "__main__":

    run_extraction()