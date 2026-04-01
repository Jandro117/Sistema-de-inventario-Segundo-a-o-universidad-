import tkinter as tk
from tkinter import messagebox, ttk
import pyodbc
from utils import cargar_productos_con_menos_stock  # Importar la función desde utils.py

seleccionados = {}

def abrir_ventana_inventario_producto(root):
    ventana_inventario = tk.Toplevel(root)
    ventana_inventario.title("Inventario de Productos")

    # --- Main Frame ---
    main_frame = tk.Frame(ventana_inventario, padx=10, pady=10)
    main_frame.pack(padx=10, pady=10)

    # --- Entry Fields Frame ---
    entry_frame = tk.LabelFrame(main_frame, text="Datos del Producto", padx=10, pady=10)
    entry_frame.grid(row=0, column=0, padx=10, pady=10, sticky=tk.W)

    # --- Entry Fields ---
    label_nombre = tk.Label(entry_frame, text="Nombre:")
    entry_nombre = tk.Entry(entry_frame)
    label_descripcion = tk.Label(entry_frame, text="Descripción:")
    entry_descripcion = tk.Entry(entry_frame)
    label_cantidad = tk.Label(entry_frame, text="Cantidad:")
    entry_cantidad = tk.Entry(entry_frame)
    label_precio = tk.Label(entry_frame, text="Precio:")
    entry_precio = tk.Entry(entry_frame)
    label_categoria = tk.Label(entry_frame, text="Categoría:")
    categoria_var = tk.StringVar(entry_frame)
    categoria_var.set("frutos secos")
    option_categoria = tk.OptionMenu(entry_frame, categoria_var, "frutos secos", "alfajores")

    label_empaque = tk.Label(entry_frame, text="Empaque:")
    empaque_var = tk.StringVar(entry_frame)
    empaque_var.set("bolsas de 80 gr")
    option_empaque = tk.OptionMenu(entry_frame, empaque_var, "bolsas de 80 gr", "bolsas de 50 gr", "Unidades", "cajas de 3", "cajas de 6", "cajas de 12")

    # --- Place Entry Widgets ---
    label_nombre.grid(row=0, column=0, padx=5, pady=5, sticky=tk.E)
    entry_nombre.grid(row=0, column=1, padx=5, pady=5)
    label_descripcion.grid(row=1, column=0, padx=5, pady=5, sticky=tk.E)
    entry_descripcion.grid(row=1, column=1, padx=5, pady=5)
    label_cantidad.grid(row=2, column=0, padx=5, pady=5, sticky=tk.E)
    entry_cantidad.grid(row=2, column=1, padx=5, pady=5)
    label_precio.grid(row=3, column=0, padx=5, pady=5, sticky=tk.E)
    entry_precio.grid(row=3, column=1, padx=5, pady=5)
    label_categoria.grid(row=4, column=0, padx=5, pady=5, sticky=tk.E)
    option_categoria.grid(row=4, column=1, padx=5, pady=5)
    label_empaque.grid(row=5, column=0, padx=5, pady=5, sticky=tk.E)
    option_empaque.grid(row=5, column=1, padx=5, pady=5)

    # --- Treeview & Scrollbar Frame ---
    treeview_frame = tk.LabelFrame(main_frame, text="Lista de Productos", padx=10, pady=10)
    treeview_frame.grid(row=1, column=0, padx=10, pady=10, sticky=tk.W)

    treeview = ttk.Treeview(treeview_frame, columns=("ID", "Nombre", "Cantidad", "Precio", "Categoría", "Empaque"), show='headings')
    treeview.heading("ID", text="ID")
    treeview.heading("Nombre", text="Nombre")
    treeview.heading("Cantidad", text="Cantidad")
    treeview.heading("Precio", text="Precio")
    treeview.heading("Categoría", text="Categoría")
    treeview.heading("Empaque", text="Empaque")

    treeview.column("ID", width=50)
    treeview.column("Nombre", width=150)
    treeview.column("Cantidad", width=80)
    treeview.column("Precio", width=80)
    treeview.column("Categoría", width=100)
    treeview.column("Empaque", width=100)

    scrollbar = ttk.Scrollbar(treeview_frame, orient="vertical", command=treeview.yview)
    treeview.configure(yscrollcommand=scrollbar.set)

    treeview.grid(row=0, column=0, padx=5, pady=5)
    scrollbar.grid(row=0, column=1, padx=5, pady=5, sticky=tk.NS)

    productos_dict = {}

    def actualizar_treeview():
        for item in treeview.get_children():
            treeview.delete(item)
        conn = pyodbc.connect('DRIVER={SQL Server};SERVER=LAPTOP-KPTQ51RI\\SQLEXPRESS;DATABASE=nussenut;Trusted_Connection=yes')
        c = conn.cursor()
        c.execute("SELECT id, nombre, descripcion, cantidad, precio, categoria, empaque FROM productos")
        productos = c.fetchall()
        for producto in productos:
            id_producto = producto[0]
            empaque = producto[6]
            if producto[5] == "alfajores":
                id_producto = "AL" + str(id_producto)
                if producto[3] <= 30:
                    messagebox.showwarning("Baja cantidad de stock", f"Baja cantidad de stock para el producto {producto[1]}")
            elif producto[5] == "frutos secos":
                id_producto = "FS" + str(id_producto)
                if producto[3] <= 50:
                    messagebox.showwarning("Baja cantidad de stock", f"Baja cantidad de stock para el producto {producto[1]}")
            # Convertir precio a entero
            precio = int(producto[4])
            treeview.insert("", "end", values=(id_producto, producto[1], producto[3], precio, producto[5], empaque))
            productos_dict[id_producto] = producto
        conn.close()

    def buscar_productos(event=None):
        busqueda = entry_buscar.get()
        if not busqueda:
            actualizar_treeview()
            return

        for item in treeview.get_children():
            treeview.delete(item)
        conn = pyodbc.connect('DRIVER={SQL Server};SERVER=LAPTOP-KPTQ51RI\\SQLEXPRESS;DATABASE=nussenut;Trusted_Connection=yes')
        c = conn.cursor()
        c.execute("SELECT id, nombre, descripcion, cantidad, precio, categoria, empaque FROM productos WHERE nombre LIKE ?", ('%' + busqueda + '%',))
        productos = c.fetchall()
        for producto in productos:
            id_producto = producto[0]
            empaque = producto[6]
            if producto[5] == "alfajores":
                id_producto = "AL" + str(id_producto)
            elif producto[5] == "frutos secos":
                id_producto = "FS" + str(id_producto)
            # Convertir precio a entero
            precio = int(producto[4])
            treeview.insert("", "end", values=(id_producto, producto[1], producto[3], precio, producto[5], empaque))
            productos_dict[id_producto] = producto
        conn.close()

    label_buscar = tk.Label(treeview_frame, text="Buscar Producto por Nombre:")
    label_buscar.grid(row=1, column=0, padx=5, pady=5, sticky=tk.W)

    entry_buscar = tk.Entry(treeview_frame)
    entry_buscar.grid(row=1, column=0, padx=0, pady=5, sticky=tk.S)
    entry_buscar.bind("<KeyRelease>", buscar_productos)

    def cargar_producto_seleccionado(event):
        seleccion = treeview.selection()
        if seleccion:
            item = treeview.item(seleccion[0])
            id_producto = item['values'][0]
            producto = productos_dict.get(id_producto)
            if producto:
                seleccionados["id"] = producto[0]
                seleccionados["nombre"] = producto[1]
                seleccionados["descripcion"] = producto[2]
                seleccionados["cantidad"] = producto[3]
                seleccionados["precio"] = int(producto[4])  # Convertir a entero
                seleccionados["categoria"] = producto[5]
                seleccionados["empaque"] = producto[6]

                entry_nombre.delete(0, tk.END)
                entry_nombre.insert(0, str(producto[1]))
                entry_descripcion.delete(0, tk.END)
                entry_descripcion.insert(0, str(producto[2]))
                entry_cantidad.delete(0, tk.END)
                entry_cantidad.insert(0, str(producto[3]))
                entry_precio.delete(0, tk.END)
                entry_precio.insert(0, str(int(producto[4])))  # Insertar como entero
                categoria_var.set(producto[5])
                empaque_var.set(producto[6])

                button_modificar.config(state="disabled")

    treeview.bind('<<TreeviewSelect>>', cargar_producto_seleccionado)

    def habilitar_modificar(event):
        if (entry_nombre.get() != seleccionados.get("nombre") or
            entry_descripcion.get() != seleccionados.get("descripcion") or
            entry_cantidad.get() != str(seleccionados.get("cantidad")) or
            entry_precio.get() != str(seleccionados.get("precio")) or
            categoria_var.get() != seleccionados.get("categoria") or
            empaque_var.get() != seleccionados.get("empaque")):
            button_modificar.config(state="normal")
        else:
            button_modificar.config(state="disabled")

    entry_nombre.bind("<KeyRelease>", habilitar_modificar)
    entry_descripcion.bind("<KeyRelease>", habilitar_modificar)
    entry_cantidad.bind("<KeyRelease>", habilitar_modificar)
    entry_precio.bind("<KeyRelease>", habilitar_modificar)
    option_categoria.bind("<ButtonRelease-1>", habilitar_modificar)
    option_empaque.bind("<ButtonRelease-1>", habilitar_modificar)

    def agregar_producto_funcion():
        nombre = entry_nombre.get()
        descripcion = entry_descripcion.get()
        cantidad = entry_cantidad.get().strip()
        precio = entry_precio.get().strip()
        categoria = categoria_var.get()
        empaque = empaque_var.get()

        if nombre and descripcion and cantidad and precio and categoria and empaque:
            try:
                cantidad = int(cantidad)
                precio = int(precio)

                if cantidad <= 0 or precio <= 0:
                    messagebox.showerror("Error", "Cantidad y Precio deben ser mayores que cero.")
                else:
                    agregar_producto(nombre, descripcion, cantidad, precio, categoria, empaque)
                    messagebox.showinfo("Éxito", "Producto agregado correctamente.")
                    actualizar_treeview()
                    limpiar_campos()
            except ValueError:
                messagebox.showerror("Error", "Cantidad debe ser un entero y Precio debe ser un número válido.")
        else:
            messagebox.showerror("Error", "Por favor, complete todos los campos.")

    def agregar_producto(nombre, descripcion, cantidad, precio, categoria, empaque):
        conn = pyodbc.connect('DRIVER={SQL Server};SERVER=LAPTOP-KPTQ51RI\\SQLEXPRESS;DATABASE=nussenut;Trusted_Connection=yes')
        c = conn.cursor()
        c.execute("INSERT INTO productos (nombre, descripcion, cantidad, precio, categoria, empaque) VALUES (?, ?, ?, ?, ?, ?)",
                  (nombre, descripcion, cantidad, precio, categoria, empaque))
        conn.commit()
        conn.close()

    button_agregar = tk.Button(entry_frame, text="Agregar", command=agregar_producto_funcion)
    button_agregar.grid(row=6, column=1, padx=5, pady=5)

    def modificar_producto_funcion():
        seleccion = treeview.selection()
        if seleccion:
            item = treeview.item(seleccion[0])
            id_producto = item['values'][0]
            producto = productos_dict.get(id_producto)
            if producto:
                id_producto = producto[0]
                nombre = entry_nombre.get()
                descripcion = entry_descripcion.get()
                cantidad = entry_cantidad.get().strip()
                precio = entry_precio.get().strip()
                categoria = categoria_var.get()
                empaque = empaque_var.get()

                if nombre and descripcion and cantidad and precio and categoria and empaque:
                    try:
                        cantidad = int(cantidad)
                        precio = int(precio)

                        if cantidad <= 0 or precio <= 0:
                            messagebox.showerror("Error", "Cantidad y Precio deben ser mayores que cero.")
                        else:
                            modificar_producto(id_producto, nombre, descripcion, cantidad, precio, categoria, empaque)
                            messagebox.showinfo("Éxito", "Producto modificado correctamente.")
                            actualizar_treeview()
                            limpiar_campos()
                    except ValueError:
                        messagebox.showerror("Error", "Cantidad debe ser un entero y Precio debe ser un número válido.")
                else:
                    messagebox.showerror("Error", "Por favor, complete todos los campos.")

    def modificar_producto(id_producto, nombre, descripcion, cantidad, precio, categoria, empaque):
        conn = pyodbc.connect('DRIVER={SQL Server};SERVER=LAPTOP-KPTQ51RI\\SQLEXPRESS;DATABASE=nussenut;Trusted_Connection=yes')
        c = conn.cursor()
        c.execute('''
            UPDATE productos SET nombre=?, descripcion=?, cantidad=?, precio=?, categoria=?, empaque=? WHERE id=?
        ''', (nombre, descripcion, cantidad, precio, categoria, empaque, id_producto))
        conn.commit()
        conn.close()

        messagebox.showinfo("Éxito", "Producto modificado correctamente")
        actualizar_treeview()

    button_modificar = tk.Button(entry_frame, text="Modificar", command=modificar_producto_funcion, state="disabled")
    button_modificar.grid(row=6, column=0, padx=5, pady=5)

    actualizar_treeview()

    def eliminar_producto():
        seleccion = treeview.selection()
        if seleccion:
            item = treeview.item(seleccion[0])
            id_producto = item['values'][0]
            producto = productos_dict.get(id_producto)
            if producto:
                id_producto = producto[0]
                conn = pyodbc.connect('DRIVER={SQL Server};SERVER=LAPTOP-KPTQ51RI\\SQLEXPRESS;DATABASE=nussenut;Trusted_Connection=yes')
                c = conn.cursor()
                c.execute("DELETE FROM productos WHERE id = ?", (id_producto,))
                conn.commit()
                conn.close()
                messagebox.showinfo("Éxito", "Producto eliminado correctamente.")
                actualizar_treeview()
        else:
            messagebox.showerror("Error", "Seleccione un producto para eliminar.")

    button_eliminar = tk.Button(entry_frame, text="Eliminar", command=eliminar_producto)
    button_eliminar.grid(row=6, column=3, padx=5, pady=5)

    def limpiar_campos():
        entry_nombre.delete(0, tk.END)
        entry_descripcion.delete(0, tk.END)
        entry_cantidad.delete(0, tk.END)
        entry_precio.delete(0, tk.END)
        categoria_var.set("frutos secos")
        empaque_var.set("bolsas de 80 gr")

    actualizar_treeview()

