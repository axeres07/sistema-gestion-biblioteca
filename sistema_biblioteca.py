# Tavares Moreno Axel Omar
# Materia: BASES DE DATOS
# Sección D01
# Calendario 2025V
# Profesor Mariscal Lugo Luis Felipe

import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import psycopg2
import os
import smtplib
from datetime import datetime, timedelta, date
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# ——— Configuración SMTP ——————————————————————————
SMTP_HOST     = "smtp.gmail.com"
SMTP_PORT_SSL = 465
SMTP_USER     = os.getenv("SMTP_USER", "")
SMTP_PASS     = os.getenv("SMTP_PASS", "")

def enviar_correo_ssl(destinatario, datos):
    msg = MIMEMultipart()
    msg['From']    = SMTP_USER
    msg['To']      = destinatario
    msg['Subject'] = "Detalles del Préstamo"

    cuerpo = f""" 
Detalles del préstamo

Solicitante:
  Nombre:          {datos['nombre']}
  ID Préstamo:     {datos['id_prestamo']}

Libro:
  Título:          {datos['titulo']}
  Autor:           {datos['autor']}
  Editorial:       {datos['editorial']}
  Año publicación: {datos['anio']}
  Ejemplar:        {datos['ejemplar']}

Fechas:
  Fecha Préstamo:      {datos['fecha_prestamo']}
  Fecha Límite Entrega:{datos['fecha_limite']}
"""
    msg.attach(MIMEText(cuerpo, 'plain'))

    with smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT_SSL) as server:
        server.login(SMTP_USER, SMTP_PASS)
        server.send_message(msg)

# Configuración de la base de datos
DB_NAME = os.getenv("DB_NAME", "Biblioteca")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")

# Función unificada para registrar préstamo

def mostrar_ventana_registrar_prestamo():
    ventana_prestamo = tk.Toplevel()
    ventana_prestamo.title("Registrar Préstamo")
    ventana_prestamo.geometry("400x400")

    etiquetas = [
        "ID del Solicitante",
        "ID del Libro (ISBN)",
        "ID del Ejemplar",
        "Fecha de Préstamo (YYYY-MM-DD)"
    ]

    entradas = []
    for texto in etiquetas:
        tk.Label(ventana_prestamo, text=texto).pack(pady=2)
        entrada = tk.Entry(ventana_prestamo)
        if texto.endswith("YYYY-MM-DD"):
            entrada.insert(0, date.today().isoformat())
        entrada.pack()
        entradas.append(entrada)

    def registrar_prestamo():
        valores = [e.get() for e in entradas]

        if not all(valores):
            messagebox.showwarning("Campos incompletos", "Por favor, completa todos los campos")
            return

        try:
            conn = psycopg2.connect(
                dbname=DB_NAME,
                user=DB_USER,
                password=DB_PASSWORD,
                host=DB_HOST,
                port=DB_PORT
            )
            cur = conn.cursor()

            # Verificar solicitante
            cur.execute("SELECT 1 FROM Alumno WHERE codigo_estudiante = %s UNION SELECT 1 FROM Profesor WHERE codigo = %s", (valores[0], valores[0]))
            if not cur.fetchone():
                messagebox.showerror("Error", "El solicitante no existe")
                return

            # Verificar ejemplar
            cur.execute("SELECT 1 FROM Ejemplar WHERE id_ejemplar = %s", (valores[2],))
            if not cur.fetchone():
                messagebox.showerror("Error", "El ejemplar no existe")
                return

            # Calcular días préstamo
            cur.execute("SELECT 1 FROM Alumno WHERE codigo_estudiante = %s", (valores[0],))
            es_alumno = cur.fetchone()
            dias_prestamo = 7 if es_alumno else 14
            fecha_prestamo = datetime.strptime(valores[3], "%Y-%m-%d").date()
            fecha_limite = (fecha_prestamo + timedelta(days=dias_prestamo)).isoformat()

            # Insertar préstamo
            cur.execute("""
                INSERT INTO Prestamo (
                    id_solicitante, id_libro, id_ejemplar, 
                    fecha_prestamo, fecha_limite_entrega
                ) VALUES (%s, %s, %s, %s, %s);
            """, (valores[0], valores[1], valores[2], valores[3], fecha_limite))
            conn.commit()

            # Obtener datos del solicitante
            cur.execute("SELECT nombre, correo FROM Alumno WHERE codigo_estudiante = %s", (valores[0],))
            solicitante = cur.fetchone()
            if not solicitante:
                cur.execute("SELECT nombre, correo FROM Profesor WHERE codigo = %s", (valores[0],))
                solicitante = cur.fetchone()

            if not solicitante:
                messagebox.showerror("Error", "No se encontró al solicitante en la base de datos")
                return

            nombre_solicitante, correo = solicitante

            # Obtener datos del libro
            cur.execute("""
                SELECT titulo, autor, editorial, anio_publicacion 
                FROM Libro 
                WHERE isbn = %s
            """, (valores[1],))
            libro = cur.fetchone()

            if not libro:
                messagebox.showerror("Error", "No se encontró el libro en la base de datos")
                return

            titulo, autor, editorial, anio = libro

            datos_correo = {
                'nombre':         nombre_solicitante,
                'id_prestamo':    f"{valores[0]}-{valores[2]}",
                'titulo':         titulo,
                'autor':          autor,
                'editorial':      editorial,
                'anio':           anio,
                'ejemplar':       valores[2],
                'fecha_prestamo': valores[3],
                'fecha_limite':   fecha_limite
            }

            enviar_correo_ssl(correo, datos_correo)
            messagebox.showinfo("Correo enviado", f"Se envió un correo a {correo}")
            messagebox.showinfo("Éxito", "Préstamo registrado correctamente")
            ventana_prestamo.destroy()

        except Exception as e:
            messagebox.showerror("Error", f"No se pudo registrar el préstamo:\n{e}")
        finally:
            if conn:
                conn.close()

    tk.Button(ventana_prestamo, text="Registrar Préstamo", command=registrar_prestamo).pack(pady=20)