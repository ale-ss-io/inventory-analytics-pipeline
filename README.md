# Operación Altiplano
## Prueba técnica – Data Lead | Grupo Huerpel

### 1. Descripción del proyecto

Desarrollo de un pipeline de datos para extraer, validar, transformar y almacenar información de productos e inventario, generando conjuntos de datos preparados para su análisis y visualización mediante Looker Studio.

El proyecto integra procesos de extracción, control de calidad, procesamiento y generación de indicadores para apoyar el análisis de inventario.

### 2. Arquitectura

El flujo de procesamiento implementado es:

**Extracción → Validación → Perfilado → Transformación → Carga en SQLite → Exportación CSV → Visualización**

### 3. Tecnologías utilizadas

- Python
- SQLite
- Pandas
- Requests
- BeautifulSoup
- CSV y JSONL
- Google Sheets
- Looker Studio
- Git

### 4. Estructura del proyecto

```text
operacion_altiplano/
│
├── data/
│   ├── raw/
│   ├── clean/
│   ├── quarantine/
│   ├── consumption/
│   └── operacion_altiplano.db
│
├── src/
│   ├── __init__.py
│   ├── extractor.py
│   ├── validation.py
│   ├── profiling.py
│   ├── transformation.py
│   └── loader.py
│
├── explorar_portal.py
├── main.py
├── requirements.txt
└── .gitignore
```

### 5. Proceso de datos

1. **Extracción:** obtención de registros del portal de productos.
2. **Validación:** revisión de integridad y consistencia de los datos extraídos.
3. **Perfilado:** identificación de características, valores faltantes y posibles anomalías.
4. **Transformación:** limpieza, normalización y separación de registros rechazados.
5. **Carga:** almacenamiento de los registros válidos en una base de datos SQLite.
6. **Exportación:** generación de archivos CSV para su consumo analítico.

### 6. Resultados del procesamiento

| Indicador | Resultado |
|---|---:|
| Registros extraídos | 2,675 |
| Registros válidos | 2,643 |
| Registros en cuarentena | 32 |
| Calidad de datos | 98.80% |

### 7. Indicadores y análisis desarrollados

El proyecto contempla los siguientes análisis:

- Valor del inventario por categoría.
- Distribución del inventario por proveedor y ciudad.
- Identificación de productos sin existencias.
- Evolución mensual de altas de productos.
- Estadísticas de precios por categoría.
- Indicadores de calidad de datos.

### 8. Instalación y ejecución

Clonar el repositorio y acceder a la carpeta del proyecto.

Crear un entorno virtual:

```bash
python -m venv venv
```

Activar el entorno virtual en Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Instalar las dependencias:

```bash
pip install -r requirements.txt
```

Ejecutar el pipeline:

```bash
python main.py
```

### 9. Archivos de consumo

Los archivos CSV generados se encuentran en:

```text
data/consumption/
```

Estos conjuntos de datos están preparados para alimentar las visualizaciones y el dashboard desarrollado en Looker Studio.

---

**Proyecto desarrollado como parte del proceso de selección para la posición de Data Lead en Grupo Huerpel.**