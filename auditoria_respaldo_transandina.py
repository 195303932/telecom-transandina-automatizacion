"""
Módulo de Auditoría y Respaldo Automatizado de Configuraciones de Red.
Empresa: Telecom Transandina | Autor: Olga Jara López (Estudiante IACC)
"""

import os
import logging
from datetime import datetime, timezone
from netmiko import ConnectHandler
from netmiko.exceptions import NetmikoTimeoutException, NetmikoAuthenticationException

# Configuración de auditoría estructurada (UTC) en archivo y consola
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s UTC | %(levelname)-8s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.FileHandler("auditoria_transandina.log", encoding="utf-8"),
        logging.StreamHandler(),
    ],
)

# Variables globales obtenidas desde variables de entorno (cero hardcoding)
DIRECTORIO_RESPALDOS = os.environ.get("BACKUP_DIR", "respaldos_red")
USUARIO_SSH = os.environ.get("NET_SSH_USER", "admin_auditor")
PASSWORD_SSH = os.environ.get("NET_SSH_PASS", "")
SECRET_ENABLE = os.environ.get("NET_ENABLE_SECRET", "")


def auditar_y_respaldar_nodo(nodo: dict) -> bool:
    """Audita cifrado básico y respalda la running-config vía SSHv2."""
    hostname, ip_host = nodo.get("hostname", nodo["host"]), nodo["host"]
    conexion = None
    params = {
        "device_type": nodo["device_type"],
        "host": ip_host,
        "username": USUARIO_SSH,
        "password": PASSWORD_SSH,
        "secret": SECRET_ENABLE,
        "timeout": 10,
    }
    try:
        logging.info(f"[{hostname}] Iniciando conexión SSHv2 hacia {ip_host}...")
        conexion = ConnectHandler(**params)
        conexion.enable()
        salida = conexion.send_command("show running-config | include service password-encryption")
        if "service password-encryption" not in salida:
            logging.warning(f"[{hostname}] ALERTA: 'service password-encryption' inactivo.")
        else:
            logging.info(f"[{hostname}] Auditoría OK: Cifrado de contraseñas verificado.")
        running_config = conexion.send_command("show running-config")
        os.makedirs(DIRECTORIO_RESPALDOS, exist_ok=True)
        ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        ruta = os.path.join(DIRECTORIO_RESPALDOS, f"{hostname}_{ts}.cfg")
        with open(ruta, "w", encoding="utf-8") as f:
            f.write(running_config)
        logging.info(f"[{hostname}] Respaldo almacenado exitosamente en: {ruta}")
        return True
    except NetmikoTimeoutException as err_timeout:
        logging.error(f"[{hostname}] TIMEOUT DE CONEXIÓN ({ip_host}): {err_timeout}")
        return False
    except NetmikoAuthenticationException as err_auth:
        logging.error(f"[{hostname}] FALLO DE AUTENTICACIÓN ({ip_host}): {err_auth}")
        return False
    except Exception as err_gral:
        logging.exception(f"[{hostname}] ERROR INESPERADO ({ip_host}): {err_gral}")
        return False
    finally:
        if conexion is not None:
            conexion.disconnect()
            logging.info(f"[{hostname}] Sesión SSH cerrada de forma segura.")


if __name__ == "__main__":
    inventario = [
        {"hostname": "Nodo-Salud-01", "host": "10.10.1.10", "device_type": "cisco_ios"},
        {"hostname": "Nodo-Mineria-02", "host": "10.10.2.20", "device_type": "cisco_ios"},
    ]
    logging.info("=== INICIO DE AUDITORÍA Y RESPALDO - TELECOM TRANSANDINA ===")
    for disp in inventario:
        auditar_y_respaldar_nodo(disp)
    logging.info("=== FIN DEL PROCESO DE AUDITORÍA ===")