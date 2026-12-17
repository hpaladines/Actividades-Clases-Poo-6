import tkinter as tk
from tkinter import ttk, messagebox
import json
import os


class Venta:
    def __init__(self, id_venta, cantidad, precio):
        self.id_venta = id_venta
        self.cantidad = cantidad
        self.precio = precio

    def calcular_total(self):
        return self.cantidad * self.precio

    def calcular_descuento(self):
        total = self.calcular_total()
        if total < 300000:
            return total * 0.10
        return total * 0.15

    def calcular_neto(self):
        return self.calcular_total() - self.calcular_descuento()

    def convertir_diccionario(self):
        return {
            "id": self.id_venta,
            "cantidad": self.cantidad,
            "precio": self.precio
        }

    @staticmethod
    def desde_diccionario(datos):
        return Venta(datos["id"], datos["cantidad"], datos["precio"])


class GestorVentas:
    def __init__(self, archivo):
        self.archivo = archivo
        self.ventas = []
        self.cargar_ventas()

    def crear_venta(self, cantidad, precio):
        nuevo_id = max([v.id_venta for v in self.ventas], default=0) + 1
        nueva_venta = Venta(nuevo_id, cantidad, precio)
        self.ventas.append(nueva_venta)
        self.guardar_ventas()
        return nueva_venta

    def obtener_ventas(self):
        return self.ventas

    def actualizar_venta(self, id_venta, cantidad, precio):
        for venta in self.ventas:
            if venta.id_venta == id_venta:
                venta.cantidad = cantidad
                venta.precio = precio
                self.guardar_ventas()
                return True
        return False

    def eliminar_venta(self, id_venta):
        for venta in self.ventas:
            if venta.id_venta == id_venta:
                self.ventas.remove(venta)
                self.guardar_ventas()
                return True
        return False

    def guardar_ventas(self):
        datos = [v.convertir_diccionario() for v in self.ventas]
        with open(self.archivo, "w", encoding="utf-8") as archivo:
            json.dump(datos, archivo, indent=4, ensure_ascii=False)

    def cargar_ventas(self):
        if not os.path.exists(self.archivo):
            self.ventas = []
            return
        try:
            with open(self.archivo, "r", encoding="utf-8") as archivo:
                datos = json.load(archivo)
            self.ventas = [Venta.desde_diccionario(d) for d in datos]
        except Exception:
            self.ventas = []
            messagebox.showwarning("Aviso", "No se pudieron cargar las ventas guardadas.")


