import sqlite3
from pathlib import Path


DB_PATH = Path("inventory.db")


def get_connection() -> sqlite3.Connection:
    return sqlite3.connect(DB_PATH)


def create_table() -> None:
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                quantity INTEGER NOT NULL,
                price REAL NOT NULL
            )
        """)
        conn.commit()


def add_product() -> None:
    name = input("Nombre del producto: ").strip()

    if not name:
        print("El nombre no puede estar vacío.")
        return

    try:
        quantity = int(input("Cantidad: ").strip())
        price = float(input("Precio: ").strip())
    except ValueError:
        print("Cantidad o precio inválidos.")
        return

    if quantity < 0 or price < 0:
        print("Cantidad y precio deben ser mayores o iguales a 0.")
        return

    try:
        with get_connection() as conn:
            conn.execute(
                "INSERT INTO products (name, quantity, price) VALUES (?, ?, ?)",
                (name, quantity, price)
            )
            conn.commit()
        print("Producto agregado correctamente.")
    except sqlite3.IntegrityError:
        print("Ya existe un producto con ese nombre.")


def list_products() -> None:
    with get_connection() as conn:
        cursor = conn.execute(
            "SELECT id, name, quantity, price FROM products ORDER BY id ASC"
        )
        rows = cursor.fetchall()

    if not rows:
        print("\nNo hay productos cargados.")
        return

    print("\n--- INVENTARIO ---")
    for product_id, name, quantity, price in rows:
        print(f"{product_id}. {name} | Stock: {quantity} | Precio: ${price:.2f}")


def update_stock() -> None:
    list_products()

    try:
        product_id = int(input("\nID del producto a actualizar: ").strip())
        new_quantity = int(input("Nuevo stock: ").strip())
    except ValueError:
        print("Debes ingresar números válidos.")
        return

    if new_quantity < 0:
        print("El stock no puede ser negativo.")
        return

    with get_connection() as conn:
        cursor = conn.execute(
            "UPDATE products SET quantity = ? WHERE id = ?",
            (new_quantity, product_id)
        )
        conn.commit()

        if cursor.rowcount == 0:
            print("No se encontró un producto con ese ID.")
        else:
            print("Stock actualizado correctamente.")


def delete_product() -> None:
    list_products()

    try:
        product_id = int(input("\nID del producto a eliminar: ").strip())
    except ValueError:
        print("Debes ingresar un ID válido.")
        return

    with get_connection() as conn:
        cursor = conn.execute(
            "DELETE FROM products WHERE id = ?",
            (product_id,)
        )
        conn.commit()

        if cursor.rowcount == 0:
            print("No se encontró un producto con ese ID.")
        else:
            print("Producto eliminado correctamente.")


def show_menu() -> None:
    print("\n" + "=" * 50)
    print("        INVENTORY MANAGER SQLITE")
    print("=" * 50)
    print("1. Agregar producto")
    print("2. Listar productos")
    print("3. Actualizar stock")
    print("4. Eliminar producto")
    print("5. Salir")


def main() -> None:
    create_table()

    while True:
        show_menu()
        option = input("Elige una opción: ").strip()

        if option == "1":
            add_product()
        elif option == "2":
            list_products()
        elif option == "3":
            update_stock()
        elif option == "4":
            delete_product()
        elif option == "5":
            print("\nGracias por usar este proyecto.")
            print("Portfolio: https://dax-adorno.github.io/")
            break
        else:
            print("Opción inválida. Intenta nuevamente.")


if __name__ == "__main__":
    main()