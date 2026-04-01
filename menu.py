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
