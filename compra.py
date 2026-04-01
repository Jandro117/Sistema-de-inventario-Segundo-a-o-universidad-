import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
import pyodbc
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import os

class VentanaCompras(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Sistema de Compras")
        self.geometry("1000x700")

        # Variables de clase
        self.productos_seleccionados = []
        self.total_compra = 0

        # Crear el diseño principal
        self.create_main_layout()
        self.load_products()

    def create_main_layout(self):
        # Frame principal dividido en dos secciones
        self.frame_izquierdo = tk.Frame(self)
        self.frame_izquierdo.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.frame_derecho = tk.Frame(self)
        self.frame_derecho.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Sección de información del cliente
        self.create_client_section()

        # Sección de selección de productos
        self.create_product_section()

        # Sección del carrito
        self.create_cart_section()

        # Botones de acción
        self.create_action_buttons()

    def create_client_section(self):
        # Frame para información del cliente
        client_frame = ttk.LabelFrame(self.frame_izquierdo, text="Información del Cliente", padding=10)
        client_frame.pack(fill=tk.X, pady=(0, 10))

        # Cliente
        ttk.Label(client_frame, text="Cliente:").grid(row=0, column=0, padx=5, pady=5)
        self.entry_cliente = ttk.Entry(client_frame, width=30)
        self.entry_cliente.grid(row=0, column=1, padx=5, pady=5)

        # Fecha
        ttk.Label(client_frame, text="Fecha:").grid(row=0, column=2, padx=5, pady=5)
        self.entry_fecha = DateEntry(client_frame, width=15, background='darkblue',
                                    foreground='white', date_pattern='dd/mm/yyyy')
        self.entry_fecha.grid(row=0, column=3, padx=5, pady=5)

    def create_product_section(self):
        # Frame para selección de productos
        product_frame = ttk.LabelFrame(self.frame_izquierdo, text="Selección de Productos", padding=10)
        product_frame.pack(fill=tk.BOTH, expand=True)

        # Lista de productos disponibles
        ttk.Label(product_frame, text="Productos Disponibles").grid(row=0, column=0, columnspan=2)

        # Crear Treeview para productos
        columns = ('Producto', 'Precio', 'Stock')
        self.tree_productos = ttk.Treeview(product_frame, columns=columns, show='headings', height=10)

        # Configurar columnas
        for col in columns:
            self.tree_productos.heading(col, text=col)
            self.tree_productos.column(col, width=100)

        self.tree_productos.grid(row=1, column=0, columnspan=2, pady=5)

        # Scrollbar para la lista de productos
        scrollbar = ttk.Scrollbar(product_frame, orient=tk.VERTICAL, command=self.tree_productos.yview)
        scrollbar.grid(row=1, column=2, sticky='ns')
        self.tree_productos.configure(yscrollcommand=scrollbar.set)

        # Cantidad
        ttk.Label(product_frame, text="Cantidad:").grid(row=2, column=0, pady=5)
        self.entry_cantidad = ttk.Entry(product_frame, width=10)
        self.entry_cantidad.grid(row=2, column=1, pady=5)

        # Descuento
        ttk.Label(product_frame, text="Descuento (%):").grid(row=3, column=0, pady=5)
        self.entry_descuento = ttk.Entry(product_frame, width=10)
        self.entry_descuento.insert(0, "0")  # Valor predeterminado
        self.entry_descuento.grid(row=3, column=1, pady=5)

        # Botón para agregar al carrito
        ttk.Button(product_frame, text="Agregar al Carrito",
                   command=self.agregar_al_carrito).grid(row=4, column=0, columnspan=2, pady=10)

    def create_cart_section(self):
        # Frame para el carrito
        cart_frame = ttk.LabelFrame(self.frame_derecho, text="Carrito de Compras", padding=10)
        cart_frame.pack(fill=tk.BOTH, expand=True)

        # Crear Treeview para el carrito
        columns = ('Producto', 'Cantidad', 'Precio Unit.', 'Descuento', 'Subtotal')
        self.tree_carrito = ttk.Treeview(cart_frame, columns=columns, show='headings', height=10)

        # Configurar columnas
        for col in columns:
            self.tree_carrito.heading(col, text=col)
            self.tree_carrito.column(col, width=100)

        self.tree_carrito.pack(fill=tk.BOTH, expand=True, pady=5)

        # Descuento total
        ttk.Label(cart_frame, text="Descuento Total (%):").pack(pady=5)
        self.entry_descuento_total = ttk.Entry(cart_frame, width=10)
        self.entry_descuento_total.insert(0, "0")  # Valor predeterminado
        self.entry_descuento_total.pack(pady=5)

        # Total
        self.label_total = ttk.Label(cart_frame, text="Total: $0", font=('Arial', 12, 'bold'))
        self.label_total.pack(pady=10)

    def create_action_buttons(self):
        # Frame para botones de acción
        button_frame = ttk.Frame(self.frame_derecho)
        button_frame.pack(fill=tk.X, pady=10)

        # Botones
        ttk.Button(button_frame, text="Eliminar del Carrito",
                   command=self.eliminar_del_carrito).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Limpiar Carrito",
                   command=self.limpiar_carrito).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Finalizar Compra",
                   command=self.finalizar_compra).pack(side=tk.RIGHT, padx=5)

    def load_products(self):
        """Cargar productos desde la base de datos"""
        try:
            conn = pyodbc.connect('DRIVER={SQL Server};SERVER=LAPTOP-KPTQ51RI\\SQLEXPRESS;DATABASE=nussenut;Trusted_Connection=yes')
            c = conn.cursor()
            c.execute("SELECT nombre, precio, cantidad FROM productos")
            productos = c.fetchall()

            # Limpiar árbol
            for item in self.tree_productos.get_children():
                self.tree_productos.delete(item)

            # Insertar productos
            for producto in productos:
                nombre, precio, cantidad = producto
                # Limpiar los valores de precio y cantidad
                precio = int(float(precio))  # Convertir a entero
                cantidad = int(cantidad)
                self.tree_productos.insert('', 'end', values=(nombre, precio, cantidad))

            conn.close()
        except pyodbc.Error as error:
            messagebox.showerror("Error", f"Error al cargar productos: {error}")

    def agregar_al_carrito(self):
        """Agregar producto seleccionado al carrito"""
        seleccion = self.tree_productos.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Por favor seleccione un producto")
            return

        try:
            cantidad = int(self.entry_cantidad.get())
            if cantidad <= 0:
                messagebox.showwarning("Advertencia", "La cantidad debe ser mayor a 0")
                return
        except ValueError:
            messagebox.showwarning("Advertencia", "Por favor ingrese una cantidad válida")
            return

        try:
            descuento = int(self.entry_descuento.get())
            if descuento < 0 or descuento > 100:
                messagebox.showwarning("Advertencia", "El descuento debe estar entre 0 y 100")
                return
        except ValueError:
            messagebox.showwarning("Advertencia", "Por favor ingrese un descuento válido")
            return

        item = self.tree_productos.item(seleccion[0])
        producto, precio, stock = item['values']

        # Convertir precio y stock a flotante e int
        precio = int(precio)  # Convertir a entero
        stock = int(stock)

        if cantidad > stock:
            messagebox.showwarning("Advertencia", "No hay suficiente stock disponible")
            return

        subtotal = cantidad * precio
        descuento_aplicado = subtotal * (descuento / 100)
        subtotal_con_descuento = subtotal - descuento_aplicado

        # Agregar al carrito
        self.tree_carrito.insert('', 'end', values=(producto, cantidad, precio, descuento, int(subtotal_con_descuento)))

        # Actualizar total
        self.total_compra += subtotal_con_descuento
        self.label_total.config(text=f"Total: ${int(self.total_compra)}")

        # Limpiar cantidad y descuento
        self.entry_cantidad.delete(0, tk.END)
        self.entry_descuento.delete(0, tk.END)
        self.entry_descuento.insert(0, "0")  # Restablecer valor predeterminado

    def eliminar_del_carrito(self):
        """Eliminar producto seleccionado del carrito"""
        seleccion = self.tree_carrito.selection()
        if not seleccion:
            return

        # Actualizar total
        item = self.tree_carrito.item(seleccion[0])
        self.total_compra -= float(item['values'][4])
        self.label_total.config(text=f"Total: ${int(self.total_compra)}")

        # Eliminar item
        self.tree_carrito.delete(seleccion[0])

    def limpiar_carrito(self):
        """Limpiar todo el carrito"""
        for item in self.tree_carrito.get_children():
            self.tree_carrito.delete(item)
        self.total_compra = 0
        self.label_total.config(text="Total: $0")

    def finalizar_compra(self):
        """Procesar la compra final"""
        if not self.tree_carrito.get_children():
            messagebox.showwarning("Advertencia", "El carrito está vacío")
            return

        if not self.entry_cliente.get().strip():
            messagebox.showwarning("Advertencia", "Por favor ingrese el nombre del cliente")
            return

        try:
            descuento_total = int(self.entry_descuento_total.get())
            if descuento_total < 0 or descuento_total > 100:
                messagebox.showwarning("Advertencia", "El descuento total debe estar entre 0 y 100")
                return
        except ValueError:
            descuento_total = 0  # Valor predeterminado si el campo está vacío

        if messagebox.askyesno("Confirmar", "¿Desea finalizar la compra?"):
            try:
                conn = pyodbc.connect('DRIVER={SQL Server};SERVER=LAPTOP-KPTQ51RI\\SQLEXPRESS;DATABASE=nussenut;Trusted_Connection=yes')
                c = conn.cursor()

                # Iniciar transacción
                conn.autocommit = False

                cliente = self.entry_cliente.get()
                fecha = self.entry_fecha.get_date().strftime('%d-%m-%Y')  # Formatear fecha a día-mes-año

                productos_comprados = []

                # Procesar cada item del carrito
                for item in self.tree_carrito.get_children():
                    valores = self.tree_carrito.item(item)['values']
                    producto, cantidad, precio, descuento, subtotal = valores

                    # Actualizar inventario
                    c.execute("UPDATE productos SET cantidad = cantidad - ? WHERE nombre = ?",
                              (cantidad, producto))

                    # Registrar compra
                    c.execute("""INSERT INTO compras (cliente, fecha_compra, producto,
                                cantidad, precio, total) VALUES (?, ?, ?, ?, ?, ?)""",
                              (cliente, fecha, producto, cantidad, precio, subtotal))

                    # Obtener el ID de la compra recién insertada
                    compra_id = c.execute("SELECT SCOPE_IDENTITY()").fetchone()[0]

                    # Registrar descuento
                    c.execute("""INSERT INTO descuentos (compra_id, descuento) VALUES (?, ?)""",
                              (compra_id, descuento))

                    productos_comprados.append((producto, cantidad, precio, descuento, subtotal))

                # Aplicar descuento total
                descuento_total_aplicado = self.total_compra * (descuento_total / 100)
                total_con_descuento = self.total_compra - descuento_total_aplicado

                conn.commit()
                messagebox.showinfo("Éxito", "Compra realizada con éxito")

                # Mostrar la boleta con firma
                BoletaCompra(self, cliente, fecha, productos_comprados, total_con_descuento, descuento_total)

                self.limpiar_carrito()
                self.load_products()

            except pyodbc.Error as error:
                conn.rollback()
                messagebox.showerror("Error", f"Error al procesar la compra: {error}")
            finally:
                conn.close()

