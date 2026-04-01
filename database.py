import pyodbc
from tkinter import messagebox
import tkinter as tk
from compra import abrir_ventana_compra
from g_insumos import abrir_ventana_inventario_insumos, abrir_ventana_ver_insumos
from menu import desplegar_menu, abrir_ventana_edicion
from edicion import abrir_ventana_edicion, abrir_ventana_registro, abrir_ventana_eliminar
from g_productos import abrir_ventana_inventario_producto, abrir_ventana_ver_productos
from edicion_perfil import abrir_ventana_perfil
from tkinter import ttk
from tkinter import simpledialog
from productos_db import obtener_productos_con_menos_stock, actualizar_cantidad_producto
from utils import cargar_productos_con_menos_stock
from historial_compras import abrir_ventana_historial_compras




# Configuración de la conexión a SQL Server
conn_str = 'DRIVER={SQL Server};SERVER=LAPTOP-KPTQ51RI\\SQLEXPRESS;DATABASE=nussenut;Trusted_Connection=yes'

import pyodbc



def crear_base_de_datos():
    conn = pyodbc.connect(conn_str)
    c = conn.cursor()

    def create_table_if_not_exists(table_name, create_query):
        c.execute(f"IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='{table_name}' AND xtype='U') CREATE TABLE {table_name} {create_query}")

    # Crear tabla para administradores
    create_table_if_not_exists('admins', '''(
        id INT PRIMARY KEY IDENTITY,
        username NVARCHAR(50) UNIQUE,
        password NVARCHAR(50),
        foto_admin VARBINARY(MAX),
        patron_admin NVARCHAR(50)
    )''')

    # Crear tabla para usuarios
    create_table_if_not_exists('usuarios', '''(
        id INT PRIMARY KEY IDENTITY,
        username NVARCHAR(50) UNIQUE,
        password NVARCHAR(50),
        rol NVARCHAR(50),
        foto_usuario VARBINARY(MAX),
        patron_usuario NVARCHAR(50)
    )''')

    # Insertar administradores predefinidos si no existen
    


    # Crear tabla para productos
    create_table_if_not_exists('productos', '''(
        id INT PRIMARY KEY IDENTITY,
        nombre NVARCHAR(50),
        descripcion NVARCHAR(255),
        precio FLOAT,
        cantidad INT,
        categoria NVARCHAR(50),
        empaque NVARCHAR(50)
    )''')

    # Crear tabla para insumos
    create_table_if_not_exists('insumos', '''(
         id INT PRIMARY KEY IDENTITY,
         nombre NVARCHAR(50),
         calificacion INT,
         precio FLOAT,
         cantidad INT,
         categoria NVARCHAR(50)
    )''')

    # Crear tabla compras
    create_table_if_not_exists('compras', '''(
        id INT PRIMARY KEY IDENTITY,
        cliente NVARCHAR(50),
        fecha_compra NVARCHAR(50),
        producto NVARCHAR(50),
        cantidad INT,
        precio FLOAT,
        total FLOAT
    )''')

    # Crear la tabla de descuentos
    create_table_if_not_exists('descuentos', '''(
        id INT PRIMARY KEY IDENTITY,
        compra_id INT,
        descuento FLOAT,
        FOREIGN KEY (compra_id) REFERENCES compras (id)
    )''')

    # Crear la tabla de historial de compras
    create_table_if_not_exists('historial_compras', '''(
        id INT PRIMARY KEY IDENTITY,
        cliente NVARCHAR(50),
        fecha_compra NVARCHAR(50),
        producto NVARCHAR(50),
        cantidad INT,
        precio FLOAT,
        descuento FLOAT,
        total FLOAT
    )''')

    # Insertar administradores predefinidos si no existen
    c.execute("SELECT COUNT(*) FROM admins")
    num_admins = c.fetchone()[0]

    # Insertar administradores predefinidos solo si la tabla está vacía
    if num_admins == 0:
        c.execute("INSERT INTO admins (username, password) VALUES (?, ?)", ('admin1', '123'))
        c.execute("INSERT INTO admins (username, password) VALUES (?, ?)", ('admin2', '321'))

    conn.commit()
    conn.close()


import pyodbc


