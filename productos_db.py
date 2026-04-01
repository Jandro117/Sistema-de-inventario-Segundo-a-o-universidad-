import pyodbc

# Configuración de la conexión a SQL Server
conn_str = 'DRIVER={SQL Server};SERVER=LAPTOP-KPTQ51RI\\SQLEXPRESS;DATABASE=nussenut;Trusted_Connection=yes'

def obtener_productos_con_menos_stock():
    conn = pyodbc.connect(conn_str)
    c = conn.cursor()

    c.execute('''SELECT TOP 10 nombre, cantidad FROM productos ORDER BY cantidad ASC''')
    productos = c.fetchall()

    conn.close()
    return productos

def actualizar_cantidad_producto(nombre, nueva_cantidad):
    conn = pyodbc.connect(conn_str)
    c = conn.cursor()

    c.execute('''UPDATE productos SET cantidad=? WHERE nombre=?''', (nueva_cantidad, nombre))
    conn.commit()
    conn.close()
