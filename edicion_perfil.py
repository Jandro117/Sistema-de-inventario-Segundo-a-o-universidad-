import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import pyodbc
import io

# Configuración de la conexión a SQL Server
conn_str = 'DRIVER={SQL Server};SERVER=LAPTOP-KPTQ51RI\\SQLEXPRESS;DATABASE=nussenut;Trusted_Connection=yes'

class PinLock:
    def __init__(self, root, callback):
        self.root = root
        self.callback = callback
        self.pin = []
        self.create_widgets()

    def create_widgets(self):
        self.frame = tk.Frame(self.root, bg="white")
        self.frame.pack(expand=True, fill='both')

        self.title_label = tk.Label(self.frame, text="Ingrese el PIN", font=("Helvetica", 16, "bold"), fg="black", bg="white")
        self.title_label.pack(pady=20)

        self.pin_dots = tk.Frame(self.frame, bg="white")
        self.pin_dots.pack(pady=10)
        self.dot_labels = []
        for _ in range(4):  # Cambiado a 4 dígitos
            dot_label = tk.Label(self.pin_dots, text="•", font=("Helvetica", 24), fg="black", bg="white")
            dot_label.pack(side=tk.LEFT, padx=5)
            self.dot_labels.append(dot_label)

        self.keypad_frame = tk.Frame(self.frame, bg="white")
        self.keypad_frame.pack(pady=20)

        self.buttons = []
        keypad_layout = [
            "1", "2", "3",
            "4", "5", "6",
            "7", "8", "9",
            "⌫", "0"
        ]

        for i, text in enumerate(keypad_layout):
            button = tk.Button(self.keypad_frame, text=text, font=("Helvetica", 18), bg="lightgray", fg="black", width=3, height=2, command=lambda t=text: self.on_button_click(t))
            button.grid(row=i // 3, column=i % 3, padx=5, pady=5)
            self.buttons.append(button)

    def on_button_click(self, text):
        if text == "⌫" and self.pin:
            self.pin.pop()
            self.update_dots()
        elif text.isdigit() and len(self.pin) < 4:  # Cambiado a 4 dígitos
            self.pin.append(text)
            self.update_dots()

    def update_dots(self):
        for i in range(4):  # Cambiado a 4 dígitos
            if i < len(self.pin):
                self.dot_labels[i].config(text="•")
            else:
                self.dot_labels[i].config(text="")

    def get_pin(self):
        return ''.join(self.pin) if len(self.pin) == 4 else None

def abrir_ventana_perfil(root, username, rol):
    def seleccionar_foto():
        file_path = filedialog.askopenfilename(filetypes=[("Image files", "*.jpg *.jpeg *.png")])
        if file_path:
            img = Image.open(file_path)
            img = img.resize((100, 100), Image.Resampling.LANCZOS)
            img = ImageTk.PhotoImage(img)
            foto_label.config(image=img)
            foto_label.image = img
            global foto_seleccionada
            foto_seleccionada = file_path

    def guardar_cambios():
        nuevo_username = entry_username.get()
        nueva_password = entry_password.get()
        nuevo_pin = pin_lock.get_pin()

        conn = pyodbc.connect(conn_str)
        c = conn.cursor()

        if rol == 'admin':
            table = 'admins'
            foto_column = 'foto_admin'
            pin_column = 'patron_admin'
        else:
            table = 'usuarios'
            foto_column = 'foto_usuario'
            pin_column = 'patron_usuario'

        update_query = f'''UPDATE {table} SET '''
        update_params = []

        if nuevo_username:
            update_query += 'username=?, '
            update_params.append(nuevo_username)

        if nueva_password:
            update_query += 'password=?, '
            update_params.append(nueva_password)

        if foto_seleccionada:
            with open(foto_seleccionada, 'rb') as f:
                foto_blob = f.read()
            update_query += f'{foto_column}=?, '
            update_params.append(foto_blob)

        if nuevo_pin:
            update_query += f'{pin_column}=?, '
            update_params.append(str(nuevo_pin))

        update_query = update_query.rstrip(', ')
        update_query += ' WHERE username=?'
        update_params.append(username)

        if update_params:
            c.execute(update_query, update_params)
            conn.commit()
            messagebox.showinfo("Éxito", "Perfil actualizado correctamente")
        else:
            messagebox.showwarning("Advertencia", "No se han realizado cambios")

        conn.close()
        perfil_window.destroy()

    perfil_window = tk.Toplevel(root)
    perfil_window.title("Editar Perfil")

    window_width = 800
    window_height = 600  # Ajustamos la altura de la ventana
    screen_width = perfil_window.winfo_screenwidth()
    screen_height = perfil_window.winfo_screenheight()
    x = (screen_width - window_width) // 2
    y = (screen_height - window_height) // 2
    perfil_window.geometry(f'{window_width}x{window_height}+{x}+{y}')
    perfil_window.resizable(False, False)

    main_frame = tk.Frame(perfil_window, bg="white")
    main_frame.pack(padx=20, pady=20, fill='both', expand=True)

    left_frame = tk.Frame(main_frame, bg="white")
    left_frame.pack(side=tk.LEFT, padx=10, pady=10, fill='both', expand=True)

    right_frame = tk.Frame(main_frame, bg="white")
    right_frame.pack(side=tk.RIGHT, padx=10, pady=10, fill='both', expand=True)

    label_username = tk.Label(left_frame, text="Nuevo Nombre de Usuario (opcional):", bg="white")
    label_username.pack(pady=5)
    entry_username = tk.Entry(left_frame)
    entry_username.pack(pady=5)

    label_password = tk.Label(left_frame, text="Nueva Contraseña (opcional):", bg="white")
    label_password.pack(pady=5)
    entry_password = tk.Entry(left_frame, show="*")
    entry_password.pack(pady=5)

    foto_label = tk.Label(left_frame, text="Selecciona una foto de perfil", bg="white")
    foto_label.pack(pady=10)

    btn_seleccionar_foto = tk.Button(left_frame, text="Seleccionar Foto", command=seleccionar_foto, bg="lightgray")
    btn_seleccionar_foto.pack(pady=5)

    pin_lock_label = tk.Label(right_frame, text="Crea o modifica tu PIN de desbloqueo (4 dígitos)", bg="white")
    pin_lock_label.pack(pady=10)

    pin_lock_frame = tk.Frame(right_frame, bg="white")
    pin_lock_frame.pack(pady=10)

    pin_lock = PinLock(pin_lock_frame, lambda pin: guardar_cambios())

    btn_guardar = tk.Button(left_frame, text="Guardar Cambios", command=guardar_cambios, bg="lightgray")
    btn_guardar.pack(pady=20)

    global foto_seleccionada
    foto_seleccionada = None
