import logging
from pathlib import Path

from src.extractor import run_extraction
from src.validation import (
    validate_extraction,
    validate_transformation
)
from src.profiling import profile_data
from src.transformation import transform_data
from src.loader import load_data, export_data


# Configuración del registro general del pipeline
# Configuración centralizada de registros
LOG_DIR = Path("logs")
LOG_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(
            LOG_DIR / "pipeline.log",
            encoding="utf-8"
        ),
        logging.StreamHandler()
    ],
    force=True
)

logger = logging.getLogger(__name__)

# Registro específico del extractor
extractor_logger = logging.getLogger("src.extractor")
extractor_logger.addHandler(
    logging.FileHandler(
        LOG_DIR / "extractor.log",
        encoding="utf-8"
    )
)
extractor_logger.setLevel(logging.INFO)


def main():

    try:

        print("\n======================================")
        print("INICIO DEL PIPELINE: OPERACIÓN ALTIPLANO")
        print("======================================")

        logger.info("INICIO DEL PIPELINE")

        # 1. Extracción
        print("\n[1/7] Extrayendo productos...")
        run_extraction()

        # 2. Validación de extracción
        print("\n[2/7] Validando extracción...")
        validate_extraction()

        # 3. Perfilamiento
        print("\n[3/7] Perfilando datos originales...")
        profile_data()

        # 4. Transformación
        print("\n[4/7] Transformando datos...")
        transform_data()

        # 5. Validación de transformación
        print("\n[5/7] Validando transformación...")
        validate_transformation()

        # 6. Carga a SQLite
        print("\n[6/7] Cargando datos a SQLite...")
        load_data()

        # 7. Exportación de indicadores
        print("\n[7/7] Exportando indicadores...")
        export_data()

        print("\n======================================")
        print("PIPELINE FINALIZADO EXITOSAMENTE")
        print("======================================")

        logger.info("PIPELINE FINALIZADO EXITOSAMENTE")

    except Exception:

        logger.exception("ERROR DURANTE LA EJECUCIÓN DEL PIPELINE")

        print("\nERROR: El pipeline se detuvo.")
        print("Consulta logs/pipeline.log para más detalles.")

        raise


if __name__ == "__main__":
    main()