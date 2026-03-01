import customtkinter as Ctk
from tkinter import ttk
from Conexion import Conectar
from tkinter import messagebox
from datetime import date
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg






#FORMULARIO PRESTAMO

def abrir_Prestamo():
    VentanaPrestamo = Ctk.CTkToplevel()
    VentanaPrestamo.title("Inventario de libros")
    VentanaPrestamo.geometry("500x200")
    VentanaPrestamo.attributes('-topmost', True)
    Ctk.CTkLabel(VentanaPrestamo, text="PRESTAMO DE LIBRO").pack()

    LblUsuario = Ctk.CTkLabel(VentanaPrestamo, text=" Usuario :", text_color="white",
                                 corner_radius=50, fg_color="#001D9D", bg_color="transparent", anchor="center")
    LblUsuario.place(x=20, y=40)

    EtyUsuario = Ctk.CTkEntry(VentanaPrestamo, placeholder_text="Usuario", corner_radius=50,
                               border_width=1, border_color="#FFFFFF", fg_color="#000000", text_color="white", placeholder_text_color="gray")
    EtyUsuario.place(x=110, y=40)

    EtyID = Ctk.CTkEntry(VentanaPrestamo, placeholder_text="ID", corner_radius=50, width=80, state='disable',
                               border_width=1, border_color="#FFFFFF", fg_color="#000000", text_color="white", placeholder_text_color="white")
    EtyID.place(x=250, y=40)

    LblPrestamo = Ctk.CTkLabel(VentanaPrestamo, text=" Libro :", text_color="white", width=80,
                                 corner_radius=50, fg_color="#001D9D", bg_color="transparent", anchor="center")
    LblPrestamo.place(x=20, y=90)

    Etyprestamo = Ctk.CTkEntry(VentanaPrestamo, placeholder_text="Libro :", corner_radius=50,
                               border_width=1, border_color="#FFFFFF", fg_color="#000000", text_color="white", placeholder_text_color="gray")
    Etyprestamo.place(x=110, y=90)

    EtyIDLibro = Ctk.CTkEntry(VentanaPrestamo, placeholder_text="ID libro", corner_radius=50, width=80, state='disable',
                               border_width=1, border_color="#FFFFFF", fg_color="#000000", text_color="white", placeholder_text_color="white")
    EtyIDLibro.place(x=250, y=90)

    def generar_prestamo():
        id_usuario = EtyID.get()
        id_libro = EtyIDLibro.get()
        fecha_prestamo = date.today()
        id_estado = 2  # estado 'Prestado'

        if not id_usuario or not id_libro:
            messagebox.showwarning("Campos vacíos", "Debe seleccionar un usuario y un libro.")
            return

        try:
            conexion = Conectar()
            cursor = conexion.cursor()
            # Insertar en la tabla Prestamo
            consulta = """
                INSERT INTO dbo.Prestamo (idUsuario, idEstado, fechaPrestamo, fechaDevolucion)
                VALUES (?, ?, ?, NULL)
            """
            cursor.execute(consulta, (id_usuario, id_estado, fecha_prestamo))
            conexion.commit()

            messagebox.showinfo("Éxito", "✅ Préstamo generado correctamente.")
            conexion.close()
            VentanaPrestamo.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"Ocurrió un error al generar el préstamo:\n{e}")

    BtnCerrarNuevaVentana = Ctk.CTkButton(
        VentanaPrestamo, text="Cerrar", fg_color="#026D75",
        hover_color="#A41010", text_color="white",
        command=VentanaPrestamo.destroy
    )

    BtnGuardar = Ctk.CTkButton(
        VentanaPrestamo, text="Generar prestamo", fg_color="#026D75",
        hover_color="#007712", text_color="white", command=generar_prestamo
    )

    #------------------------------------------------------------------------------------------------------------------------------

    def abrir_selector_usuarios():
        VentanaUsuarios = Ctk.CTkToplevel()
        VentanaUsuarios.title("Seleccionar usuario")
        VentanaUsuarios.geometry("400x300")
        VentanaUsuarios.attributes('-topmost', True)

        Ctk.CTkLabel(VentanaUsuarios, text="Selecciona un usuario").pack(pady=5)

        #Frame principal ---
        frame = Ctk.CTkFrame(VentanaUsuarios)
        frame.pack(padx=10, pady=10, fill="both", expand=True)

        #Entry de búsqueda ---
        busqueda = Ctk.CTkEntry(frame, placeholder_text="Buscar usuario...", width=200)
        busqueda.grid(row=0, column=0, padx=5, pady=5)

        #Treeview ---
        tree = ttk.Treeview(frame, columns=("ID", "Usuario"), show="headings", height=8)
        tree.heading("ID", text="ID")
        tree.heading("Usuario", text="Usuario")
        tree.column("ID", width=60, anchor="center")
        tree.column("Usuario", width=280)
        tree.grid(row=1, column=0, columnspan=2, padx=5, pady=5, sticky="nsew")

        #Cargar usuarios desde la base de datos
        def cargar_usuarios():
            try:
                conexion = Conectar()
                cursor = conexion.cursor()
                cursor.execute("SELECT idUsuario, nombre + ' ' + apellido AS nombreCompleto FROM dbo.Usuario")
                usuarios = cursor.fetchall()
                for usuario in usuarios:
                    tree.insert("", "end", values=(usuario[0], usuario[1]))
                conexion.close()
            except Exception as e:
                print("Error al cargar usuarios:", e)

        cargar_usuarios()

        #Filtrar usuarios
        def filtrar_usuarios():
            valor = busqueda.get().lower()
            for i in tree.get_children():
                tree.delete(i)
            try:
                conexion = Conectar()
                cursor = conexion.cursor()
                consulta = """
                    SELECT idUsuario, nombre + ' ' + apellido AS nombreCompleto
                    FROM dbo.Usuario
                    WHERE LOWER(nombre) LIKE ? OR LOWER(apellido) LIKE ? OR CAST(idUsuario AS VARCHAR) LIKE ?
                """
                cursor.execute(consulta, f"%{valor}%", f"%{valor}%", f"%{valor}%")
                usuarios_filtrados = cursor.fetchall()
                for usuario in usuarios_filtrados:
                    tree.insert("", "end", values=(usuario[0], usuario[1]))
                conexion.close()
            except Exception as e:
                print("Error en búsqueda:", e)

        BtnBuscar = Ctk.CTkButton(frame, text="Buscar", width=80, command=filtrar_usuarios)
        BtnBuscar.grid(row=0, column=1, padx=5, pady=5)

        #EVENTO DOBLE CLICK PARA CARGAR USUARIOS A ENTRYS
        def seleccionar_usuario(event):
            item = tree.selection()
            if item:
                valores = tree.item(item, "values")
                id_usuario, nombre_usuario = valores[0], valores[1]

                EtyID.configure(state="normal")
                EtyID.delete(0, "end")
                EtyID.insert(0, id_usuario)
                EtyID.configure(state="disabled")

                EtyUsuario.delete(0, "end")
                EtyUsuario.insert(0, nombre_usuario)

                VentanaUsuarios.destroy()

        tree.bind("<Double-1>", seleccionar_usuario)

    BtnBuscarUsuario = Ctk.CTkButton(
        VentanaPrestamo, text="Buscar usuario", fg_color="#0B4FAF",
        hover_color="#007712", text_color="white",
        command=abrir_selector_usuarios
    )
    #SELECCIONAR LIBRO
    def abrir_selector_libros():
        VentanaLibros = Ctk.CTkToplevel()
        VentanaLibros.title("Seleccionar libro")
        VentanaLibros.geometry("400x300")
        VentanaLibros.attributes('-topmost', True)

        Ctk.CTkLabel(VentanaLibros, text="Selecciona un libro").pack(pady=5)

        frame = Ctk.CTkFrame(VentanaLibros)
        frame.pack(padx=10, pady=10, fill="both", expand=True)

        #Entry búsqueda ---
        busqueda_libro = Ctk.CTkEntry(frame, placeholder_text="Buscar libro...", width=200)
        busqueda_libro.grid(row=0, column=0, padx=5, pady=5)

        #Treeview ---
        tree = ttk.Treeview(frame, columns=("ID", "Título"), show="headings", height=8)
        tree.heading("ID", text="ID")
        tree.heading("Título", text="Título")
        tree.column("ID", width=60, anchor="center")
        tree.column("Título", width=280)
        tree.grid(row=1, column=0, columnspan=2, padx=5, pady=5, sticky="nsew")

        #Función para cargar libros ---
        def cargar_libros():
            try:
                conexion = Conectar()
                cursor = conexion.cursor()
                cursor.execute("SELECT idLibro, titulo FROM dbo.Libro")
                libros = cursor.fetchall()
                for libro in libros:
                    tree.insert("", "end", values=(libro[0], libro[1]))
                conexion.close()
            except Exception as e:
                print(" Error al cargar libros:", e)

        cargar_libros()

        #Función para filtrar libros ---
        def filtrar_libros():
            valor = busqueda_libro.get()
            for i in tree.get_children():
                tree.delete(i)
            try:
                conexion = Conectar()
                cursor = conexion.cursor()
                consulta = """
                    SELECT idLibro, titulo
                    FROM dbo.Libro
                    WHERE titulo LIKE ? OR CAST(idLibro AS VARCHAR) LIKE ?
                """
                cursor.execute(consulta, f"%{valor}%", f"%{valor}%")
                libros_filtrados = cursor.fetchall()
                for libro in libros_filtrados:
                    tree.insert("", "end", values=(libro[0], libro[1]))
                conexion.close()
            except Exception as e:
                print(" Error en búsqueda de libros:", e)

        BtnBuscarL = Ctk.CTkButton(frame, text="Buscar", width=80, command=filtrar_libros)
        BtnBuscarL.grid(row=0, column=1, padx=5, pady=5)

        # Doble clic para seleccionar ---
        def seleccionar_libro(event):
            item = tree.selection()
            if item:
                valores = tree.item(item, "values")
                id_libro, titulo = valores[0], valores[1]
                EtyIDLibro.configure(state="normal")
                EtyIDLibro.delete(0, "end")
                EtyIDLibro.insert(0, id_libro)
                EtyIDLibro.configure(state="disabled")

                Etyprestamo.delete(0, "end")
                Etyprestamo.insert(0, titulo)

                VentanaLibros.destroy()

        tree.bind("<Double-1>", seleccionar_libro)

    BtnBuscarLibro = Ctk.CTkButton(
        VentanaPrestamo, text="Buscar libro", fg_color="#0B4FAF",
        hover_color="#007712", text_color="white",
        command=abrir_selector_libros
    )
        #Botones
    BtnBuscarUsuario.place(x=350, y=40)
    BtnBuscarLibro.place(x=350, y=90)
    BtnGuardar.place(x=180, y=125)
    BtnCerrarNuevaVentana.place(x=180, y=160)