class BoletaCompra(tk.Toplevel):
    def __init__(self, parent, cliente, fecha, productos_comprados, total_compra, descuento_total):
        super().__init__(parent)
        self.title("Boleta de Compra")
        self.geometry("400x600")

        # Información de la compra
        self.cliente = cliente
        self.fecha = fecha
        self.productos_comprados = productos_comprados
        self.total_compra = total_compra
        self.descuento_total = descuento_total

        # Crear el layout de la boleta
        self.create_boleta_layout()

    def create_boleta_layout(self):
        # Crear un frame para mostrar los detalles de la compra
        boleta_frame = ttk.Frame(self)
        boleta_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Título de la boleta
        ttk.Label(boleta_frame, text="Boleta de Compra", font=('Arial', 16, 'bold')).pack(pady=10)

        # Mostrar cliente y fecha
        ttk.Label(boleta_frame, text=f"Cliente: {self.cliente}").pack(pady=5)
        ttk.Label(boleta_frame, text=f"Fecha: {self.fecha}").pack(pady=5)

        # Mostrar los productos comprados
        for producto, cantidad, precio, descuento, subtotal in self.productos_comprados:
            ttk.Label(boleta_frame, text=f"{producto} - Cantidad: {cantidad} - Precio: ${int(precio)} - Descuento: {int(descuento)}% - Subtotal: ${int(subtotal)}").pack(pady=5)

        # Mostrar el descuento total
        ttk.Label(boleta_frame, text=f"Descuento Total: {int(self.descuento_total)}%", font=('Arial', 12, 'bold')).pack(pady=10)

        # Mostrar el total de la compra
        ttk.Label(boleta_frame, text=f"Total: ${int(self.total_compra)}", font=('Arial', 12, 'bold')).pack(pady=10)

        # Crear el canvas para la firma
        self.canvas = tk.Canvas(self, width=350, height=100, bg='white')
        self.canvas.pack(pady=10)

        # Iniciar el dibujo de la firma
        self.canvas.bind("<B1-Motion>", self.dibujar_firma)

        # Mensaje para la firma
        ttk.Label(self, text="Firma del Cliente").pack(pady=5)

        # Botón para finalizar
        ttk.Button(self, text="Finalizar", command=self.finalizar_boleta).pack(pady=10)

        # Botón para descargar PDF
        ttk.Button(self, text="Descargar PDF", command=self.descargar_pdf).pack(pady=10)

        self.firma_dibujada = False

    def dibujar_firma(self, event):
        """Permite al cliente dibujar su firma en el canvas"""
        x, y = event.x, event.y
        self.canvas.create_oval(x-2, y-2, x+2, y+2, fill="black")
        self.firma_dibujada = True

    def finalizar_boleta(self):
        """Finaliza el proceso de la boleta y cierra la ventana"""
        if not self.firma_dibujada:
            messagebox.showwarning("Advertencia", "Por favor, firme antes de finalizar.")
            return

        messagebox.showinfo("Éxito", "Compra finalizada y boleta generada.")
        self.destroy()

    def descargar_pdf(self):
        """Descarga la boleta como PDF"""
        pdf_filename = f"Boleta_{self.cliente}_{self.fecha}.pdf"
        c = canvas.Canvas(pdf_filename, pagesize=letter)
        width, height = letter

        # Título de la boleta
        c.setFont("Helvetica-Bold", 16)
        c.drawString(100, height - 50, "Boleta de Compra")

        # Mostrar cliente y fecha
        c.setFont("Helvetica", 12)
        c.drawString(100, height - 80, f"Cliente: {self.cliente}")
        c.drawString(100, height - 100, f"Fecha: {self.fecha}")

        # Mostrar los productos comprados
        y = height - 130
        for producto, cantidad, precio, descuento, subtotal in self.productos_comprados:
            c.drawString(100, y, f"{producto} - Cantidad: {cantidad} - Precio: ${int(precio)} - Descuento: {int(descuento)}% - Subtotal: ${int(subtotal)}")
            y -= 20

        # Mostrar el descuento total
        c.setFont("Helvetica-Bold", 12)
        c.drawString(100, y - 20, f"Descuento Total: {int(self.descuento_total)}%")

        # Mostrar el total de la compra
        c.drawString(100, y - 40, f"Total: ${int(self.total_compra)}")

        # Guardar el PDF
        c.save()
        messagebox.showinfo("Éxito", f"Boleta descargada como {pdf_filename}")

