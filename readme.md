# Auditoría y Respaldo Automatizado de Red — Telecom Transandina

Script en Python desarrollado para la asignatura **Programación y Automatización de Redes Inteligentes (Semana 6 — IACC)** por **Olga Jara López**.

## Propósito

Automatiza la conexión segura vía SSHv2 (`netmiko`) hacia nodos regionales, verifica la configuración de `service password-encryption`, respalda la `running-config` con marca temporal UTC y registra eventos estructurados con `logging` y manejo controlado de excepciones (`NetmikoTimeoutException`, `NetmikoAuthenticationException`).

## Requisitos

* Python 3.10+

* Dependencia principal:

```
pip install netmiko

```

## Variables de entorno requeridas

Para evitar el *hardcoding* de credenciales, configure las siguientes variables antes de ejecutar el script:

```
export NET_SSH_USER="admin_auditor"
export NET_SSH_PASS="tu_password_ssh"
export NET_ENABLE_SECRET="tu_enable_secret"
export BACKUP_DIR="respaldos_red"

```

## Ejecución

```
python3 auditoria_respaldo_transandina.py

```

Los respaldos se almacenan en `respaldos_red/` y la bitácora de auditoría en `auditoria_transandina.log` (ambos excluidos del control de versiones mediante `.gitignore`).