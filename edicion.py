import tkinter as tk
import pyodbc
from tkinter import messagebox

# Configuración de la conexión a SQL Server
conn_str = 'DRIVER={SQL Server};SERVER=LAPTOP-KPTQ51RI\\SQLEXPRESS;DATABASE=nussenut;Trusted_Connection=yes'

# Función para cargar usuarios
def cargar_usuarios():
    usuarios_disponibles = []
    conn = pyodbc.connect(conn_str)
    c = conn.cursor()

    # Seleccionar solo los usuarios (excluyendo admins)
    c.execute("SELECT username FROM usuarios")
    rows = c.fetchall()
    for row in rows:
        usuarios_disponibles.append(row[0])

    conn.close()
    return usuarios_disponibles

# Función para abrir la ventana de selección de usuario a editar
def abrir_ventana_edicion(root, username, admin):
    # Destruir la ventana actual si existe
    if hasattr(root, 'ventana_seleccion') and root.ventana_seleccion:
        root.ventana_seleccion.destroy()

    usuarios_disponibles = cargar_usuarios()

    if not usuarios_disponibles:
        messagebox.showwarning("Usuarios no encontrados", "No hay usuarios disponibles para editar.")
        return

    ventana_seleccion = tk.Toplevel(root)
    ventana_seleccion.title("Seleccionar Usuario")

    label_seleccion = tk.Label(ventana_seleccion, text="Seleccione el usuario a editar:")
    label_seleccion.grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)

    # Create a StringVar object to store the selected username
    selected_username_var = tk.StringVar(ventana_seleccion)
    selected_username_var.set(usuarios_disponibles[0])

    # Menú desplegable con los usuarios disponibles
    dropdown = tk.OptionMenu(ventana_seleccion, selected_username_var, *usuarios_disponibles)
    dropdown.grid(row=0, column=1, padx=5, pady=5)

    def seleccionar_usuario():
        abrir_ventana_editar(root, selected_username_var.get(), admin, selected_username_var, ventana_seleccion)

    seleccionar_button = tk.Button(ventana_seleccion, text="Seleccionar", command=seleccionar_usuario)
    seleccionar_button.grid(row=1, column=0, columnspan=2, padx=5, pady=5)

    # Guardar referencia a la ventana actual en root
    root.ventana_seleccion = ventana_seleccion

# Función para abrir la ventana de edición de un usuario
def abrir_ventana_editar(root, selected_username, admin, selected_username_var, ventana_seleccion):
    # Destruir la ventana actual si existe
    if hasattr(root, 'ventana_edicion') and root.ventana_edicion:
        root.ventana_edicion.destroy()

    ventana_edicion = tk.Toplevel(root)
    ventana_edicion.title("Editar Información")

    label_username = tk.Label(ventana_edicion, text="Nuevo Usuario:")
    label_password = tk.Label(ventana_edicion, text="Nueva Contraseña:")
    label_tipo = tk.Label(ventana_edicion, text="Tipo de cuenta:")

    entry_username = tk.Entry(ventana_edicion)
    entry_password = tk.Entry(ventana_edicion, show="*")
    tipo_var = tk.StringVar(ventana_edicion)

    conn = pyodbc.connect(conn_str)
    c = conn.cursor()

    # Determinar el rol actual del usuario seleccionado
    c.execute("SELECT username, password, rol FROM usuarios WHERE username=?", (selected_username,))
    row = c.fetchone()

    if row:
        entry_username.insert(0, row[0])
        entry_password.insert(0, row[1])
        tipo_var.set(row[2])

    conn.close()

    entry_username.grid(row=0, column=1, padx=5, pady=5)
    entry_password.grid(row=1, column=1, padx=5, pady=5)
    label_username.grid(row=0, column=0, padx=5, pady=5, sticky=tk.E)
    label_password.grid(row=1, column=0, padx=5, pady=5, sticky=tk.E)
    label_tipo.grid(row=2, column=0, padx=5, pady=5, sticky=tk.E)

    tipo_dropdown = tk.OptionMenu(ventana_edicion, tipo_var, "gestor_global", "gestor_insumos", "gestor_productos", "bajo_nivel")
    tipo_dropdown.grid(row=2, column=1, padx=5, pady=5)

    def actualizar_informacion(selected_username_var):
        new_username = entry_username.get()
        new_password = entry_password.get()
        new_tipo = tipo_var.get()

        conn = pyodbc.connect(conn_str)
        c = conn.cursor()

        # Update the username and password in the 'usuarios' table
        c.execute("UPDATE usuarios SET username=?, password=?, rol=? WHERE username=?", (new_username, new_password, new_tipo, selected_username))
        conn.commit()

        messagebox.showinfo("Información actualizada", "Usuario actualizado exitosamente.")

        conn.close()

    actualizar_button = tk.Button(ventana_edicion, text="Actualizar", command=lambda: actualizar_informacion(selected_username_var))
    actualizar_button.grid(row=3, column=0, columnspan=2, padx=5, pady=5)

    # Guardar referencia a la ventana actual en root
    root.ventana_edicion = ventana_edicion

