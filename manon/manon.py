import customtkinter as ctk
from tkinter import messagebox, ttk
import mysql.connector
import serial
import threading
import datetime
import time

def insertarRegistro(nombre, apellidos, edad, telefono, estatura, genero):
    try:
        conexion = mysql.connector.connect(
            host="localhost",
            user="root",
            password="mardecartorlo44",
            database="armtech",
            port=3306
        )
        cursor = conexion.cursor()
        stringQuery = "INSERT INTO usuario (nombre, apellidos, edad, telefono, estatura, sexo) VALUES (%s, %s, %s, %s, %s, %s)"
        valores = (nombre, apellidos, edad, telefono, estatura, genero)
        cursor.execute(stringQuery, valores)
        conexion.commit()
        cursor.close()
        conexion.close()
        messagebox.showinfo("Insercion correcta", "Datos guardados con exito.")
    except mysql.connector.Error as err:
        messagebox.showerror("Error en la conexion", f"Error al insertar datos: {err}")

def obtener_registros(filtro=None):
    try:
        conexion = mysql.connector.connect(
            host="localhost",
            user="root",
            password="mardecartorlo44",
            database="armtech",
            port=3306
        )
        cursor = conexion.cursor()
        if filtro:
            query = """
            SELECT id, nombre, apellidos, edad, telefono, estatura, sexo
            FROM usuario
            WHERE nombre LIKE %s OR apellidos LIKE %s OR edad LIKE %s
            OR telefono LIKE %s OR estatura LIKE %s OR sexo LIKE %s
            """
            like = f"%{filtro}%"
            cursor.execute(query, (like, like, like, like, like, like))
        else:
            cursor.execute("SELECT id, nombre, apellidos, edad, telefono, estatura, sexo FROM usuario")
        datos = cursor.fetchall()
        conexion.close()
        return datos
    except mysql.connector.Error as err:
        messagebox.showerror("Error", f"No se pudieron obtener los datos: {err}")
        return []

