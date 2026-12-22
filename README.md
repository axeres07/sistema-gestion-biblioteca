# Sistema de Gestión de Biblioteca

Aplicación de escritorio para registrar préstamos de biblioteca, desarrollada en Python con Tkinter y PostgreSQL.

## Funciones
- Registro de préstamos para alumnos y profesores
- Validación de solicitante y ejemplar en base de datos
- Cálculo automático de fecha límite: 7 días para alumnos, 14 para profesores
- Envío de correo con los detalles del préstamo vía SMTP

## Tecnologías
Python · Tkinter · PostgreSQL · psycopg2 · SMTP (Gmail)

## Configuración
1. Instala dependencias: `pip install -r requirements.txt`
2. Crea tu archivo `.env` a partir de `.env.example` con tus credenciales de base de datos y correo. Nunca subas el `.env` al repositorio.
3. Ejecuta la aplicación desde tu entorno local.

## Seguridad
Las credenciales se leen desde variables de entorno. El repositorio no contiene contraseñas.
