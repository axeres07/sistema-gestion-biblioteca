import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import date, timedelta

# Configuración SMTP
SMTP_HOST     = "smtp.gmail.com"
SMTP_PORT_SSL = 465
SMTP_USER     = os.getenv("SMTP_USER", "")
SMTP_PASS     = os.getenv("SMTP_PASS", "")

def enviar_correo_ssl(destinatario, datos):
    msg = MIMEMultipart()
    msg['From']    = SMTP_USER
    msg['To']      = destinatario
    msg['Subject'] = f"Detalle de Préstamo: {datos['titulo']}"

    cuerpo = f"""
Hola,

Se ha generado un nuevo préstamo con los siguientes datos:

• Código Estudiante: {datos['codigo_estudiante']}
• Nombre:            {datos['nombre_estudiante']}
• ISBN:              {datos['isbn']}
• Título:            {datos['titulo']}
• Fecha Préstamo:    {datos['fecha_prestamo']}
• Fecha Límite:      {datos['fecha_limite']}

Por favor, devuélvelo antes de la fecha límite para evitar multas.

Saludos,
Biblioteca
"""
    msg.attach(MIMEText(cuerpo, 'plain'))

    try:
        with smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT_SSL) as server:
            server.login(SMTP_USER, SMTP_PASS)
            server.send_message(msg)
        print("Correo enviado con éxito a", destinatario)
    except Exception as e:
        print("Error enviando correo:", e)

if __name__ == "__main__":
    correo_prueba = os.getenv("SMTP_USER", "")
    datos_prueba = {
        'codigo_estudiante': 'A001',
        'nombre_estudiante': 'Axel Tavares',
        'isbn': '978-1234567890',
        'titulo': 'Aprendiendo Python',
        'fecha_prestamo': date.today().isoformat(),
        'fecha_limite':   (date.today() + timedelta(days=7)).isoformat()
    }
    enviar_correo_ssl(correo_prueba, datos_prueba)