# Función para abrir la ventana de registro
def abrir_ventana_registro(root):
    # Destruir la ventana actual si existe
    if hasattr(root, 'ventana_registro') and root.ventana_registro:
        root.ventana_registro.destroy()

    ventana_registro = tk.Toplevel(root)
    ventana_registro.title("Registrar Usuario")

    label_username = tk.Label(ventana_registro, text="Usuario:")
    label_password = tk.Label(ventana_registro, text="Contraseña:")
    label_tipo = tk.Label(ventana_registro, text="Tipo de cuenta:")

    entry_username = tk.Entry(ventana_registro)
    entry_password = tk.Entry(ventana_registro, show="*")
    tipo_var = tk.StringVar(ventana_registro)
    tipo_var.set("roles")

    label_username.grid(row=0, column=0, padx=5, pady=5, sticky=tk.E)
    label_password.grid(row=1, column=0, padx=5, pady=5, sticky=tk.E)
    label_tipo.grid(row=2, column=0, padx=5, pady=5, sticky=tk.E)
    entry_username.grid(row=0, column=1, padx=5, pady=5)
    entry_password.grid(row=1, column=1, padx=5, pady=5)

    tipo_dropdown = tk.OptionMenu(ventana_registro, tipo_var, "gestor_global", "gestor_insumos", "gestor_productos", "bajo_nivel")
    tipo_dropdown.grid(row=2, column=1, padx=5, pady=5)

    def registrar_usuario():
        new_username = entry_username.get()
        new_password = entry_password.get()
        new_tipo = tipo_var.get()

        conn = pyodbc.connect(conn_str)
        c = conn.cursor()

        c.execute("INSERT INTO usuarios (username, password, rol) VALUES (?, ?, ?)", (new_username, new_password, new_tipo))

        conn.commit()
        conn.close()

        messagebox.showinfo("Información", "Usuario registrado correctamente")

        # Destruir la ventana actual de registro
        ventana_registro.destroy()

    registrar_button = tk.Button(ventana_registro, text="Registrar", command=registrar_usuario)
    registrar_button.grid(row=3, column=0, columnspan=2, padx=5, pady=5)

    # Guardar referencia a la ventana actual en root
    root.ventana_registro = ventana_registro

# Función para abrir la ventana de eliminación de usuarios
def abrir_ventana_eliminar(root):
    # Destruir la ventana actual si existe
    if hasattr(root, 'ventana_eliminar') and root.ventana_eliminar:
        root.ventana_eliminar.destroy()

    usuarios_disponibles = cargar_usuarios()

    if not usuarios_disponibles:
        messagebox.showwarning("Usuarios no encontrados", "No hay usuarios disponibles para eliminar.")
        return

    ventana_eliminar = tk.Toplevel(root)
    ventana_eliminar.title("Eliminar Usuario")

    label_seleccion = tk.Label(ventana_eliminar, text="Seleccione el usuario a eliminar:")
    label_seleccion.grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)

    # Variable para almacenar la selección del usuario
    selected_username = tk.StringVar(ventana_eliminar)
    selected_username.set(usuarios_disponibles[0])  # Valor por defecto

    # Menú desplegable con los usuarios disponibles
    dropdown = tk.OptionMenu(ventana_eliminar, selected_username, *usuarios_disponibles)
    dropdown.grid(row=0, column=1, padx=5, pady=5)

    # Botón para confirmar la eliminación del usuario
    def eliminar_usuario():
        respuesta = messagebox.askyesno("Eliminar Usuario", "¿Está seguro de que desea eliminar este usuario?")
        if respuesta:
            conn = pyodbc.connect(conn_str)
            c = conn.cursor()

            c.execute("DELETE FROM usuarios WHERE username=?", (selected_username.get(),))

            conn.commit()
            conn.close()

            messagebox.showinfo("Información", "Usuario eliminado correctamente")

            # Destruir la ventana actual de eliminación
            ventana_eliminar.destroy()

    eliminar_button = tk.Button(ventana_eliminar, text="Eliminar Usuario", command=eliminar_usuario, fg="red")
    eliminar_button.grid(row=1, column=0, columnspan=2, padx=5, pady=5)

    # Guardar referencia a la ventana actual en root
    root.ventana_eliminar = ventana_eliminar
