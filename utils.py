from productos_db import obtener_productos_con_menos_stock

def cargar_productos_con_menos_stock(treeview):
    productos = obtener_productos_con_menos_stock()
    for producto in productos:
        treeview.insert("", "end", values=producto)
