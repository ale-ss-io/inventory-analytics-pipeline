# Inventory Analytics Pipeline
## Caso Práctico: Operación Altiplano

## 1. Descripción del proyecto

Este proyecto implementa un pipeline de datos de extremo a extremo para extraer, validar, perfilar, transformar y almacenar información de productos e inventario obtenida de un catálogo web.

La solución convierte registros originales en conjuntos de datos estructurados y preparados para su análisis, incorporando controles de calidad y un dashboard interactivo desarrollado en Looker Studio.

El objetivo es demostrar un flujo modular de procesamiento de datos, desde su extracción hasta la generación de indicadores para apoyar el análisis de inventario.

## 2. Dashboard interactivo

**Visualización en Looker Studio:**

[Consultar dashboard de Operación Altiplano](https://datastudio.google.com/reporting/d7a0e9c8-fd40-4af5-afe2-61e14cac3b0b)

El dashboard contiene siete páginas:

1. Portada del proyecto.
2. Introducción y objetivos.
3. Valor del inventario por categoría.
4. Distribución del inventario por proveedor y ciudad.
5. Productos sin existencias.
6. Evolución mensual de altas de productos.
7. Estadísticas de precios por categoría e indicadores de calidad de datos.

El informe está configurado con permisos públicos de solo lectura.

## 3. Arquitectura

El pipeline implementa una arquitectura modular y secuencial:

```text
              Catálogo web
                   |
                   v
             Extracción
                   |
                   v
        Validación de extracción
                   |
                   v
             Perfilado
                   |
                   v
           Transformación
                   |
                   v
      Validación de transformación
                   |
                   v
            Base de datos
               SQLite
                   |
                   v
             Exportación
                CSV
                   |
                   v
            Google Sheets
                   |
                   v
            Looker Studio
```

La ejecución se coordina desde `main.py`, que integra los diferentes módulos del procesamiento.

### Etapas del pipeline

1. **Extracción:** obtiene información de productos del catálogo web mediante solicitudes HTTP y análisis del contenido HTML.
2. **Validación de extracción:** comprueba la integridad y completitud de los registros obtenidos.
3. **Perfilado:** examina las características de los datos originales para identificar valores faltantes, inconsistencias y posibles anomalías.
4. **Transformación:** limpia y normaliza los registros, separando los datos válidos de aquellos que presentan problemas.
5. **Validación de transformación:** verifica los resultados del procesamiento.
6. **Carga:** almacena los registros válidos en una base de datos SQLite.
7. **Exportación:** genera archivos CSV preparados para su consumo analítico y visualización.

## 4. Tecnologías utilizadas

| Tecnología | Aplicación |
|---|---|
| Python | Implementación del pipeline |
| Requests | Solicitudes HTTP |
| BeautifulSoup | Análisis y extracción de contenido HTML |
| SQLite | Almacenamiento estructurado |
| JSONL | Conservación de registros originales, limpios y rechazados |
| CSV | Exportación de conjuntos de datos analíticos |
| Google Sheets | Integración de datos para visualización |
| Looker Studio | Desarrollo del dashboard interactivo |
| Git y GitHub | Control de versiones y almacenamiento del código |

## 5. Estructura del proyecto

```text
inventory-analytics-pipeline/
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
├── README.md
└── .gitignore
```

### Descripción de directorios

- `raw/`: conserva los registros originales obtenidos durante la extracción.
- `clean/`: contiene los registros que superaron el proceso de transformación.
- `quarantine/`: almacena los registros rechazados para su inspección.
- `consumption/`: contiene los archivos CSV preparados para el análisis.
- `src/`: agrupa los módulos responsables de las diferentes etapas del pipeline.
- `data/operacion_altiplano.db`: base de datos SQLite con los registros procesados.

## 6. Resultados y calidad de datos

El procesamiento realizado produjo los siguientes resultados:

| Indicador | Resultado |
|---|---:|
| Registros extraídos | 2,675 |
| Registros válidos | 2,643 |
| Registros en cuarentena | 32 |
| Calidad de datos | 98.80% |

La calidad de datos representa la proporción de registros válidos respecto al total de registros extraídos.

Los registros rechazados se conservan por separado para facilitar su inspección y evitar su eliminación silenciosa.

## 7. Análisis desarrollados

Los conjuntos de datos generados permiten responder las siguientes preguntas:

- ¿Cuál es el valor del inventario por categoría?
- ¿Cómo se distribuye el inventario entre proveedores y ciudades?
- ¿Qué productos presentan existencias iguales a cero?
- ¿Cómo ha evolucionado el registro de nuevos productos a lo largo del tiempo?
- ¿Cómo se comportan los precios promedio, mínimos y máximos entre categorías?
- ¿Qué proporción de los registros extraídos cumple con los criterios de calidad establecidos?

## 8. Decisiones técnicas y alternativas consideradas

Las decisiones de implementación se orientaron a construir una solución modular, reproducible y adecuada al alcance del proyecto.

### SQLite como motor de almacenamiento

Se utilizó SQLite por su facilidad de configuración, almacenamiento relacional y capacidad para operar sin requerir un servidor de base de datos independiente.

**Alternativa:** PostgreSQL. Se considera una opción para escenarios con mayor concurrencia, múltiples usuarios y necesidades de administración centralizada.

### JSONL para los datos intermedios

Se utilizó JSONL para conservar los registros originales, procesados y rechazados de manera independiente.

Este formato facilita la inspección individual de registros y la trazabilidad entre las diferentes etapas.

**Alternativa:** Parquet. Podría utilizarse en escenarios con mayores volúmenes de información y necesidades de almacenamiento columnar.

### CSV para el consumo analítico

Se eligió CSV por su compatibilidad con herramientas de análisis y visualización, particularmente Google Sheets y Looker Studio.

**Alternativa:** una conexión directa a una base de datos o un almacén analítico centralizado, que podría reducir la dependencia de archivos intermedios.

### Arquitectura modular en Python

Se separaron las responsabilidades de extracción, validación, perfilado, transformación y carga en diferentes módulos.

Esta organización facilita el mantenimiento, la identificación de errores y la modificación individual de las etapas.

**Alternativa:** implementar un framework especializado de procesamiento y orquestación. Para el alcance actual, se priorizó una implementación modular sin incorporar infraestructura adicional.

### Orquestación del proceso

La ejecución se coordina desde `main.py`, manteniendo una secuencia definida de procesamiento.

No se incorporó un orquestador externo como Apache Airflow, ya que la solución actual no requiere administrar múltiples flujos ni dependencias complejas entre procesos.

## 9. Supuestos y limitaciones de los datos

La solución considera los siguientes supuestos:

- El catálogo web se encuentra disponible durante el proceso de extracción.
- La información de los productos está contenida en elementos HTML que pueden identificarse y procesarse mediante técnicas de extracción web.
- Los atributos de los productos mantienen una estructura suficientemente consistente para permitir su interpretación automatizada.
- Los precios y existencias representan los valores disponibles al momento de la extracción.
- Las fechas de registro corresponden a la información proporcionada por el portal.
- El conjunto extraído representa una fotografía del catálogo disponible y no un historial completo de movimientos de inventario.

### Limitaciones identificadas

- Los cambios en la estructura HTML del portal pueden requerir modificaciones en el extractor.
- Los valores inconsistentes o mal formados pueden afectar la interpretación de determinados atributos.
- La información disponible no permite reconstruir movimientos históricos de inventario que no estén registrados en el catálogo.
- Los resultados dependen de la disponibilidad y calidad de la información proporcionada por la fuente.

Por lo tanto, los indicadores deben interpretarse considerando el alcance y las limitaciones de los datos disponibles.

## 10. Instalación y ejecución

### Requisitos previos

- Python instalado.
- Git instalado.

### Clonar el repositorio

```bash
git clone https://github.com/ale-ss-io/inventory-analytics-pipeline.git
cd inventory-analytics-pipeline
```

### Crear un entorno virtual

```bash
python -m venv venv
```

### Activar el entorno virtual

En Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### Instalar dependencias

```bash
pip install -r requirements.txt
```

### Ejecutar el pipeline

```bash
python main.py
```

El programa coordina las etapas de extracción, validación, perfilado, transformación, carga en SQLite y exportación de archivos CSV.

Los registros de ejecución se generan en el directorio `logs/`.

## 11. Roadmap y mejoras para producción

Con mayor tiempo de desarrollo, se contemplan las siguientes mejoras:

### Extracción y confiabilidad

- Implementar extracción incremental para evitar procesar nuevamente todo el catálogo en cada ejecución.
- Incorporar mecanismos de reintento, tiempos de espera y manejo de errores HTTP.
- Implementar controles para detectar cambios en la estructura del portal.
- Registrar el historial de ejecuciones y los resultados de cada extracción.

### Almacenamiento y escalabilidad

- Evaluar PostgreSQL para centralizar el almacenamiento y permitir acceso concurrente.
- Incorporar snapshots históricos de inventario para analizar cambios en existencias y precios.
- Separar las estructuras operacionales de las estructuras destinadas al análisis.

### Orquestación y monitoreo

- Automatizar la ejecución periódica del pipeline.
- Evaluar herramientas como Apache Airflow para administrar tareas y dependencias.
- Incorporar monitoreo de ejecuciones, métricas operativas y notificaciones de fallos.

### Calidad y pruebas

- Ampliar las pruebas unitarias y de integración.
- Incorporar reglas de validación específicas para atributos críticos.
- Monitorear la evolución de los indicadores de calidad entre ejecuciones.

### Analítica y despliegue

- Automatizar la actualización de los conjuntos de datos analíticos.
- Mejorar la confiabilidad del proceso de actualización del dashboard.
- Incorporar integración y despliegue continuo (CI/CD).
- Documentar procedimientos de recuperación ante fallos.

## 12. Entregables

- Pipeline modular desarrollado en Python.
- Registros originales, procesados y rechazados.
- Base de datos SQLite.
- Siete conjuntos de datos CSV para consumo analítico.
- Dashboard interactivo en Looker Studio.
- Documentación técnica e instrucciones de instalación y ejecución.