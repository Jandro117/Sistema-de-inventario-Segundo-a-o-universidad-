import tkinter as tk
from tkinter import ttk, messagebox
import pyodbc
from datetime import datetime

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
