import sqlite3
import os
import csv
from datetime import datetime

# =========================
# BASE DE DATOS
# =========================
class Database:
    def __init__(self):
        self.conn = sqlite3.connect("sentiment.db")
        self.cursor = self.conn.cursor()
        self.create_tables()

    def create_tables(self):
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            password TEXT
        )
        """)

        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS resenas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            texto TEXT,
            sentimiento TEXT
        )
        """)
        self.conn.commit()

    def ejecutar(self, query, params=()):
        self.cursor.execute(query, params)
        self.conn.commit()

    def consultar(self, query, params=()):
        self.cursor.execute(query, params)
        return self.cursor.fetchall()


# =========================
# USUARIO (POO)
# =========================
class Usuario:
    def __init__(self, username, password):
        self.__username = username
        self.__password = password

    def get_username(self):
        return self.__username

    def get_password(self):
        return self.__password


class Administrador(Usuario):
    def __init__(self, username, password):
        super().__init__(username, password)


# =========================
# IA (ANÁLISIS DE SENTIMIENTO SIMPLE)
# =========================
class SentimentAnalyzer:
    def __init__(self):
        self.positivas = ["bueno", "excelente", "perfecto", "feliz", "recomendado"]
        self.negativas = ["malo", "terrible", "horrible", "defectuoso", "odio"]

    def analizar(self, texto):
        texto = texto.lower()

        score = 0
        for palabra in self.positivas:
            if palabra in texto:
                score += 1

        for palabra in self.negativas:
            if palabra in texto:
                score -= 1

        return "Positivo" if score >= 0 else "Negativo"


# =========================
# LOGS (SISTEMA OPERATIVO)
# =========================
def guardar_log(mensaje):
    with open("log.txt", "a") as f:
        f.write(f"{datetime.now()} - {mensaje}\n")


# =========================
# REPORTES
# =========================
def generar_reporte(db):
    datos = db.consultar("SELECT * FROM resenas")

    with open("reporte.csv", "w", newline="") as archivo:
        writer = csv.writer(archivo)
        writer.writerow(["ID", "Texto", "Sentimiento"])

        for fila in datos:
            writer.writerow(fila)

    print("Reporte generado correctamente.")


# =========================
# SISTEMA PRINCIPAL
# =========================
def menu():
    db = Database()
    analyzer = SentimentAnalyzer()

    while True:
        print("\n--- SENTIMENT IQ ---")
        print("1. Registrar reseña")
        print("2. Ver reseñas")
        print("3. Eliminar reseña")
        print("4. Generar reporte")
        print("5. Salir")

        opcion = input("Seleccione una opción: ")

        if opcion == "1":
            texto = input("Ingrese la reseña: ")
            sentimiento = analyzer.analizar(texto)

            db.ejecutar(
                "INSERT INTO resenas (texto, sentimiento) VALUES (?, ?)",
                (texto, sentimiento)
            )

            guardar_log("Se registró una reseña")
            print(f"Clasificación: {sentimiento}")

        elif opcion == "2":
            datos = db.consultar("SELECT * FROM resenas")
            for d in datos:
                print(d)

        elif opcion == "3":
            id_resena = input("ID a eliminar: ")
            db.ejecutar("DELETE FROM resenas WHERE id=?", (id_resena,))
            guardar_log("Se eliminó una reseña")

        elif opcion == "4":
            generar_reporte(db)

        elif opcion == "5":
            print("Saliendo...")
            break

        else:
            print("Opción inválida")


if __name__ == "__main__":
    menu()