def iniciar_sesion(username, password, root, login_app):
    conn = pyodbc.connect(conn_str)
    c = conn.cursor()

    # Verificar si las credenciales corresponden a un administrador
    c.execute("SELECT * FROM admins WHERE username=? AND password=?", (username, password))
    admin = c.fetchone()
    if admin:
        conn.close()
        return 'admin'  # Devolver el rol como cadena

    # Verificar si las credenciales corresponden a un gestor de insumos
    c.execute("SELECT * FROM usuarios WHERE username=? AND password=? AND rol=?", (username, password, 'gestor_insumos'))
    gestor_insumos = c.fetchone()
    if gestor_insumos:
        conn.close()
        return 'gestor_insumos'  # Devolver el rol como cadena

    # Verificar si las credenciales corresponden a un gestor de productos
    c.execute("SELECT * FROM usuarios WHERE username=? AND password=? AND rol=?", (username, password, 'gestor_productos'))
    gestor_productos = c.fetchone()
    if gestor_productos:
        conn.close()
        return 'gestor_productos'  # Devolver el rol como cadena

    # Verificar si las credenciales corresponden a un usuario registrado
    c.execute("SELECT * FROM usuarios WHERE username=? AND password=?", (username, password))
    usuario = c.fetchone()
    if usuario:
        rol = usuario[3]  # Asumiendo que el rol está en la cuarta columna
        conn.close()
        return rol if rol else 'usuario'  # Devolver el rol como cadena, o 'usuario' si rol es None o vacío

    # Si no se encontró ningún usuario con esas credenciales
    conn.close()
    return None  # Devolver None si las credenciales son incorrectas

def iniciar_sesion_con_pin(username, pin, root, login_app):
    conn = pyodbc.connect(conn_str)
    c = conn.cursor()

    c.execute("SELECT rol FROM usuarios WHERE username=? AND patron_usuario=?", (username, pin))
    result = c.fetchone()
    if not result:
        c.execute("SELECT 'admin' FROM admins WHERE username=? AND patron_admin=?", (username, pin))
        result = c.fetchone()
    conn.close()

    if result:
        return result[0]
    else:
        # Verificar si el usuario tiene un PIN configurado
        conn = pyodbc.connect(conn_str)
        c = conn.cursor()
        c.execute("SELECT 1 FROM usuarios WHERE username=? AND patron_usuario IS NOT NULL", (username,))
        user_has_pin = c.fetchone()
        if not user_has_pin:
            c.execute("SELECT 1 FROM admins WHERE username=? AND patron_admin IS NOT NULL", (username,))
            user_has_pin = c.fetchone()
        conn.close()

        if not user_has_pin:
            messagebox.showwarning("Advertencia", "No tienes un PIN configurado. Por favor, configura un PIN en tu perfil. El PIN debe tener 4 dígitos.")

        return None

def registrar_usuario(username, password):
    conn = pyodbc.connect(conn_str)
    c = conn.cursor()

    # Verificar si se ha alcanzado el límite de usuarios registrados
    c.execute("SELECT COUNT(*) FROM usuarios")
    num_usuarios_registrados = c.fetchone()[0]
    if num_usuarios_registrados >= 2:
        messagebox.showerror("Error", "Ya se han registrado los dos usuarios permitidos.")
        conn.close()
        return

    # Verificar si el usuario ya existe
    c.execute("SELECT * FROM usuarios WHERE username=?", (username,))
    existing_user = c.fetchone()
    if existing_user:
        messagebox.showerror("Error", "El usuario ya existe.")
    else:
        # Insertar el nuevo usuario con la contraseña en texto plano
        c.execute("INSERT INTO usuarios (username, password) VALUES (?, ?)", (username, password))
        conn.commit()
        messagebox.showinfo("Registro exitoso", "Usuario registrado exitosamente.")

    conn.close()

def actualizar_informacion_usuario(old_username, new_username, new_password, admin=False):
    conn = pyodbc.connect(conn_str)
    c = conn.cursor()

    if admin:
        # Eliminar el admin antiguo
        c.execute("DELETE FROM admins WHERE username=?", (old_username,))
        # Insertar el nuevo admin con la contraseña en texto plano
        c.execute("INSERT INTO admins (username, password) VALUES (?, ?)", (new_username, new_password))
    else:
        # Eliminar el usuario antiguo
        c.execute("DELETE FROM usuarios WHERE username=?", (old_username,))
        # Insertar el nuevo usuario con la contraseña en texto plano
        c.execute("INSERT INTO usuarios (username, password) VALUES (?, ?)", (new_username, new_password))

    conn.commit()
    messagebox.showinfo("Información actualizada", "Información actualizada exitosamente.")
    conn.close()

def obtener_usuarios_admins():
    conn = pyodbc.connect(conn_str)
    c = conn.cursor()
    c.execute('SELECT username, foto_admin FROM admins')
    admins = c.fetchall()

    c.execute('SELECT username, foto_usuario FROM usuarios')
    usuarios = c.fetchall()

    conn.close()

    return admins + usuarios




