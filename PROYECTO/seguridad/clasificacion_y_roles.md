# Seguridad y privacidad (semana 5)

Estado: v0.3 (8-dic-2026). Sin pendientes de acción en Atlas.

## 1. Clasificación de los datos

No hay datos personales: el SCINCE es un agregado por manzana (con regla de confidencialidad: se ocultan los valores 1 y 2) y el DENUE publica establecimientos económicos. Aun así se clasifica, porque una ubicación puede identificar algo.

| Dato | Dónde | Clasificación | Tratamiento |
|---|---|---|---|
| Clave de manzana y municipio | `manzanas._id`, `municipio` | Público | Sin cambios. |
| Variables del censo (conteos y porcentajes) | `manzanas.variables` | Público (INEGI) | Se conserva la supresión del SCINCE; los valores suprimidos no se guardan, solo se listan en `variables_suprimidas`. |
| Centroide de la manzana | `manzanas.centroide` | Público; ubicación | La vista de consulta lo **generaliza** a 3 decimales (unos 110 m). |
| Cobertura escolar | `manzanas.cobertura_escolar` | Interno (derivado, con parámetros del proyecto) | Solo roles de análisis y carga. |
| Índice de riesgo y sus componentes | `manzanas.riesgo` | Interno (derivado, versión v1, pesos supuestos) | La vista de consulta solo muestra el índice con 2 decimales y su rango. |
| Nombre, nivel, sostenimiento y ubicación de la escuela | `escuelas` | Público (DENUE) | Sin cambios. |
| Tamaño de personal, clave de manzana y clase SCIAN de la escuela | `escuelas.per_ocu`, `manzana_id`, `scian` | Interno | Se omiten en la vista de consulta. |
| Teléfono, correo, sitio web, razón social y domicilio | no se cargan | Sensible o personal potencial | **Excluidos**: el cargador solo toma las columnas que usa el modelo y el validador rechaza campos no declarados (caso `telefono` en `esquema/resultados_validacion.md`). |
| Credenciales de conexión | `.env` | Sensible | Fuera del repositorio; ver §4. |

## 2. Minimización y generalización

- **Exclusión en origen:** no se cargan campos de contacto ni de domicilio.
- **Exclusión en la salida:** la vista `v_prioridades` solo incluye manzanas con datos educativos publicados (se omiten las 5,095 que no publican ninguno, donde el SCINCE protege viviendas aisladas) y no expone `variables`, `variables_suprimidas`, `cobertura_escolar` ni `meta`.
- **Generalización:** centroide a 3 decimales; índice y rango a 2 decimales.
- **Enmascaramiento:** no aplica, porque no hay identificadores personales.

## 3. Matriz de roles (privilegio mínimo)

| Rol (usuario) | Colecciones y vistas | `find` | `insert` / `update` | Índices, `drop`, `collMod` | Uso |
|---|---|---|---|---|---|
| `rol_consulta` (`u_consulta`) | solo `v_prioridades` y `v_escuelas` | sí | no | no | Consulta de prioridades y escuelas por quien decide. |
| `rol_analista` (`u_analista`) | `manzanas`, `escuelas`, `municipios` y vistas | sí | no | no | Análisis estadístico y dashboard (lectura). |
| `rol_carga` (`u_carga`) | `manzanas`, `escuelas`, `municipios` | sí | sí | no | Recálculo de cobertura y riesgo, altas de documentos. |
| administrador del proyecto | todo | sí | sí | sí | Carga inicial (`--reiniciar`), validadores, índices y vistas. No se usa para consultar ni para analizar. |

Implementación en Atlas (Database Access): `rol_consulta` y `rol_carga` son **roles personalizados** (Atlas admite roles personalizados en clústeres gratuitos; los cambios pueden tardar hasta 30 segundos); `rol_analista` es el rol integrado `read` sobre `proyecto_gto`.

| Rol personalizado | Privilegios (base `proyecto_gto`) |
|---|---|
| `rol_consulta` | acción `find` sobre las colecciones `v_prioridades` y `v_escuelas` |
| `rol_carga` | acciones `find`, `insert` y `update` sobre todas las colecciones de la base |

Los usuarios se crean en Atlas, con contraseñas propias, y sus cadenas de conexión se guardan en `.env` como `MONGODB_URI_CONSULTA`, `MONGODB_URI_ANALISTA` y `MONGODB_URI_CARGA`. **Diseñado y comprobado son cosas distintas:** `seguridad/02_verificar_roles.py` ejecuta las operaciones permitidas y las denegadas con cada usuario y registra el resultado; un rol sin su variable queda como "diseñado, no comprobado". Resultado (3-dic-2026): los tres roles comprobados, 10 de 10 operaciones coinciden con lo esperado en cada uno (`seguridad/verificacion_roles.md`). Atlas responde a una denegación con el código 8000 ("user is not allowed to do action ..."), no con el 13 de MongoDB estándar.

## 4. Credenciales y cifrado

| Aspecto | Medida | Evidencia |
|---|---|---|
| Credenciales | Cadena de conexión en `.env`, ignorado por git; los scripts la leen con `dotenv`; ningún script imprime el URI. | `seguridad/03_revisar_credenciales.py` (.gitignore, archivos y, con `--historial`, historial). |
| Cifrado en tránsito | Atlas exige TLS: una conexión con TLS deshabilitado se rechaza. | `seguridad/revision_credenciales.md` |
| Cifrado en reposo | Atlas cifra por defecto los datos en reposo con AES-256: en un clúster Core el proveedor de nube cifra los volúmenes y administra las llaves en su KMS; la medida está siempre activa y no se puede desactivar. Se puede añadir cifrado a nivel de base con llaves propias, que aquí no se usa. No es verificable desde el cliente; se cita la documentación del proveedor. | MongoDB, *Atlas Encryption at Rest Overview* (https://www.mongodb.com/docs/atlas/security-encryption-at-rest-overview/) y *Atlas Security FAQ* (https://www.mongodb.com/docs/atlas/reference/faq/security.md) |
| Acceso por red | Lista de direcciones IP permitidas del proyecto de Atlas. Hasta el 3-dic-2026 contenía la entrada `0.0.0.0/0` («Acceso abierto - desarrollo»), que permitía intentar la conexión desde cualquier IP, con solo autenticación y TLS como barrera. **Cerrado el 8-dic-2026:** se agregó la IP propia (`/32`, «Proyecto del INEGI: Trabajo escrito») y se eliminó `0.0.0.0/0`. La lista queda con tres direcciones `/32` (dos de la configuración inicial y la propia). Verificado el 8-dic-2026 20:25 con `python PROYECTO/ejecutar_todo.py --desde roles --hasta roles` (OK). Si cambia la red de trabajo o de la demostración, hay que agregar esa IP. | Captura de Network Access del 8-dic-2026 y paso `roles` de la corrida integrada |
| Rotación | Si una cadena de conexión se expone, se cambia la contraseña del usuario en Atlas. | - |

## 5. Límites

- Atlas M0 no ofrece auditoría de accesos; no se registra quién consultó qué.
- Las vistas limitan columnas y filas, pero un usuario con `rol_analista` ve los detalles del SCINCE por manzana: se acepta porque son datos públicos con la protección del INEGI.
- No se usó cifrado a nivel de campo porque no hay campos sensibles que cifrar.
- DocumentDB: las vistas, los roles personalizados y `$round` en vistas deben verificarse por separado.