def registrar_evento(dedo, accion):
    try:
        conexion = mysql.connector.connect(
            host="localhost",
            user="root",
            password="mardecartorlo44",
            database="armtech",
            port=3306
        )
        cursor = conexion.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS movimientos (
                id INT AUTO_INCREMENT PRIMARY KEY,
                dedo VARCHAR(20),
                accion VARCHAR(20),
                fecha DATE,
                hora TIME
            )
        """)
        fecha = datetime.date.today()
        hora = datetime.datetime.now().strftime("%H:%M:%S")
        cursor.execute(
            "INSERT INTO movimientos (dedo, accion, fecha, hora) VALUES (%s, %s, %s, %s)",
            (dedo, accion, fecha, hora)
        )
        conexion.commit()
        conexion.close()
    except mysql.connector.Error as err:
        print(f"[Error MySQL] {err}")

def obtener_movimientos():
    try:
        conexion = mysql.connector.connect(
            host="localhost",
            user="root",
            password="mardecartorlo44",
            database="armtech",
            port=3306
        )
        cursor = conexion.cursor()
        cursor.execute("SELECT dedo, accion, fecha, hora FROM movimientos ORDER BY id DESC")
        datos = cursor.fetchall()
        conexion.close()
        return datos
    except mysql.connector.Error as err:
        messagebox.showerror("Error", f"No se pudieron obtener los movimientos: {err}")
        return []

def leer_arduino():
    try:
        arduino = serial.Serial('COM3', 9600, timeout=1)
        time.sleep(2)
        print("Conectado a Arduino correctamente.")
        while True:
            if arduino.in_waiting > 0:
                linea = arduino.readline().decode('utf-8').strip()
                if linea:
                    print("[Arduino] ->", linea)
                    partes = linea.split()
                    if len(partes) >= 2:
                        dedo = partes[0]
                        accion = partes[1]
                        registrar_evento(dedo, accion)
    except serial.SerialException as e:
        print(f"[Error Serial] {e}")

root = ctk.CTk()
root.geometry("950x600")
root.title("Registro inicial")

frame_colour = "#DBDBDB"

pages_option_frame = ctk.CTkFrame(master=root, width=150, border_width=1, border_color='black', fg_color="#E0E0E0")
pages_option_frame.pack(side='left', fill='y', pady=15, padx=5)

main_frame = ctk.CTkFrame(master=root, fg_color="transparent")
main_frame.pack(side='left', fill='both', expand=True, pady=5, padx=5)

def indicate(indicator, page):
    for ind in [
        login_page_option_indicator,
        register_page_option_indicator,
        movements_page_option_indicator
    ]:
        ind.configure(fg_color=frame_colour)
    indicator.configure(fg_color='#158aff')
    for child in main_frame.winfo_children():
        child.destroy()
    page()

login_page_option_indicator = ctk.CTkLabel(master=pages_option_frame, text='', width=5, height=40, fg_color='#158aff')
login_page_option_indicator.place(x=3, y=50)
ctk.CTkButton(master=pages_option_frame, text='Usuario', text_color='black',
              font=('Bold', 18), width=80, hover=False, fg_color=frame_colour,
              command=lambda: indicate(login_page_option_indicator, login_page)).place(x=20, y=56)

register_page_option_indicator = ctk.CTkLabel(master=pages_option_frame, text='', width=5, height=40, fg_color=frame_colour)
register_page_option_indicator.place(x=3, y=120)
ctk.CTkButton(master=pages_option_frame, text='Consulta', text_color='black',
              font=('Bold', 18), width=80, hover=False, fg_color=frame_colour,
              command=lambda: indicate(register_page_option_indicator, register_page)).place(x=20, y=126)

movements_page_option_indicator = ctk.CTkLabel(master=pages_option_frame, text='', width=5, height=40, fg_color=frame_colour)
movements_page_option_indicator.place(x=3, y=190)
ctk.CTkButton(master=pages_option_frame, text='Movimientos', text_color='black',
              font=('Bold', 18), width=80, hover=False, fg_color=frame_colour,
              command=lambda: indicate(movements_page_option_indicator, movements_page)).place(x=20, y=196)

def login_page():
    lbTitleTech = ctk.CTkLabel(master=main_frame, text="ArmTechX", font=("Bold", 40), text_color="black")
    lbTitleTech.pack(pady=20)
    campos = {"Nombre": None, "Apellidos": None, "Edad": None, "Telefono": None, "Estatura": None}
    for campo in campos:
        ctk.CTkLabel(master=main_frame, text=f"{campo}:", font=("Bold", 18), text_color="black").pack()
        campos[campo] = ctk.CTkEntry(master=main_frame, width=250)
        campos[campo].pack(pady=3)
    ctk.CTkLabel(master=main_frame, text="Sexo:", font=("Bold", 18), text_color="black").pack(pady=5)
    genero_var = ctk.StringVar(value="Masculino")
    genero_frame = ctk.CTkFrame(master=main_frame, fg_color="transparent")
    genero_frame.pack(pady=5)
    ctk.CTkRadioButton(genero_frame, text="Masculino", variable=genero_var, value="Masculino").pack(side="left", padx=10)
    ctk.CTkRadioButton(genero_frame, text="Femenino", variable=genero_var, value="Femenino").pack(side="left", padx=10)
    ctk.CTkRadioButton(genero_frame, text="Otro", variable=genero_var, value="Otro").pack(side="left", padx=10)
    def guardar():
        valores = [campos[c].get() for c in campos]
        genero = genero_var.get()
        if any(v == "" for v in valores):
            messagebox.showwarning("Campos vacios", "Por favor completa todos los campos.")
            return
        insertarRegistro(*valores, genero)
    ctk.CTkButton(master=main_frame, text="Guardar datos", font=("Bold", 18),
                  fg_color="#158aff", hover_color="#0f6cd6", command=guardar).pack(pady=20)

def register_page():
    ctk.CTkLabel(master=main_frame, text="Consulta de datos", font=("Bold", 22), text_color="black").pack(pady=10)
    search_frame = ctk.CTkFrame(master=main_frame, fg_color="transparent")
    search_frame.pack(pady=5)
    search_entry = ctk.CTkEntry(master=search_frame, placeholder_text="Buscar por cualquier campo...", width=300)
    search_entry.pack(side="left", padx=5)
    def buscar():
        filtro = search_entry.get().strip()
        limpiar_tabla()
        datos = obtener_registros(filtro)
        for fila in datos:
            tree.insert("", "end", values=fila)
    ctk.CTkButton(search_frame, text="Buscar", font=("Bold", 16),
                  fg_color="#00cc66", hover_color="#00994d", command=buscar).pack(side="left", padx=5)
    tree_frame = ctk.CTkFrame(master=main_frame)
    tree_frame.pack(fill='both', expand=True, padx=20, pady=10)
    columnas = ("id","Nombre", "Apellidos", "Edad", "Telefono", "Estatura", "Genero")
    tree = ttk.Treeview(tree_frame, columns=columnas, show="headings", height=15)
    tree.pack(fill='both', expand=True)
    for col in columnas:
        tree.heading(col, text=col)
        tree.column(col, anchor='center', width=120)
    scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
    tree.configure(yscroll=scrollbar.set)
    scrollbar.pack(side="right", fill="y")
    def limpiar_tabla():
        for fila in tree.get_children():
            tree.delete(fila)
    def actualizar_tabla():
        limpiar_tabla()
        datos = obtener_registros()
        for fila in datos:
            tree.insert("", "end", values=fila)
    botones_frame = ctk.CTkFrame(master=main_frame, fg_color="transparent")
    botones_frame.pack(pady=10)
    ctk.CTkButton(botones_frame, text="Actualizar tabla", font=("Bold", 16),
                  fg_color="#158aff", hover_color="#0f6cd6", command=actualizar_tabla).pack(side="left", padx=10)
    ctk.CTkButton(botones_frame, text="Limpiar tabla", font=("Bold", 16),
                  fg_color="#ff4d4d", hover_color="#cc0000", command=limpiar_tabla).pack(side="left", padx=10)
    ctk.CTkButton(botones_frame, text="Buscar todo", font=("Bold", 16),
                  fg_color="#00cc66", hover_color="#00994d", command=actualizar_tabla).pack(side="left", padx=10)
    actualizar_tabla()

def movements_page():
    ctk.CTkLabel(master=main_frame, text="Registro de movimientos del Arduino", font=("Bold", 22), text_color="black").pack(pady=10)
    tree_frame = ctk.CTkFrame(master=main_frame)
    tree_frame.pack(fill='both', expand=True, padx=20, pady=10)
    columnas = ("Dedo", "Accion", "Fecha", "Hora")
    tree = ttk.Treeview(tree_frame, columns=columnas, show="headings", height=15)
    tree.pack(fill='both', expand=True)
    for col in columnas:
        tree.heading(col, text=col)
        tree.column(col, anchor='center', width=150)
    scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
    tree.configure(yscroll=scrollbar.set)
    scrollbar.pack(side="right", fill="y")
    def actualizar_tabla():
        for fila in tree.get_children():
            tree.delete(fila)
        datos = obtener_movimientos()
        for fila in datos:
            tree.insert("", "end", values=fila)
    botones_frame = ctk.CTkFrame(master=main_frame, fg_color="transparent")
    botones_frame.pack(pady=10)
    ctk.CTkButton(botones_frame, text="Actualizar", font=("Bold", 16),
                  fg_color="#158aff", hover_color="#0f6cd6", command=actualizar_tabla).pack(side="left", padx=10)
    actualizar_tabla()

threading.Thread(target=leer_arduino, daemon=True).start()

login_page()
root.mainloop()