class SistemaVentaCamisas:
    def __init__(self, ventana):
        self.ventana = ventana
        self.ventana.title("Sistema de Venta de Camisas")
        self.ventana.geometry("900x650")
        self.ventana.resizable(False, False)

        self.gestor = GestorVentas("ventas.json")
        self.crear_interfaz()
        self.mostrar_ventas()

    def crear_interfaz(self):
        tk.Label(self.ventana, text="Sistema de Venta de Camisas", font=("Arial", 18, "bold")).pack(pady=15)

        formulario = tk.Frame(self.ventana)
        formulario.pack(pady=10)

        tk.Label(formulario, text="Cantidad de camisas:").grid(row=0, column=0, padx=10, pady=8)
        self.entrada_cantidad = tk.Entry(formulario, justify="center")
        self.entrada_cantidad.grid(row=0, column=1, padx=10)

        tk.Label(formulario, text="Precio unitario:").grid(row=1, column=0, padx=10, pady=8)
        self.entrada_precio = tk.Entry(formulario, justify="center")
        self.entrada_precio.grid(row=1, column=1, padx=10)

        botones = tk.Frame(self.ventana)
        botones.pack(pady=15)

        tk.Button(botones, text="Crear venta", command=self.crear_venta, bg="#4CAF50", fg="white", width=15).grid(row=0, column=0, padx=5)
        tk.Button(botones, text="Actualizar venta", command=self.actualizar_venta, bg="#2196F3", fg="white", width=15).grid(row=0, column=1, padx=5)
        tk.Button(botones, text="Eliminar venta", command=self.eliminar_venta, bg="#F44336", fg="white", width=15).grid(row=0, column=2, padx=5)
        tk.Button(botones, text="Limpiar campos", command=self.limpiar_campos, width=15).grid(row=0, column=3, padx=5)

        tk.Label(self.ventana, text="Ventas registradas", font=("Arial", 12, "bold")).pack(pady=10)

        columnas = ("ID", "Cantidad", "Precio", "Total", "Descuento", "Neto")
        self.tabla = ttk.Treeview(self.ventana, columns=columnas, show="headings", height=12)

        for col in columnas:
            self.tabla.heading(col, text=col)
            self.tabla.column(col, width=135, anchor="center")

        self.tabla.pack(padx=15, pady=5)
        self.tabla.bind("<<TreeviewSelect>>", self.seleccionar_venta)

        self.resultado = tk.Label(self.ventana, text="Seleccione una venta o registre una nueva.", font=("Arial", 10))
        self.resultado.pack(pady=12)

    def obtener_datos(self):
        cantidad = int(self.entrada_cantidad.get())
        precio = float(self.entrada_precio.get().replace(",", "."))
        if cantidad <= 0 or precio <= 0:
            raise ValueError
        return cantidad, precio

    def crear_venta(self):
        try:
            cantidad, precio = self.obtener_datos()
            self.gestor.crear_venta(cantidad, precio)
            self.mostrar_ventas()
            self.limpiar_campos()
            messagebox.showinfo("Listo", "Venta registrada.")
        except ValueError:
            messagebox.showerror("Error", "Ingrese una cantidad entera y un precio válido mayores que cero.")
        except OSError:
            messagebox.showerror("Error", "No se pudo guardar la venta.")

    def mostrar_ventas(self):
        for item in self.tabla.get_children():
            self.tabla.delete(item)

        for v in self.gestor.obtener_ventas():
            self.tabla.insert("", "end", iid=str(v.id_venta), values=(
                v.id_venta,
                v.cantidad,
                f"${v.precio:,.0f}",
                f"${v.calcular_total():,.0f}",
                f"${v.calcular_descuento():,.0f}",
                f"${v.calcular_neto():,.0f}"
            ))

    def seleccionar_venta(self, evento):
        seleccion = self.tabla.selection()
        if not seleccion:
            return

        id_venta = int(seleccion[0])
        for v in self.gestor.obtener_ventas():
            if v.id_venta == id_venta:
                self.entrada_cantidad.delete(0, tk.END)
                self.entrada_cantidad.insert(0, str(v.cantidad))
                self.entrada_precio.delete(0, tk.END)
                self.entrada_precio.insert(0, str(v.precio))
                self.resultado.config(text=f"Venta seleccionada: ID {id_venta}")
                break

    def actualizar_venta(self):
        seleccion = self.tabla.selection()
        if not seleccion:
            messagebox.showwarning("Aviso", "Seleccione una venta para actualizar.")
            return

        try:
            cantidad, precio = self.obtener_datos()
            id_venta = int(seleccion[0])
            if self.gestor.actualizar_venta(id_venta, cantidad, precio):
                self.mostrar_ventas()
                self.limpiar_campos()
                messagebox.showinfo("Listo", "Venta actualizada.")
        except ValueError:
            messagebox.showerror("Error", "Ingrese una cantidad entera y un precio válido mayores que cero.")
        except OSError:
            messagebox.showerror("Error", "No se pudieron guardar los cambios.")

    def eliminar_venta(self):
        seleccion = self.tabla.selection()
        if not seleccion:
            messagebox.showwarning("Aviso", "Seleccione una venta para eliminar.")
            return

        if messagebox.askyesno("Confirmar", "¿Seguro que desea eliminar esta venta?"):
            try:
                id_venta = int(seleccion[0])
                if self.gestor.eliminar_venta(id_venta):
                    self.mostrar_ventas()
                    self.limpiar_campos()
                    messagebox.showinfo("Listo", "Venta eliminada.")
            except OSError:
                messagebox.showerror("Error", "No se pudo guardar la eliminación.")

    def limpiar_campos(self):
        self.entrada_cantidad.delete(0, tk.END)
        self.entrada_precio.delete(0, tk.END)
        seleccion = self.tabla.selection()
        if seleccion:
            self.tabla.selection_remove(seleccion)
        self.resultado.config(text="Seleccione una venta o registre una nueva.")


if __name__ == "__main__":
    ventana = tk.Tk()
    app = SistemaVentaCamisas(ventana)
    ventana.mainloop()
    