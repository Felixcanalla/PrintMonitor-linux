# 🖨️ PrintMonitor

Sistema de monitoreo de impresoras desarrollado en Django.

Permite visualizar el estado de impresoras en red mediante consultas periódicas (polling) utilizando SNMP.

---

## 🚀 Tecnologías utilizadas

- Python 3.11
- Django
- PostgreSQL
- Gunicorn
- Nginx
- Ubuntu (Linux)
- cron (para tareas programadas)

---

## 📌 Funcionalidades

- Dashboard web para visualizar impresoras
- Consulta automática de estado cada X minutos
- Soporte SNMP
- Administración desde panel de Django
- Persistencia en base de datos PostgreSQL

---

## 🧱 Arquitectura
Cliente (navegador)
↓
Nginx
↓
Gunicorn
↓
Django
↓
PostgreSQL


---

## ⚙️ Instalación

### 1. Clonar el repositorio

```bash
git clone https://github.com/Felixcanalla/PrintMonitor-linux.git
cd PrintMonitor



### 2. Crear Entorno Virtual

python3.11 -m venv venv
source venv/bin/activate

### 3.Instalar dependencias

pip install -r requirements.txt
