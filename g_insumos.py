import tkinter as tk
from tkinter import messagebox, ttk
import pyodbc

seleccionados = {}

def abrir_ventana_inventario_insumos(root):
    ventana_inventario = tk.Toplevel(root)
    ventana_inventario.title("Inventario de Insumos")

    # --- Configure column weights ---
    for i in range(4):
        ventana_inventario.grid_columnconfigure(i, weight=1)

    # --- Main Frame ---
    main_frame = tk.Frame(ventana_inventario, padx=10, pady=10)
    main_frame.pack(padx=10, pady=10)

    # --- Entry Fields Frame ---
    entry_frame = tk.LabelFrame(main_frame, text="Datos del Insumo", padx=10, pady=10)
    entry_frame.grid(row=0, column=0, padx=10, pady=10, sticky=tk.W)

    # --- Entry Fields ---
    label_nombre = tk.Label(entry_frame, text="Nombre:")
    entry_nombre = tk.Entry(entry_frame)
    label_calificacion = tk.Label(entry_frame, text="Calificación:")

    label_cantidad = tk.Label(entry_frame, text="Cantidad:")
    entry_cantidad = tk.Entry(entry_frame)
    label_precio = tk.Label(entry_frame, text="Precio:")
    entry_precio = tk.Entry(entry_frame)

    # 5 stars rating using radio buttons
    calificacion_var = tk.IntVar()
    calificacion_frame = tk.Frame(entry_frame)
    for i in range(1, 6):
        radio = tk.Radiobutton(calificacion_frame, text=f"{i} Estrellas", variable=calificacion_var, value=i)
        radio.pack(side=tk.LEFT)

    label_categoria = tk.Label(entry_frame, text="Categoría:")
    categoria_var = tk.StringVar(entry_frame)
    categoria_var.set("empaque")
    option_categoria = tk.OptionMenu(entry_frame, categoria_var, "empaque", "ingredientes")

    # --- Place Entry Widgets ---
    label_nombre.grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
    entry_nombre.grid(row=0, column=1, padx=5, pady=5, sticky=tk.EW)
    label_calificacion.grid(row=3, column=0, padx=5, pady=5, sticky=tk.W)
    calificacion_frame.grid(row=3, column=1, padx=5, pady=5, sticky=tk.W)
    label_cantidad.grid(row=1, column=0, padx=5, pady=5, sticky=tk.W)
    entry_cantidad.grid(row=1, column=1, padx=5, pady=5, sticky=tk.EW)
    label_precio.grid(row=2, column=0, padx=5, pady=5, sticky=tk.W)
    entry_precio.grid(row=2, column=1, padx=5, pady=5, sticky=tk.EW)
    label_categoria.grid(row=4, column=0, padx=5, pady=5, sticky=tk.W)
    option_categoria.grid(row=4, column=1, padx=5, pady=5, sticky=tk.EW)

    label_buscar = tk.Label(entry_frame, text="Para modificar un producto seleccionelo en la lista")
    label_buscar.grid(row=7, column=0, padx=5, pady=5, sticky=tk.W)

    # --- Treeview & Scrollbar Frame ---
    treeview_frame = tk.LabelFrame(main_frame, text="Lista de Insumos", padx=10, pady=10)
    treeview_frame.grid(row=1, column=0, padx=10, pady=10, sticky=tk.W)

    treeview = ttk.Treeview(treeview_frame, columns=("ID Categoría", "Nombre", "Calificación", "Cantidad", "Precio", "Categoría"), show='headings')
    treeview.heading("ID Categoría", text="ID Categoría")
    treeview.heading("Nombre", text="Nombre")
    treeview.heading("Calificación", text="Calificación")
    treeview.heading("Cantidad", text="Cantidad")
    treeview.heading("Precio", text="Precio")
    treeview.heading("Categoría", text="Categoría")

    treeview.column("ID Categoría", width=100)
    treeview.column("Nombre", width=150)
    treeview.column("Calificación", width=100)
    treeview.column("Cantidad", width=80)
    treeview.column("Precio", width=80)
    treeview.column("Categoría", width=100)

    scrollbar = ttk.Scrollbar(treeview_frame, orient="vertical", command=treeview.yview)
    treeview.configure(yscrollcommand=scrollbar.set)

    treeview.grid(row=0, column=0, padx=5, pady=5)
    scrollbar.grid(row=0, column=1, padx=5, pady=5, sticky=tk.NS)

    insumos_dict = {}

    def actualizar_treeview():
        for item in treeview.get_children():
            treeview.delete(item)
        conn = pyodbc.connect('DRIVER={SQL Server};SERVER=LAPTOP-KPTQ51RI\\SQLEXPRESS;DATABASE=nussenut;Trusted_Connection=yes')
        c = conn.cursor()

        # Obtener todos los insumos de la base de datos
        c.execute("SELECT id, nombre, calificacion, cantidad, precio, categoria FROM insumos")
        insumos = c.fetchall()

        # Variables para llevar el conteo de los IDs por categoría
        empaque_counter = 1
        ingrediente_counter = 1

        for insumo in insumos:
            # Generar el ID Categoría según la categoría
            if insumo[5] == 'empaque':
                id_categoria = f"EM{empaque_counter:02d}"
                empaque_counter += 1
            elif insumo[5] == 'ingredientes':
                id_categoria = f"IN{ingrediente_counter:02d}"
                ingrediente_counter += 1
            else:
                id_categoria = "UNKNOWN"

            info_insumo = (id_categoria, insumo[1], f"{insumo[2]} Estrellas", insumo[3], int(insumo[4]), insumo[5])
            treeview.insert("", "end", values=info_insumo)
            insumos_dict[id_categoria] = insumo

        conn.close()

    # --- Search Bar ---
    label_buscar = tk.Label(treeview_frame, text="Buscar Insumo por Nombre:")
    label_buscar.grid(row=1, column=0, padx=5, pady=5, sticky=tk.W)

    entry_buscar = tk.Entry(treeview_frame)
    entry_buscar.grid(row=1, column=0, padx=0, pady=5, sticky=tk.S)

    def buscar_insumos(event=None):
        busqueda = entry_buscar.get()
        if not busqueda:  # Si el campo de búsqueda está vacío
            actualizar_treeview()  # Actualizar la treeview con todos los insumos
            return

        for item in treeview.get_children():
            treeview.delete(item)
        conn = pyodbc.connect('DRIVER={SQL Server};SERVER=LAPTOP-KPTQ51RI\\SQLEXPRESS;DATABASE=nussenut;Trusted_Connection=yes')
        c = conn.cursor()

        # Consulta SQL para buscar por nombre o categoría
        c.execute("SELECT id, nombre, calificacion, precio, cantidad, categoria FROM insumos WHERE nombre LIKE ? OR categoria LIKE ?", ('%' + busqueda + '%', '%' + busqueda + '%'))
        insumos = c.fetchall()

        for insumo in insumos:
            id_insumo = insumo[0]
            # Formato especial según categoría (ejemplo de formatos personalizados)
            if insumo[5] == "empaque":
                id_insumo = "EM" + str(id_insumo)
            elif insumo[5] == "ingredientes":
                id_insumo = "IN" + str(id_insumo)

            info_insumo = (id_insumo, insumo[1], f"{insumo[2]} Estrellas", insumo[3], int(insumo[4]), insumo[5])
            treeview.insert("", "end", values=info_insumo)
            insumos_dict[id_insumo] = insumo

        conn.close()

    entry_buscar.bind("<KeyRelease>", buscar_insumos)

    # --- Function to Load Selected Product ---
    def cargar_insumo_seleccionado(event):
        seleccion = treeview.selection()
        if seleccion:
            item = treeview.item(seleccion[0])
            id_categoria = item['values'][0]
            insumo = insumos_dict.get(id_categoria)
            if insumo:
                seleccionados["nombre"] = insumo[1]
                seleccionados["calificacion"] = insumo[2]
                seleccionados["cantidad"] = insumo[3]
                seleccionados["precio"] = int(insumo[4])  # Convertir a entero
                seleccionados["categoria"] = insumo[5]

                entry_nombre.delete(0, tk.END)
                entry_nombre.insert(0, insumo[1])
                calificacion_var.set(insumo[2])  # Set radio button based on calificacion
                entry_cantidad.delete(0, tk.END)
                entry_cantidad.insert(0, insumo[3])
                entry_precio.delete(0, tk.END)
                entry_precio.insert(0, int(insumo[4]))  # Insertar como entero
                categoria_var.set(insumo[5])

                # Deshabilitar el botón de modificar
                button_modificar.config(state="disabled")

    treeview.bind("<<TreeviewSelect>>", cargar_insumo_seleccionado)

    def habilitar_modificar(event):
        button_modificar.config(state="normal")

    entry_nombre.bind("<KeyRelease>", habilitar_modificar)
    calificacion_frame.bind("<ButtonRelease-1>", habilitar_modificar)
    entry_cantidad.bind("<KeyRelease>", habilitar_modificar)
    entry_precio.bind("<KeyRelease>", habilitar_modificar)
    option_categoria.bind("<ButtonRelease-1>", habilitar_modificar)

    def agregar_insumo(nombre, calificacion, cantidad, precio, categoria):
        conn = pyodbc.connect('DRIVER={SQL Server};SERVER=LAPTOP-KPTQ51RI\\SQLEXPRESS;DATABASE=nussenut;Trusted_Connection=yes')
        c = conn.cursor()
        c.execute("INSERT INTO insumos (nombre, calificacion, cantidad, precio, categoria) VALUES (?, ?, ?, ?, ?)",
                  (nombre, calificacion, cantidad, precio, categoria))
        conn.commit()
        conn.close()

    # --- Add Insumo Button ---
    def agregar_insumo_funcion():
        nombre = entry_nombre.get()
        calificacion = calificacion_var.get()
        cantidad = entry_cantidad.get()
        precio = entry_precio.get()
        categoria = categoria_var.get()

        if nombre and calificacion and cantidad and precio:
            try:
                cantidad = int(cantidad)
                precio = int(precio)
                if cantidad <= 0 or precio <= 0:
                    messagebox.showerror("Error", "Cantidad y Precio deben ser mayores que cero.")
                else:
                    agregar_insumo(nombre, calificacion, cantidad, precio, categoria)
                    messagebox.showinfo("Éxito", "Insumo agregado correctamente.")
                    actualizar_treeview()
                    limpiar_campos()
            except ValueError:
                messagebox.showerror("Error", "Cantidad debe ser un entero y Precio debe ser un número.")
        else:
            messagebox.showerror("Error", "Por favor, llena todos los campos.")

    button_agregar = tk.Button(entry_frame, text="Agregar Insumo", command=agregar_insumo_funcion)
    button_agregar.grid(row=0, column=3, padx=5, pady=5)

    # --- Modify Insumo Button ---
    def modificar_insumo_funcion():
        nombre = entry_nombre.get()
        calificacion = calificacion_var.get()
        cantidad = entry_cantidad.get()
        precio = entry_precio.get()
        categoria = categoria_var.get()

        if nombre and calificacion and cantidad and precio:
            try:
                cantidad = int(cantidad)
                precio = int(precio)
                if cantidad <= 0 or precio <= 0:
                    messagebox.showerror("Error", "Cantidad y Precio deben ser mayores que cero.")
                else:
                    modificar_insumo(nombre, calificacion, cantidad, precio, categoria)
                    messagebox.showinfo("Éxito", "Insumo modificado correctamente.")
                    actualizar_treeview()
                    limpiar_campos()
            except ValueError:
                messagebox.showerror("Error", "Cantidad debe ser un entero y Precio debe ser un número.")
        else:
            messagebox.showerror("Error", "Por favor, llena todos los campos.")

    button_modificar = tk.Button(entry_frame, text="Modificar Insumo", command=modificar_insumo_funcion)
    button_modificar.grid(row=1, column=3, padx=5, pady=5)

    # --- Delete Insumo Button ---
    def eliminar_insumo_funcion():
        nombre = entry_nombre.get()
        if nombre:
            eliminar_insumo(nombre)
            messagebox.showinfo("Éxito", "Insumo eliminado correctamente.")
            actualizar_treeview()
            limpiar_campos()
        else:
            messagebox.showerror("Error", "Por favor, ingresa el nombre del insumo a eliminar.")

    button_eliminar = tk.Button(entry_frame, text="Eliminar Insumo", command=eliminar_insumo_funcion)
    button_eliminar.grid(row=2, column=3, padx=5, pady=5)

    def limpiar_campos():
        entry_nombre.delete(0, tk.END)
        calificacion_var.set(0)
        entry_cantidad.delete(0, tk.END)
        entry_precio.delete(0, tk.END)
        categoria_var.set("empaque")

    # --- Call to Update the Treeview on Startup ---
    actualizar_treeview()