#GRAFICO LIBROS MAS PRESTADOS-------------------------------------------------------------------------------------------------------------

def abrir_vendidos(): 
    ventana_vendidos = Ctk.CTkToplevel()
    ventana_vendidos.title("Libros más prestados")
    ventana_vendidos.geometry("1000x650")
    ventana_vendidos.attributes('-topmost', True)

    Ctk.CTkLabel(
        ventana_vendidos,
        text="Gráfico: Top 5 Libros Más Prestados",
        font=("Arial", 20)
    ).pack(pady=10)

    try:
        conn = Conectar()
        cursor = conn.cursor()

        # CONSULTA SQL
        cursor.execute("""
            SELECT TOP 5 
                L.titulo,
                COUNT(D.idLibro) AS vecesPrestado
            FROM detallePrestamo D
            INNER JOIN Libro L ON L.idLibro = D.idLibro
            GROUP BY L.titulo
            ORDER BY vecesPrestado DESC;
        """)

        datos = cursor.fetchall()
        conn.close()

        libros = [fila[0] for fila in datos]
        prestamos = [fila[1] for fila in datos]

        if len(libros) == 0:
            Ctk.CTkLabel(
                ventana_vendidos,
                text="No hay préstamos registrados.",
                text_color="red"
            ).pack(pady=20)
            return

    except Exception as e:
        Ctk.CTkLabel(
            ventana_vendidos,
            text=f"Error al obtener datos:\n{e}",
            text_color="red"
        ).pack(pady=20)
        return

    #CONFIGURACIÓN DEL GRÁFICO    
    fig, ax = plt.subplots(figsize=(12, 6))

    barras = ax.bar(libros, prestamos)

    ax.set_title("Top 5 Libros Más Prestados", fontsize=18)
    ax.set_ylabel("Cantidad de préstamos")
    ax.set_xlabel("Libros")

    plt.xticks(rotation=45, ha='right')

    # NUMEROS ENCIMA DE CADA BARRA
    for barra in barras:
        altura = barra.get_height()
        ax.text(
            barra.get_x() + barra.get_width() / 2,
            altura + 0.2,
            str(altura),
            ha='center',
            va='bottom',
            fontsize=11,
            fontweight='bold'
        )

    plt.tight_layout()

    canvas = FigureCanvasTkAgg(fig, master=ventana_vendidos)
    canvas.draw()
    canvas.get_tk_widget().pack(pady=10)

    Ctk.CTkButton(
        ventana_vendidos, 
        text="Cerrar",
        fg_color="#026D75", 
        hover_color="#A41010",
        text_color="white",
        command=ventana_vendidos.destroy
    ).pack(pady=10)






