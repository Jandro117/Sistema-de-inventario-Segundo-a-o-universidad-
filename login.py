import tkinter as tk
from tkinter import messagebox
from database import iniciar_sesion, obtener_usuarios_admins, iniciar_sesion_con_pin
from PIL import Image, ImageTk
import io
from menu import desplegar_menu  # Asegúrate de importar la función correcta

class PinLockWindow(tk.Toplevel):
    def __init__(self, root, callback, username):
        super().__init__(root)
        self.title("Ingresar PIN")
        self.geometry("500x600")  # Ajustado el tamaño de la ventana
        self.resizable(False, False)
        self.callback = callback
        self.username = username
        self.pin = []
        self.create_widgets()

    def create_widgets(self):
        self.frame = tk.Frame(self, bg="white")
        self.frame.pack(expand=True, fill='both')

        self.title_label = tk.Label(self.frame, text=f"PIN para {self.username}", font=("Helvetica", 16, "bold"), fg="black", bg="white")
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
            if len(self.pin) == 4:  # Verificar automáticamente cuando se ingresan 4 dígitos
                self.verify_pin()

    def update_dots(self):
        for i in range(4):  # Cambiado a 4 dígitos
            if i < len(self.pin):
                self.dot_labels[i].config(text="•")
            else:
                self.dot_labels[i].config(text="")

    def verify_pin(self):
        if len(self.pin) == 4:  # Cambiado a 4 dígitos
            self.callback(''.join(self.pin))
            self.destroy()
        else:
            messagebox.showwarning("Advertencia", "El PIN debe tener 4 dígitos.")

class LoginApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema de Acceso")

        # Configuración de ventana
        window_width = 800
        window_height = 600
        self.root.geometry(f"{window_width}x{window_height}")
        self.root.resizable(False, False)

        # Centrar ventana
        screen_width = root.winfo_screenwidth()
        screen_height = root.winfo_screenheight()
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2
        self.root.geometry(f"+{x}+{y}")

        # Mostrar la imagen de inicio
        self.show_splash_screen()

        # Variable para almacenar la ventana del menú
        self.menu_window = None

    def show_splash_screen(self):
        # Crear un canvas para mostrar la imagen y la barra de carga
        self.splash_canvas = tk.Canvas(self.root, width=800, height=600, bg="white", highlightthickness=0)
        self.splash_canvas.pack()

        # Cargar la imagen
        img = Image.open("C:/Users/Alejandro/Downloads/Proyecto Alejandro González/Proyecto/logo.png")  # Ruta completa a la imagen
        img_width, img_height = img.size
        max_size = 300  # Tamaño máximo para la imagen

        # Ajustar el tamaño de la imagen manteniendo la relación de aspecto
        if img_width > img_height:
            new_width = max_size
            new_height = int(max_size * img_height / img_width)
        else:
            new_height = max_size
            new_width = int(max_size * img_width / img_height)

        img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
        self.splash_img = ImageTk.PhotoImage(img)

        # Calcular la posición para centrar la imagen
        x = (800 - new_width) // 2
        y = (600 - new_height) // 2 - 50  # Ajustar para dejar espacio para la barra de carga

        # Mostrar la imagen en el canvas
        self.splash_canvas.create_image(x, y, image=self.splash_img, anchor=tk.NW)

        # Crear la barra de carga
        self.loading_bar = self.splash_canvas.create_rectangle(200, 450, 600, 470, fill="gray")
        self.loading_progress = self.splash_canvas.create_rectangle(200, 450, 200, 470, fill="gray")

        # Crear el texto de porcentaje
        self.percentage_text = self.splash_canvas.create_text(400, 490, text="0%", font=("Helvetica", 12), fill="black")

        # Actualizar la barra de carga gradualmente
        self.update_loading_bar(0)

    def update_loading_bar(self, progress):
        if progress < 100:
            progress += 2  # Ajustar la velocidad de carga
            new_width = 200 + (progress * 4)
            self.splash_canvas.coords(self.loading_progress, 200, 450, new_width, 470)
            self.splash_canvas.itemconfig(self.percentage_text, text=f"{progress}%")
            self.root.after(50, self.update_loading_bar, progress)  # Ajustar el tiempo de espera
        else:
            # Transicionar al login cuando la barra de carga llegue al 100%
            self.splash_canvas.destroy()
            self.show_login_screen()

    def show_login_screen(self):
        # Marco principal con fondo blanco
        self.main_frame = tk.Frame(self.root, bg="white")
        self.main_frame.pack(expand=True, fill='both')

        # Título principal
        self.title_label = tk.Label(
            self.main_frame,
            text="¿Quién está iniciando sesión?",
            font=("Helvetica", 24, "bold"),
            bg="white"
        )
        self.title_label.pack(pady=40)

        # Frame para perfiles
        self.profiles_frame = tk.Frame(self.main_frame, bg="white")
        self.profiles_frame.pack(expand=True)

        # Lista para almacenar los frames de perfiles
        self.profile_widgets = []

        # Cargar perfiles
        self.cargar_perfiles()

        # Frame para ingreso de contraseña (inicialmente oculto)
        self.password_frame = tk.Frame(self.main_frame, bg="white")

        self.selected_user_label = tk.Label(
            self.password_frame,
            text="",
            font=("Helvetica", 18, "bold"),
            bg="white"
        )
        self.selected_user_label.pack(pady=20)

        self.entry_password = tk.Entry(
            self.password_frame,
            show="•",
            font=("Helvetica", 14),
            width=20
        )
        self.entry_password.pack(pady=10)

        self.login_button = tk.Button(
            self.password_frame,
            text="Iniciar Sesión",
            command=self.login,
            font=("Helvetica", 12),
            bg="#e0e0e0",
            width=15,
            relief="flat"
        )
        self.login_button.pack(pady=10)

        self.pin_button = tk.Button(
            self.password_frame,
            text="Usar PIN",
            command=self.open_pin_login,
            font=("Helvetica", 12),
            bg="#e0e0e0",
            width=15,
            relief="flat"
        )
        self.pin_button.pack(pady=10)

        self.back_button = tk.Button(
            self.password_frame,
            text="Volver",
            command=self.show_profiles,
            font=("Helvetica", 12),
            bg="white",
            fg="gray",
            border=0
        )
        self.back_button.pack(pady=5)

        # Mensaje de error
        self.error_label = tk.Label(
            self.password_frame,
            text="",
            fg="red",
            bg="white",
            font=("Helvetica", 10)
        )
        self.error_label.pack(pady=5)

    def open_pin_login(self):
        PinLockWindow(self.root, self.login_with_pin, self.selected_username)

    def show_password_login(self):
        if hasattr(self, 'pin_window') and self.pin_window.winfo_exists():
            self.pin_window.destroy()
        self.password_frame.pack(expand=True)

    def create_profile_widget(self, username, foto_blob, row, col):
        # Frame para cada perfil
        profile_frame = tk.Frame(
            self.profiles_frame,
            bg="white",
            width=150,
            height=150
        )
        profile_frame.grid(row=row, column=col, padx=20, pady=20)
        profile_frame.grid_propagate(False)

        # Avatar (círculo gris)
        canvas = tk.Canvas(
            profile_frame,
            width=100,
            height=100,
            bg="white",
            highlightthickness=0
        )
        canvas.pack(pady=(10,5))

        if foto_blob:
            img = Image.open(io.BytesIO(foto_blob))
            img = img.resize((100, 100), Image.Resampling.LANCZOS)
            img = ImageTk.PhotoImage(img)
            canvas.create_image(50, 50, image=img)
            canvas.image = img
        else:
            # Dibujar un avatar predeterminado más elegante
            canvas.create_oval(5, 5, 95, 95, fill="#d3d3d3", outline="#d3d3d3")
            canvas.create_oval(25, 20, 75, 70, fill="#a6a6a6", outline="#a6a6a6")  # Cabeza
            canvas.create_polygon(50, 70, 30, 100, 70, 100, fill="#a6a6a6", outline="#a6a6a6")  # Cuerpo

        # Nombre de usuario
        username_label = tk.Label(
            profile_frame,
            text=username,
            font=("Helvetica", 12),
            bg="white"
        )
        username_label.pack()

        # Hacer el perfil clickeable
        for widget in [canvas, username_label]:
            widget.bind('<Button-1>', lambda e, u=username: self.select_profile(u))

        profile_frame.bind('<Enter>', lambda e: profile_frame.configure(cursor="hand2"))
        profile_frame.bind('<Leave>', lambda e: profile_frame.configure(cursor=""))

        return profile_frame

    def cargar_perfiles(self):
        usuarios = obtener_usuarios_admins()
        row = 0
        col = 0
        max_cols = 4

        for username, foto_blob in usuarios:
            profile_widget = self.create_profile_widget(username, foto_blob, row, col)
            self.profile_widgets.append(profile_widget)

            col += 1
            if col >= max_cols:
                col = 0
                row += 1

    def select_profile(self, username):
        self.profiles_frame.pack_forget()
        self.selected_user_label.config(text=username)
        self.selected_username = username
        self.password_frame.pack(expand=True)
        self.entry_password.focus()

    def show_profiles(self):
        self.password_frame.pack_forget()
        self.entry_password.delete(0, tk.END)
        self.error_label.config(text="")

        # Limpiar los widgets de perfiles anteriores
        for widget in self.profile_widgets:
            widget.destroy()
        self.profile_widgets.clear()

        # Recargar perfiles
        self.cargar_perfiles()

        self.profiles_frame.pack(expand=True)

    def login(self):
        password = self.entry_password.get()

        if not password:
            self.error_label.config(text="Por favor ingrese su contraseña")
            return

        try:
            rol = iniciar_sesion(self.selected_username, password, self.root, self)

            if rol is not None:
                self.root.withdraw()
                if self.menu_window is None or not self.menu_window.winfo_exists():
                    self.menu_window = desplegar_menu(self.root, rol, self.selected_username, self)
                self.entry_password.delete(0, tk.END)
            else:
                self.error_label.config(text="Contraseña incorrecta")

        except Exception as e:
            self.error_label.config(text="Error al iniciar sesión")
            print(f"Error de inicio de sesión: {str(e)}")

    def login_with_pin(self, pin):
        try:
            rol = iniciar_sesion_con_pin(self.selected_username, pin, self.root, self)

            if rol is not None:
                self.root.withdraw()
                if self.menu_window is None or not self.menu_window.winfo_exists():
                    self.menu_window = desplegar_menu(self.root, rol, self.selected_username, self)
            else:
                self.error_label.config(text="PIN incorrecto o no configurado. El PIN debe tener 4 dígitos.")

        except Exception as e:
            self.error_label.config(text="Error al iniciar sesión")
            print(f"Error de inicio de sesión: {str(e)}")
