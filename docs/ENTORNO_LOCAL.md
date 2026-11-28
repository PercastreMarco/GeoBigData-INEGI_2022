# Entorno local (WSL + VS Code)

Guía para preparar y usar el entorno de desarrollo del proyecto, con los problemas que ya encontramos y su solución.

## 1. Requisitos

| Componente | Versión | Para qué |
|------------|---------|----------|
| WSL con Ubuntu 22.04 | — | Sistema donde se ejecuta todo |
| VS Code + extensión Remote-WSL | — | Editor conectado a WSL |
| Python | 3.10 (el del sistema) | Scripts del proyecto |
| Java | OpenJDK 11 | Requerido por Spark |
| Apache Spark (PySpark) | 3.2.2 | ETL y análisis |
| Apache Sedona | 1.2.0 (jars `1.2.0-incubating`, geotools-wrapper `1.1.0-25.2`) | Geometrías y SQL espacial |
| MongoDB Atlas | M0 (512 MB) | Almacenamiento |

Las versiones de Spark y Sedona son las del notebook original; los jars deben coincidir con la versión del paquete `apache-sedona`.

## 2. Entorno virtual (`.venv`)

Un entorno virtual es una carpeta del proyecto con su **propia copia de Python y de sus librerías**. Cuando está activo, `python` y `pip` apuntan a esa copia y no al Python del sistema.

Para qué sirve:

1. **Aislar las librerías del proyecto.** Lo que instalas no se mezcla con el Python de Ubuntu ni con otros proyectos. Sin él, `pip` instala en `~/.local`, un lugar compartido.
2. **Evitar conflictos de versiones.** PySpark, GeoPandas y Sedona son sensibles a las versiones (aquí necesitamos `numpy<2` y `pyspark==3.2.2`).
3. **Proteger el sistema.** Ubuntu usa su Python para herramientas internas; cambiarlo con `pip` puede romperlas.
4. **Reproducibilidad.** `requirements.txt` recrea el mismo entorno en otra máquina.
5. **Repo limpio.** `.venv/` pesa cientos de MB y está en `.gitignore`; solo se versiona `requirements.txt`.

La activación solo vale para esa terminal. Si abres una terminal nueva hay que activarlo otra vez.

### Crear y activar

```bash
cd ~/GeoBigData-INEGI_2022
python3 -m venv .venv              # solo la primera vez
source .venv/bin/activate          # cada terminal nueva
pip install -r requirements.txt
```

Comprueba que el prompt empiece con `(.venv)`. En VS Code, *Python: Select Interpreter* → `.venv` hace que las terminales nuevas lo activen solas.

Alternativa sin activar: `.venv/bin/python scripts/<script>.py`.

## 3. Java 11 y `JAVA_HOME`

```bash
sudo apt-get update
sudo apt-get install -y openjdk-11-jdk-headless
java -version                      # debe mostrar 11.x
echo 'export JAVA_HOME=/usr/lib/jvm/java-11-openjdk-amd64' >> ~/.bashrc
source ~/.bashrc
```

Los mensajes `Adding debian:...` y `head: cannot open '/etc/ssl/certs/java/cacerts'` durante la instalación son normales.

## 4. Credenciales (`.env`)

El archivo `.env` está en la raíz y **nunca se sube a git** (`.gitignore`):

```
MONGODB_URI=mongodb+srv://<usuario>:<contraseña>@<host>.mongodb.net/?retryWrites=true&w=majority&appName=GeoBigDataCluster
MONGODB_DB=geobigdata_inegi
```

Para revisarlo sin mostrar la contraseña:

```bash
sed -E 's#(mongodb\+srv://[^:]+:)[^@]*@#\1***@#' .env
```

## 5. Estructura del repositorio

```
GeoBigData-INEGI_2022/
├── casos/fase1_aguascalientes/config.yaml          # parámetros del análisis y rutas de datos
├── data/                       # (ignorado) rechazos de validación
│   └── raw/                    # (ignorado) Parquet descargados
├── docs/                       # documentación
├── scripts/
│   ├── 01_descargar_datos.py
│   ├── 02_inspeccionar_parquets.py
│   ├── 03_cargar_mongodb.py
│   ├── esquema_mongodb.py      # validadores e índices
│   └── test_conexion.py
├── requirements.txt
└── .env                        # (ignorado) credenciales
```

## 6. Flujo de comandos

```bash
source .venv/bin/activate
python scripts/01_descargar_datos.py                       # descarga y extrae Aguascalientes
python scripts/02_inspeccionar_parquets.py                 # revisa columnas y tipos
python scripts/03_cargar_mongodb.py --completo --solo-validar   # valida todo, sin escribir
python scripts/03_cargar_mongodb.py --vaciar               # muestra de 1000 + mide capacidad
python scripts/03_cargar_mongodb.py --completo             # carga todo Aguascalientes
```

La descarga baja los zips completos de México (~1.1 GB y ~0.5 GB), extrae solo el estado configurado y borra el zip.

## 7. Problemas encontrados y soluciones

| Síntoma | Causa | Solución |
|---------|-------|----------|
| `ModuleNotFoundError: No module named 'pyarrow'` | `pip` instaló fuera del `.venv` | Activar `.venv` y repetir `pip install -r requirements.txt` |
| `pip` dice "Defaulting to user installation" | El entorno no estaba activo | `source .venv/bin/activate` |
| `Command 'python' not found` | Fuera del `.venv` solo existe `python3` | Activar el entorno |
| `pip install -r requirements.txt` no imprime nada | El archivo está vacío | `wc -c requirements.txt`; recrearlo |
| Un script no hace nada o no existe | Archivo vacío o no copiado | `wc -c scripts/*.py` y compararlo con el tamaño esperado |
| `apt` da `404 Not Found` al instalar Java | Índice de paquetes desactualizado | `sudo apt-get update` y reintentar |
| `JAVA_HOME is not set` / `Java gateway process exited` | Falta Java o la variable | Instalar Java 11 y exportar `JAVA_HOME` |
| `NXDOMAIN` al conectar a Atlas | El clúster M0 está **en pausa** (el registro DNS desaparece) | Atlas → Database → Clusters → **Resume**; esperar a que esté activo |
| `pandas 2` con PySpark 3.2.2 | PySpark 3.2 es anterior a pandas 2; `toPandas()` puede fallar | El ETL no usa `toPandas()`; si hace falta, fijar `pandas<2` y `geopandas<1` |

### Avisos de Spark que no son errores

`WARN Utils: Your hostname ... resolves to a loopback address`, `WARNING: An illegal reflective access operation has occurred` y `Unable to load native-hadoop library` son normales con Java 11 y Spark 3.2.2.

### Clúster M0 en pausa

Atlas pausa los clústeres gratuitos tras un periodo de inactividad. Cuando pasa, el host deja de resolver. Se reanuda con **Resume** y no se pierden datos. Conviene comprobar el estado antes de cada sesión.