def abrir_ventana_compra(root):
    VentanaCompras(root)

def abrir_ventana_historial_compras(root):
    ventana_historial = tk.Toplevel(root)
    ventana_historial.title("Historial de Compras")

    # Configurar estilos
    style = ttk.Style()
    style.configure("Treeview.Heading", font=('Helvetica', 12, 'bold'))
    style.configure("TButton", font=('Helvetica', 10), padding=10)

    # --- Main Frame ---
    main_frame = tk.Frame(ventana_historial, padx=10, pady=10)
    main_frame.pack(padx=10, pady=10)

    # --- Treeview & Scrollbar Frame ---
    treeview_frame = tk.Frame(main_frame)
    treeview_frame.pack(fill=tk.BOTH, expand=True)

    label = ttk.Label(treeview_frame, text="Historial de Compras", font=('Helvetica', 12, 'bold'))
    label.pack(anchor='w', padx=10, pady=10)

    treeview = ttk.Treeview(treeview_frame, columns=("ID", "Cliente", "Fecha", "Producto", "Cantidad", "Precio", "Descuento", "Total"), show='headings')
    treeview.heading("ID", text="ID")
    treeview.heading("Cliente", text="Cliente")
    treeview.heading("Fecha", text="Fecha")
    treeview.heading("Producto", text="Producto")
    treeview.heading("Cantidad", text="Cantidad")
    treeview.heading("Precio", text="Precio")
    treeview.heading("Descuento", text="Descuento")
    treeview.heading("Total", text="Total")

    treeview.column("ID", width=50, anchor='center')
    treeview.column("Cliente", width=150, anchor='center')
    treeview.column("Fecha", width=100, anchor='center')
    treeview.column("Producto", width=150, anchor='center')
    treeview.column("Cantidad", width=80, anchor='center')
    treeview.column("Precio", width=80, anchor='center')
    treeview.column("Descuento", width=80, anchor='center')
    treeview.column("Total", width=80, anchor='center')

    scrollbar = ttk.Scrollbar(treeview_frame, orient="vertical", command=treeview.yview)
    treeview.configure(yscrollcommand=scrollbar.set)

    treeview.pack(fill=tk.BOTH, expand=True)
    scrollbar.pack(fill=tk.Y, side=tk.RIGHT)

    def cargar_historial():
        try:
            conn = pyodbc.connect('DRIVER={SQL Server};SERVER=LAPTOP-KPTQ51RI\\SQLEXPRESS;DATABASE=nussenut;Trusted_Connection=yes')
            c = conn.cursor()
            c.execute("SELECT * FROM historial_compras")
            compras = c.fetchall()
            conn.close()

            for compra in compras:
                id_compra, cliente, fecha, producto, cantidad, precio, descuento, total = compra
                # Intentar convertir fecha con ambos formatos
                try:
                    fecha = datetime.strptime(fecha, '%d-%m-%Y').strftime('%d-%m-%Y')
                except ValueError:
                    fecha = datetime.strptime(fecha, '%Y-%m-%d').strftime('%d-%m-%Y')
                # Convertir precio, descuento y total a enteros
                precio = int(precio)
                descuento = int(descuento)
                total = int(total)

                # Verificar si la compra ya existe en el Treeview
                if not any(treeview.item(item)['values'][0] == id_compra for item in treeview.get_children()):
                    treeview.insert("", "end", values=(id_compra, cliente, fecha, producto, cantidad, precio, descuento, total))
        except pyodbc.Error as error:
            messagebox.showerror("Error", f"Error al cargar el historial de compras: {error}")

    def vaciar_historial():
        respuesta = messagebox.askyesno("Vaciar Historial", "¿Está seguro de que desea vaciar todo el historial de compras?")
        if respuesta:
            try:
                conn = pyodbc.connect('DRIVER={SQL Server};SERVER=LAPTOP-KPTQ51RI\\SQLEXPRESS;DATABASE=nussenut;Trusted_Connection=yes')
                c = conn.cursor()
                c.execute("DELETE FROM historial_compras")
                conn.commit()
                conn.close()

                for item in treeview.get_children():
                    treeview.delete(item)
                messagebox.showinfo("Información", "Historial de compras vaciado correctamente.")
            except pyodbc.Error as error:
                messagebox.showerror("Error", f"Error al vaciar el historial de compras: {error}")

    cargar_historial()

    button_cerrar = ttk.Button(main_frame, text="Cerrar", command=ventana_historial.destroy)
    button_cerrar.pack(pady=20)

    button_vaciar = ttk.Button(main_frame, text="Vaciar Historial", command=vaciar_historial)
    button_vaciar.pack(pady=20)

# Asegúrate de importar esta función en tu archivo principal o en el archivo donde se manejan las ventanas de la aplicación.