def modificar_insumo(nombre, calificacion, cantidad, precio, categoria):
    conn = pyodbc.connect('DRIVER={SQL Server};SERVER=LAPTOP-KPTQ51RI\\SQLEXPRESS;DATABASE=nussenut;Trusted_Connection=yes')
    c = conn.cursor()
    c.execute("UPDATE insumos SET calificacion=?, cantidad=?, precio=?, categoria=? WHERE nombre=?",
              (calificacion, cantidad, precio, categoria, nombre))
    conn.commit()
    conn.close()

def eliminar_insumo(nombre):
    conn = pyodbc.connect('DRIVER={SQL Server};SERVER=LAPTOP-KPTQ51RI\\SQLEXPRESS;DATABASE=nussenut;Trusted_Connection=yes')
    c = conn.cursor()
    c.execute("DELETE FROM insumos WHERE nombre=?", (nombre,))
    conn.commit()
    conn.close()

def abrir_ventana_ver_insumos(root):
    ventana_ver_insumos = tk.Toplevel(root)
    ventana_ver_insumos.title("Ver Insumos")
    ventana_ver_insumos.resizable(True, True)

    # --- Main Frame ---
    main_frame = tk.Frame(ventana_ver_insumos, padx=10, pady=10)
    main_frame.pack(padx=10, pady=10)

    # --- Treeview & Scrollbar Frame ---
    treeview_frame = tk.LabelFrame(main_frame, text="Lista de Insumos", padx=10, pady=10)
    treeview_frame.grid(row=0, column=0, padx=10, pady=10, sticky=tk.W)

    treeview = ttk.Treeview(treeview_frame, columns=("ID Categoría", "Nombre", "Calificación", "Cantidad", "Precio", "Categoría"), show='headings')
    treeview.heading("ID Categoría", text="ID Categoría")
    treeview.heading("Nombre", text="Nombre")
    treeview.heading("Calificación", text="Calificación")
    treeview.heading("Cantidad", text="Cantidad")
    treeview.heading("Precio", text="Precio")
    treeview.heading("Categoría", text="Categoría")

    treeview.column("ID Categoría", width=100)
    treeview.column("Nombre", width=150)
    treeview.column("Calificación", width=100)
    treeview.column("Cantidad", width=80)
    treeview.column("Precio", width=80)
    treeview.column("Categoría", width=100)

    scrollbar = ttk.Scrollbar(treeview_frame, orient="vertical", command=treeview.yview)
    treeview.configure(yscrollcommand=scrollbar.set)

    treeview.grid(row=0, column=0, padx=5, pady=5)
    scrollbar.grid(row=0, column=1, padx=5, pady=5, sticky=tk.NS)

    insumos_dict = {}

    def actualizar_treeview():
        for item in treeview.get_children():
            treeview.delete(item)
        conn = pyodbc.connect('DRIVER={SQL Server};SERVER=LAPTOP-KPTQ51RI\\SQLEXPRESS;DATABASE=nussenut;Trusted_Connection=yes')
        c = conn.cursor()
        c.execute("SELECT id_categoria, nombre, calificacion, cantidad, precio, categoria FROM insumos")
        insumos = c.fetchall()
        for insumo in insumos:
            info_insumo = (insumo[0], insumo[1], f"{insumo[2]} Estrellas", insumo[3], int(insumo[4]), insumo[5])
            treeview.insert("", "end", values=info_insumo)
            insumos_dict[insumo[0]] = insumo
        conn.close()

    # --- Call to Update the Treeview on Startup ---
    actualizar_treeview()

    button_cerrar = tk.Button(main_frame, text="Cerrar", command=ventana_ver_insumos.destroy)
    button_cerrar.grid(row=1, column=0, columnspan=2, padx=5, pady=5)