#GRAFICO AUTORES MAS PRESTADOS------------------------------------------------------------------------------------------------------------

def TopAutores():
    ventana_vendidos = Ctk.CTkToplevel()
    ventana_vendidos.title("Autores más prestados")
    ventana_vendidos.geometry("1000x650")
    ventana_vendidos.attributes('-topmost', True)

    Ctk.CTkLabel(
        ventana_vendidos,
        text="Gráfico: Top 5 Autores Más Prestados",
        font=("Arial", 20)
    ).pack(pady=10)

    try:
        conn = Conectar()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT TOP 5 
                A.nombreAutor,
                COUNT(D.idLibro) AS vecesPrestado
            FROM detallePrestamo D
            INNER JOIN Libro L ON L.idLibro = D.idLibro
            INNER JOIN Autor A ON A.idAutor = L.idAutor
            GROUP BY A.nombreAutor
            ORDER BY vecesPrestado DESC;
        """)

        datos = cursor.fetchall()
        conn.close()

        autores = [fila[0] for fila in datos]
        prestamos = [fila[1] for fila in datos]

        if len(autores) == 0:
            Ctk.CTkLabel(
                ventana_vendidos,
                text="No hay préstamos registrados.",
                text_color="red"
            ).pack(pady=20)
            return

    except Exception as e:
        Ctk.CTkLabel(
            ventana_vendidos,
            text=f"Error al obtener datos:\n{e}",
            text_color="red"
        ).pack(pady=20)
        return

    #GRÁFICO
    fig, ax = plt.subplots(figsize=(12, 6))

    barras = ax.bar(autores, prestamos)

    ax.set_title("Top 5 Autores Más Prestados", fontsize=18)
    ax.set_ylabel("Cantidad de préstamos")
    ax.set_xlabel("Autores")

    # Rotar los nombres para que sean legibles
    plt.xticks(rotation=45, ha='right')

    # Etiquetas encima de cada barra
    for barra in barras:
        altura = barra.get_height()
        ax.text(
            barra.get_x() + barra.get_width() / 2,
            altura + 0.2,
            str(altura),
            ha='center',
            va='bottom',
            fontsize=11,
            fontweight='bold'
        )

    plt.tight_layout()

    canvas = FigureCanvasTkAgg(fig, master=ventana_vendidos)
    canvas.draw()
    canvas.get_tk_widget().pack(pady=10)

    Ctk.CTkButton(
        ventana_vendidos,
        text="Cerrar",
        fg_color="#026D75",
        hover_color="#A41010",
        text_color="white",
        command=ventana_vendidos.destroy
    ).pack(pady=10)





#CARGAR LIBROS A TREEVIEW-----------------------------------------------------------------------------------------------------

def cargar_libros(treeview):
    conexion = Conectar()
    if conexion is None:
        return
    cursor = conexion.cursor()
    try:
        consulta = """
            SELECT L.idLibro, L.titulo, L.ISBN, C.nombreCategoria
            FROM dbo.Libro L
            INNER JOIN dbo.Categoria C ON L.idCategoria = C.idCategoria
        """
        cursor.execute(consulta)
        registros = cursor.fetchall()

        # Limpiar Treeview
        for item in treeview.get_children():
            treeview.delete(item)

        # Insertar datos
        for libro in registros:
            valores = tuple(str(campo).strip(" ,()'") if campo is not None else "" for campo in libro)
            treeview.insert("", "end", values=valores)

    except Exception as e:
        messagebox.showerror("Error", f"Error al cargar libros:\n{e}")
    finally:
        conexion.close()




#FUNCION PARA AGREGAR LIBRO--------------------------------------------------------------------------------------

#AGREGAR LIBRO
def agregar_libro(titulo, isbn, categoria, treeview):
    conexion = Conectar()
    cursor = conexion.cursor()
    try:
        if not (titulo and isbn and categoria):
            messagebox.showwarning("Advertencia", "Por favor complete todos los campos.")
            return

        # Buscar o crear categoría
        cursor.execute("SELECT idCategoria FROM Categoria WHERE nombreCategoria = ?", (categoria,))
        categoria_id = cursor.fetchone()
        if not categoria_id:
            cursor.execute("INSERT INTO Categoria (nombreCategoria) VALUES (?)", (categoria,))
            conexion.commit()
            cursor.execute("SELECT idCategoria FROM Categoria WHERE nombreCategoria = ?", (categoria,))
            categoria_id = cursor.fetchone()

        cursor.execute("""
            INSERT INTO Libro (titulo, ISBN, idCategoria, idAutor, cantidad)
            VALUES (?, ?, ?, 1, 1)
        """, (titulo, isbn, categoria_id[0]))
        conexion.commit()

        messagebox.showinfo("Éxito", "Libro agregado correctamente.")
        cargar_libros(treeview)
    except Exception as e:
        messagebox.showerror("Error", f"No se pudo agregar el libro:\n{e}")
    finally:
        conexion.close()






# FUNCION MODIFICAR LIBRO -----------------------------------------------------------------------------------------------
def modificar_libro(id_libro, titulo, isbn, categoria, treeview):
    conexion = Conectar()
    cursor = conexion.cursor()
    try:
        if not id_libro:
            messagebox.showwarning("Advertencia", "Seleccione un libro para modificar.")
            return

        cursor.execute("SELECT idCategoria FROM Categoria WHERE nombreCategoria = ?", (categoria,))
        categoria_id = cursor.fetchone()
        if not categoria_id:
            cursor.execute("INSERT INTO Categoria (nombreCategoria) VALUES (?)", (categoria,))
            conexion.commit()
            cursor.execute("SELECT idCategoria FROM Categoria WHERE nombreCategoria = ?", (categoria,))
            categoria_id = cursor.fetchone()

        cursor.execute("""
            UPDATE Libro
            SET titulo = ?, ISBN = ?, idCategoria = ?
            WHERE idLibro = ?
        """, (titulo, isbn, categoria_id[0], id_libro))
        conexion.commit()

        messagebox.showinfo("Éxito", "Libro modificado correctamente.")
        cargar_libros(treeview)
    except Exception as e:
        messagebox.showerror("Error", f"No se pudo modificar el libro:\n{e}")
    finally:
        conexion.close()





# FUNCION ELIMINAR LIBRO --------------------------------------------------------------------------------------
def eliminar_libro(id_libro, treeview):
    conexion = Conectar()
    cursor = conexion.cursor()
    try:
        if not id_libro:
            messagebox.showwarning("Advertencia", "Seleccione un libro para eliminar.")
            return

        if not messagebox.askyesno("Confirmar", "¿Seguro que desea eliminar este libro?"):
            return

        cursor.execute("DELETE FROM Libro WHERE idLibro = ?", (id_libro,))
        conexion.commit()

        messagebox.showinfo("Éxito", "Libro eliminado correctamente.")
        cargar_libros(treeview)
    except Exception as e:
        messagebox.showerror("Error", f"No se pudo eliminar el libro:\n{e}")
    finally:
        conexion.close()







#FUNCION PARA CREAR NUEVO USUARIO-----------------------------------------------------------------------------------------------------------

def CrearUsuario():
    VentanaUsuario = Ctk.CTkToplevel()
    VentanaUsuario.title("Crear nuevo usuario")
    VentanaUsuario.geometry("550x300")
    VentanaUsuario.attributes('-topmost', True)
    Ctk.CTkLabel(VentanaUsuario, text="Crear nuevo usuario").pack()

    # VALIDACIONES DE ENTRYS

    def validar_dui(texto):
        if texto == "":
            return True

        if not all(c.isdigit() or c == "-" for c in texto):
            return False

        if len(texto) > 10:
            return False

        # Agregar guion automáticamente después de 8 dígitos Para el DUI
        if len(texto) == 8 and "-" not in texto:
            EtyDUI.insert(8, "-")

        if "-" in texto and texto.index("-") != 8:
            return False

        return True

    def validar_telefono(texto):
        if texto == "":
            return True

        if not all(c.isdigit() or c == "-" for c in texto):
            return False

        if len(texto) > 9:
            return False

        # Agregar guion automáticamente después de 5 dígitos para numero de telefono
        if len(texto) == 5 and "-" not in texto:
            EtyTelefono.insert(5, "-")

        if "-" in texto and texto.index("-") != 5:
            return False

        return True

    # Registrar validaciones
    vcmd_dui = VentanaUsuario.register(validar_dui)
    vcmd_tel = VentanaUsuario.register(validar_telefono)

    # CAMPOS DE TEXTO

    LblNombre = Ctk.CTkLabel(VentanaUsuario, text="Nombre:", text_color="white",
                             corner_radius=50, fg_color="#001D9D")
    LblNombre.place(x=20, y=40)

    EtyNombre = Ctk.CTkEntry(VentanaUsuario, placeholder_text="Nombre...", corner_radius=50,
                             border_width=1, border_color="#FFFFFF", fg_color="#000000",
                             text_color="white", placeholder_text_color="#757575")
    EtyNombre.place(x=105, y=40)

    LblApellido = Ctk.CTkLabel(VentanaUsuario, text="Apellido:", text_color="white",
                               corner_radius=50, fg_color="#001D9D")
    LblApellido.place(x=270, y=40)

    EtyApellido = Ctk.CTkEntry(VentanaUsuario, placeholder_text="Apellido...", corner_radius=50,
                               border_width=1, border_color="#FFFFFF", fg_color="#000000",
                               text_color="white", placeholder_text_color="#757575")
    EtyApellido.place(x=350, y=40)

    LblDUI = Ctk.CTkLabel(VentanaUsuario, text="DUI:", text_color="white",
                          corner_radius=50, fg_color="#001D9D")
    LblDUI.place(x=20, y=90)

    # ENTRY DUI CON VALIDACIÓN
    EtyDUI = Ctk.CTkEntry(
        VentanaUsuario, placeholder_text="00000000-0", corner_radius=50,
        border_width=1, border_color="#FFFFFF", fg_color="#000000",
        text_color="white", placeholder_text_color="#757575",
        validate="key", validatecommand=(vcmd_dui, "%P")
    )
    EtyDUI.place(x=105, y=90)

    LblDireccion = Ctk.CTkLabel(VentanaUsuario, text="Dirección:", text_color="white",
                                corner_radius=50, fg_color="#001D9D")
    LblDireccion.place(x=260, y=90)

    EtyDireccion = Ctk.CTkEntry(
        VentanaUsuario, placeholder_text="Dirección...", corner_radius=50,
        border_width=1, border_color="#FFFFFF", fg_color="#000000",
        text_color="white", placeholder_text_color="#757575", width=160
    )
    EtyDireccion.place(x=350, y=90)

    LblTelefono = Ctk.CTkLabel(VentanaUsuario, text="Teléfono:", text_color="white",
                               corner_radius=50, fg_color="#001D9D")
    LblTelefono.place(x=20, y=140)

    # ENTRY TELÉFONO CON VALIDACIÓN
    EtyTelefono = Ctk.CTkEntry(
        VentanaUsuario, placeholder_text="0000-0000", corner_radius=50,
        border_width=1, border_color="#FFFFFF", fg_color="#000000",
        text_color="white", placeholder_text_color="#757575",
        validate="key", validatecommand=(vcmd_tel, "%P")
    )
    EtyTelefono.place(x=105, y=140)

    LblCorreo = Ctk.CTkLabel(VentanaUsuario, text="Correo:", text_color="white",
                             corner_radius=50, fg_color="#001D9D")
    LblCorreo.place(x=270, y=140)

    EtyCorreo = Ctk.CTkEntry(
        VentanaUsuario, placeholder_text="correo@example.com", corner_radius=50,
        border_width=1, border_color="#FFFFFF", fg_color="#000000",
        text_color="white", placeholder_text_color="#757575", width=160
    )
    EtyCorreo.place(x=350, y=140)

    # FUNCIÓN GUARDAR

    def GuardarUsuario():
        nombre = EtyNombre.get()
        apellido = EtyApellido.get()
        dui = EtyDUI.get()
        direccion = EtyDireccion.get()
        telefono = EtyTelefono.get()
        correo = EtyCorreo.get()

        if not nombre or not apellido or not dui:
            messagebox.showwarning("Campos vacíos", "Nombre, apellido y DUI son obligatorios.")
            return

        try:
            conexion = Conectar()
            cursor = conexion.cursor()
            cursor.execute("""
                INSERT INTO Usuario (nombre, apellido, DUI, direccion, telefono, correo, fechaRegistro)
                VALUES (?, ?, ?, ?, ?, ?, GETDATE())
            """, (nombre, apellido, dui, direccion, telefono, correo))

            conexion.commit()
            conexion.close()

            messagebox.showinfo("Éxito", "Usuario registrado correctamente.")
            VentanaUsuario.destroy()

        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar: {e}")

    BtnGuardar = Ctk.CTkButton(
        VentanaUsuario, text="Crear usuario", fg_color="#026D75",
        hover_color="#007712", text_color="white", command=GuardarUsuario
    )
    BtnGuardar.place(x=180, y=200)

    BtnCerrarUsuario = Ctk.CTkButton(
        VentanaUsuario, text="Cerrar", fg_color="#026D75",
        hover_color="#A41010", text_color="white", command=VentanaUsuario.destroy
    )
    BtnCerrarUsuario.place(x=180, y=250)


def salir(app):
    app.destroy()