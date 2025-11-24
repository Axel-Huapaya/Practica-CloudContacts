CloudContacts ☁️ - Agenda en la Nube

CloudContacts es una aplicación web de gestión de contactos diseñada para demostrar el despliegue seguro en la nube. Utiliza una arquitectura de doble servidor en AWS, separando la lógica de negocio de la persistencia de datos.

Frontend: HTML5 + Tailwind CSS (Diseño Responsivo).

Backend: Python 3 + Flask.

Base de Datos: MySQL.

Infraestructura: AWS EC2 (Ubuntu/Debian).

🏗 Arquitectura del Sistema

El proyecto implementa una Arquitectura de Dos Niveles (Tier-2 Architecture) para maximizar la seguridad y el aislamiento:

1. Servidor Web (EC2-WEB) 🌐

Rol: Servidor Público.

Software: Flask + Gunicorn + Systemd.

Red: Tiene asignada una IP Elástica.

Acceso: Expuesto a internet únicamente por el Puerto 80 (HTTP).

2. Servidor de Base de Datos (EC2-DB) 🔒

Rol: Servidor Privado.

Software: MySQL Server.

Red: Sin acceso directo desde internet.

Acceso: Restringido mediante Security Groups para aceptar tráfico exclusivamente desde la EC2-WEB.

🚀 Guía de Despliegue Paso a Paso

Paso 1: Configuración de Seguridad (AWS Security Groups)

⚠️ Crítico: Configurar esto antes de lanzar las instancias para garantizar el aislamiento.

Grupo de Seguridad WEB (sg-web):

Inbound: SSH (22) -> Mi IP (Para administración).

Inbound: HTTP (80) -> 0.0.0.0/0 (Acceso público).

Grupo de Seguridad DB (sg-db):

Inbound: SSH (22) -> Mi IP (Solo configuración inicial).

Inbound: MYSQL/Aurora (3306) -> Origen: Custom -> Seleccionar sg-web (ID del grupo web).

Nota: Esta regla es la que conecta los dos servidores de forma segura.

Paso 2: Configuración del Servidor de Base de Datos (EC2-DB)

Conéctate vía SSH a tu instancia de base de datos:

Actualizar e instalar MySQL:

sudo apt update
sudo apt install mysql-server -y


Permitir conexiones externas:
Por defecto, MySQL solo escucha en localhost. Debemos cambiar esto para que escuche a la red privada de AWS.

sudo nano /etc/mysql/mysql.conf.d/mysqld.cnf


Busca la línea bind-address y cámbiala a:

bind-address = 0.0.0.0


Guarda (Ctrl+O) y sal (Ctrl+X).

Reiniciar servicio:

sudo systemctl restart mysql


Crear Base de Datos y Usuario:
Ingresa a la consola de MySQL:

sudo mysql


Ejecuta los siguientes comandos SQL:

-- Crear la BD
CREATE DATABASE cloudcontacts;

-- Crear usuario (CAMBIAR 'StrongPass123!' por una contraseña real)
CREATE USER 'clouduser'@'%' IDENTIFIED BY 'StrongPass123!';

-- Otorgar permisos remotos
GRANT ALL PRIVILEGES ON cloudcontacts.* TO 'clouduser'@'%';
FLUSH PRIVILEGES;

-- Seleccionar la BD y crear la tabla
USE cloudcontacts;

CREATE TABLE contacts (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    telefono VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

EXIT;


🔍 Importante: Anota la IP Privada de esta instancia (ej. 172.31.x.x).

Paso 3: Configuración del Servidor Web (EC2-WEB)

Conéctate vía SSH a tu instancia web.

Preparar el entorno:

sudo apt update
sudo apt install python3-pip python3-venv git -y


Clonar el proyecto:

git clone [https://github.com/Axel-Huapaya/Practica-cloudcontacts.git](https://github.com/Axel-Huapaya/Practica-cloudcontacts.git)
cd cloudcontacts


Configurar Python:

python3 -m venv venv
source venv/bin/activate
pip install flask flask-sqlalchemy pymysql python-dotenv gunicorn


Configurar Variables de Entorno:
Crea el archivo .env. Nunca subas este archivo al repositorio.

nano .env


Pega el siguiente contenido:

# IP Privada de tu EC2-DB
DB_HOST=172.31.XX.XX
DB_USER=clouduser
DB_PASSWORD=StrongPass123!
DB_NAME=cloudcontacts
SECRET_KEY=una_clave_muy_secreta_y_random


Paso 4: Ejecución en Producción (Systemd + Gunicorn)

Configuraremos la aplicación para que se inicie automáticamente si el servidor se reinicia.

Crear el servicio:

sudo nano /etc/systemd/system/cloudcontacts.service


Contenido del servicio:
(Asegúrate de que el usuario ubuntu y las rutas coincidan con tu instalación)

[Unit]
Description=Gunicorn instance to serve CloudContacts
After=network.target

[Service]
User=ubuntu
Group=www-data
WorkingDirectory=/home/ubuntu/cloudcontacts
Environment="PATH=/home/ubuntu/cloudcontacts/venv/bin"
ExecStart=/home/ubuntu/cloudcontacts/venv/bin/gunicorn --workers 3 --bind 0.0.0.0:80 app:app

[Install]
WantedBy=multi-user.target


Iniciar y habilitar:

sudo systemctl start cloudcontacts
sudo systemctl enable cloudcontacts


✅ Verificación

Copia la IP Elástica de tu instancia EC2-WEB.

Pégala en tu navegador.

Deberías ver el formulario de CloudContacts.

Intenta guardar un contacto. Si funciona, significa que la conexión entre servidores (Web -> DB) es exitosa.

📂 Estructura de Archivos

cloudcontacts/
├── app.py            # Lógica principal (Flask + SQLAlchemy)
├── .env              # Variables de entorno (NO en repo)
├── requirements.txt  # Dependencias
├── static/           # Archivos estáticos (CSS/JS)
└── templates/        # Plantillas HTML
    ├── index.html    # Formulario
    └── contacts.html # Lista de contactos
