import tkinter as tk
from login import LoginApp
from database import crear_base_de_datos


# Crear la base de datos y las tablas si no existen
crear_base_de_datos()


# Crear la ventana de la aplicación
root = tk.Tk()
app = LoginApp(root)
root.mainloop()