import tkinter as tk
from tkinter import ttk, simpledialog
from edicion import abrir_ventana_edicion, abrir_ventana_registro, abrir_ventana_eliminar
from g_productos import abrir_ventana_inventario_producto, abrir_ventana_ver_productos
from g_insumos import abrir_ventana_ver_insumos, abrir_ventana_inventario_insumos
from edicion_perfil import abrir_ventana_perfil
from productos_db import obtener_productos_con_menos_stock, actualizar_cantidad_producto
from compra import abrir_ventana_compra
from utils import cargar_productos_con_menos_stock
from historial_compras import abrir_ventana_historial_compras

def desplegar_menu(root, rol, username, login_app):
    # Crear y configurar la ventana del menú
    menu_window = tk.Toplevel(root)
    menu_window.title("Sistema de Gestión")

    # Configurar el tamaño y posición
    window_width = 800
    window_height = 600  # Aumentado para dar más espacio vertical
    screen_width = menu_window.winfo_screenwidth()
    screen_height = menu_window.winfo_screenheight()
    x = (screen_width - window_width) // 2
    y = (screen_height - window_height) // 2
    menu_window.geometry(f'{window_width}x{window_height}+{x}+{y}')
    menu_window.resizable(False, False)

    # Configurar estilos
    style = ttk.Style()
    style.configure("MenuBar.TFrame", background="#f0f0f0")
    style.configure("StatusBar.TFrame", background="#e0e0e0")
    style.configure("MenuButton.TButton",
                   font=("Helvetica", 11),
                   padding=10,
                   width=20)
    style.configure("MenuLabel.TLabel",
                   font=("Helvetica", 12),
                   background="#f0f0f0",
                   padding=5)

    # Frame principal
    main_frame = ttk.Frame(menu_window, style="MenuBar.TFrame")
    main_frame.pack(fill=tk.BOTH, expand=True)

    # Frame para el título
    title_frame = ttk.Frame(main_frame, style="MenuBar.TFrame")
    title_frame.pack(fill=tk.X, pady=(20, 30))

    # Título/Bienvenida
    welcome_label = ttk.Label(title_frame,
                             text=f"Bienvenido, {username}",
                             font=("Helvetica", 16, "bold"),
                             background="#f0f0f0")
    welcome_label.pack()

    # Frame para los botones
    button_frame = ttk.Frame(main_frame, style="MenuBar.TFrame")
    button_frame.pack(expand=True, side=tk.RIGHT, fill=tk.BOTH)

    # Frame para el Treeview (solo para roles específicos)
    if rol in ['admin', 'gestor_productos', 'gestor_global']:
        treeview_frame = ttk.Frame(main_frame, style="MenuBar.TFrame")
        treeview_frame.pack(expand=True, side=tk.LEFT, fill=tk.BOTH, padx=10, pady=10)

        # Crear el Treeview
        treeview = ttk.Treeview(treeview_frame, columns=("Nombre", "Cantidad"), show="headings")
        treeview.heading("Nombre", text="Nombre del Producto")
        treeview.heading("Cantidad", text="Cantidad")
        treeview.column("Nombre", width=200)
        treeview.column("Cantidad", width=100)
        treeview.pack(fill=tk.BOTH, expand=True)

        # Cargar productos con menos stock
        cargar_productos_con_menos_stock(treeview)

        # Función para modificar la cantidad
        def modificar_cantidad(event):
            if treeview.selection():
                item = treeview.selection()[0]
                nombre = treeview.item(item, "values")[0]
                cantidad_actual = treeview.item(item, "values")[1]
                nueva_cantidad = simpledialog.askinteger("Modificar Cantidad", f"Cantidad actual: {cantidad_actual}\nIngrese la nueva cantidad:", initialvalue=cantidad_actual)
                if nueva_cantidad is not None:
                    actualizar_cantidad_producto(nombre, nueva_cantidad)
                    treeview.item(item, values=(nombre, nueva_cantidad))

        treeview.bind("<Double-1>", modificar_cantidad)
        # Botón de actualización manual
        actualizar_button = ttk.Button(treeview_frame, text="Actualizar", command=lambda: actualizar_treeview(treeview))
        actualizar_button.pack(pady=5)

    def create_button(parent, text, command):
        btn = ttk.Button(parent, text=text, command=command, style="MenuButton.TButton")
        btn.pack(pady=5)
        return btn

    # Configurar botones según el rol
    if rol == 'admin':
        create_button(button_frame, "Mi Perfil", lambda: abrir_ventana_perfil(root, username, rol))
        create_button(button_frame, "Gestionar Insumos", lambda: abrir_ventana_inventario_insumos(root))
        create_button(button_frame, "Gestionar Productos", lambda: abrir_ventana_inventario_producto(root))
        create_button(button_frame, "Ingresar Compra", lambda: abrir_ventana_compra(root))
        create_button(button_frame, "Administrar Usuarios", lambda: abrir_ventana_edicion(root, username, admin=True))
        create_button(button_frame, "Registrar Usuario", lambda: abrir_ventana_registro(root))
        create_button(button_frame, "Eliminar Usuario", lambda: abrir_ventana_eliminar(root))
        create_button(button_frame, "Historial de Compras", lambda: abrir_ventana_historial_compras(root))

    elif rol == 'gestor_insumos':
        create_button(button_frame, "Mi Perfil", lambda: abrir_ventana_perfil(root, username, rol))
        create_button(button_frame, "Gestionar Insumos", lambda: abrir_ventana_inventario_insumos(root))
        create_button(button_frame, "Ingresar Compra", lambda: abrir_ventana_compra(root))
        create_button(button_frame, "Historial de Compras", lambda: abrir_ventana_historial_compras(root))

    elif rol == 'gestor_productos':
        create_button(button_frame, "Mi Perfil", lambda: abrir_ventana_perfil(root, username, rol))
        create_button(button_frame, "Gestionar Productos", lambda: abrir_ventana_inventario_producto(root))
        create_button(button_frame, "Ingresar Compra", lambda: abrir_ventana_compra(root))
        create_button(button_frame, "Historial de Compras", lambda: abrir_ventana_historial_compras(root))

    elif rol == 'gestor_global':
        create_button(button_frame, "Mi Perfil", lambda: abrir_ventana_perfil(root, username, rol))
        create_button(button_frame, "Gestionar Insumos", lambda: abrir_ventana_inventario_insumos(root))
        create_button(button_frame, "Gestionar Productos", lambda: abrir_ventana_inventario_producto(root))
        create_button(button_frame, "Ingresar Compra", lambda: abrir_ventana_compra(root))
        create_button(button_frame, "Historial de Compras", lambda: abrir_ventana_historial_compras(root))

    else:  # usuario normal
        create_button(button_frame, "Mi Perfil", lambda: abrir_ventana_perfil(root, username, rol))
        create_button(button_frame, "Ver Insumos", lambda: abrir_ventana_ver_insumos(root))
        create_button(button_frame, "Ver Productos", lambda: abrir_ventana_ver_productos(root))
        create_button(button_frame, "Ingresar Compra", lambda: abrir_ventana_compra(root))
        create_button(button_frame, "Historial de Compras", lambda: abrir_ventana_historial_compras(root))

    # Botón de cerrar sesión
    logout_button = ttk.Button(button_frame,
                              text="Cerrar Sesión",
                              command=lambda: cerrar_sesion(root, menu_window, login_app),
                              style="MenuButton.TButton")
    logout_button.pack(pady=(20, 5))

    # Barra de estado
    status_frame = ttk.Frame(menu_window, style="StatusBar.TFrame")
    status_frame.pack(side=tk.BOTTOM, fill=tk.X)
    status_label = ttk.Label(status_frame,
                            text=f"Rol: {rol.capitalize()}",
                            style="MenuLabel.TLabel")
    status_label.pack(side=tk.LEFT, padx=10, pady=5)

    return menu_window

def cerrar_sesion(root, menu_window, login_app):
    menu_window.destroy()
    root.deiconify()  # Mostrar la ventana de inicio de sesión nuevamente
    login_app.show_profiles()  # Recargar los perfiles de usuario

def cargar_productos_con_menos_stock(treeview):
    productos = obtener_productos_con_menos_stock()
    for producto in productos:
        nombre, cantidad = producto
        # Limpiar los valores de nombre y cantidad
        nombre = nombre.strip()
        cantidad = int(cantidad)
        treeview.insert("", "end", values=(nombre, cantidad))

def actualizar_treeview(treeview):
    # Limpiar el Treeview
    for item in treeview.get_children():
        treeview.delete(item)
    # Cargar productos con menos stock
    cargar_productos_con_menos_stock(treeview)




def contar_usuarios_registrados():
    conn = pyodbc.connect(conn_str)
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM usuarios")
    num_usuarios_registrados = c.fetchone()[0]
    conn.close()
    return num_usuarios_registrados

