# Revisión de credenciales y cifrado en tránsito

2026-12-04 01:40.

## 1. Archivos de secretos

| Comprobación | Resultado |
|---|---|
| `.env` en .gitignore | sí |
| `data/` en .gitignore | sí |
| `.env` versionado | no |
| Permisos de `.env` | 0o600 (recomendado 0o600) |

## 2. Patrones de secretos en archivos versionados

Archivos revisados: 139. Hallazgos (sin valores): **0**.


## 3. Cifrado en tránsito

| Comprobación | Resultado |
|---|---|
| Conexión con el URI normal (TLS) | correcta |
| Conexión con TLS deshabilitado | rechazada (ServerSelectionTimeoutError) |

El cifrado en reposo lo aplica el proveedor del clúster; no se puede comprobar desde el cliente.