def abrir_ventana_ver_productos(root):
    ventana_ver_productos = tk.Toplevel(root)
    ventana_ver_productos.title("Ver Productos")

    # --- Main Frame ---
    main_frame = tk.Frame(ventana_ver_productos, padx=10, pady=10)
    main_frame.pack(padx=10, pady=10)

    # --- Treeview & Scrollbar Frame ---
    treeview_frame = tk.LabelFrame(main_frame, text="Lista de Productos", padx=10, pady=10)
    treeview_frame.grid(row=0, column=0, padx=10, pady=10, sticky=tk.W)

    treeview = ttk.Treeview(treeview_frame, columns=("ID", "Nombre", "Cantidad", "Precio", "Categoría", "Empaque"), show='headings')
    treeview.heading("ID", text="ID")
    treeview.heading("Nombre", text="Nombre")
    treeview.heading("Cantidad", text="Cantidad")
    treeview.heading("Precio", text="Precio")
    treeview.heading("Categoría", text="Categoría")
    treeview.heading("Empaque", text="Empaque")

    treeview.column("ID", width=50)
    treeview.column("Nombre", width=150)
    treeview.column("Cantidad", width=80)
    treeview.column("Precio", width=80)
    treeview.column("Categoría", width=100)
    treeview.column("Empaque", width=100)

    scrollbar = ttk.Scrollbar(treeview_frame, orient="vertical", command=treeview.yview)
    treeview.configure(yscrollcommand=scrollbar.set)

    treeview.grid(row=0, column=0, padx=5, pady=5)
    scrollbar.grid(row=0, column=1, padx=5, pady=5, sticky=tk.NS)

    productos_dict = {}

    def actualizar_treeview():
        for item in treeview.get_children():
            treeview.delete(item)
        conn = pyodbc.connect('DRIVER={SQL Server};SERVER=LAPTOP-KPTQ51RI\\SQLEXPRESS;DATABASE=nussenut;Trusted_Connection=yes')
        c = conn.cursor()
        c.execute("SELECT id, nombre, descripcion, cantidad, precio, categoria, empaque FROM productos")
        productos = c.fetchall()
        for producto in productos:
            id_producto = producto[0]
            empaque = producto[6]
            if producto[5] == "alfajores":
                id_producto = "AL" + str(id_producto)
                if producto[3] <= 30:
                    messagebox.showwarning("Baja cantidad de stock", f"Baja cantidad de stock para el producto {producto[1]}")
            elif producto[5] == "frutos secos":
                id_producto = "FS" + str(id_producto)
                if producto[3] <= 50:
                    messagebox.showwarning("Baja cantidad de stock", f"Baja cantidad de stock para el producto {producto[1]}")
            # Convertir precio a entero
            precio = int(producto[4])
            treeview.insert("", "end", values=(id_producto, producto[1], producto[3], precio, producto[5], empaque))
            productos_dict[id_producto] = producto
        conn.close()

    actualizar_treeview()

    button_cerrar = tk.Button(main_frame, text="Cerrar", command=ventana_ver_productos.destroy)
    button_cerrar.grid(row=1, column=0, columnspan=2, padx=5, pady=5)
