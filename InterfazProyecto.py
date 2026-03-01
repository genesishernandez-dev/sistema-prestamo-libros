import customtkinter as Ctk
from tkinter import ttk
import Funciones
from PIL import Image
from Conexion import Conectar
from tkinter import messagebox




#FORMULARIO DE ADMINISTRACION DE BIBLIOTECA

def iniciar_app():
    app = Ctk.CTk()
    app.title("Biblioteca")
    app.geometry("700x550")
    app.resizable(False, False)

    Ctk.set_appearance_mode("dark")
    Ctk.set_default_color_theme("dark-blue")

    Estilo = ttk.Style()
    Estilo.theme_use("default")
    Estilo.configure("Treeview", background="#565656", foreground="white", fieldbackground="#9A9A9A")

    #Treeview
    tvLibro = ttk.Treeview(app, show="headings", style="Treeview")
    tvLibro['columns'] = ('ID', 'Titulo', 'ISBN', 'Categoria')
    tvLibro.heading('ID', text='Id')
    tvLibro.heading('Titulo', text='Titulo')
    tvLibro.heading('ISBN', text='ISBN')
    tvLibro.heading('Categoria', text='Categoria')

    tvLibro.column('ID', width=55)
    tvLibro.column('Titulo', width=220)
    tvLibro.column('ISBN', width=140)
    tvLibro.column('Categoria', width=120)

    tvLibro.place(x=50, y=250, width=800, height=200)

    #Labels y Entrys
    LblTitulo = Ctk.CTkLabel(app, text="BINAES", text_color="white", corner_radius=50,
                             width=200, font=("arial", 20, "bold"), fg_color="#001D9D")
    LblTitulo.place(x=350, y=5)

    Ctk.CTkLabel(app, text="ID :", text_color="white", corner_radius=50,
                 fg_color="#001D9D", anchor="center").place(x=30, y=50)
    Ctk.CTkLabel(app, text="Titulo :", text_color="white", corner_radius=50,
                 fg_color="#001D9D", anchor="center").place(x=250, y=50)
    Ctk.CTkLabel(app, text="ISBN :", text_color="white", corner_radius=50,
                 fg_color="#001D9D", anchor="center").place(x=30, y=100)
    Ctk.CTkLabel(app, text="Categoria :", text_color="white", corner_radius=50,
                 fg_color="#001D9D", anchor="center").place(x=270, y=100)

    EtyID = Ctk.CTkEntry(app, placeholder_text="ID", corner_radius=50, border_width=1,
                         border_color="#FFFFFF", fg_color="#000000", text_color="white", placeholder_text_color="gray")
    EtyID.place(x=90, y=50)

    EtyTitulo = Ctk.CTkEntry(app, width=300, placeholder_text="Titulo del libro", corner_radius=50,
                             border_width=1, border_color="#FFFFFF", fg_color="#000000",
                             text_color="white", placeholder_text_color="gray")
    EtyTitulo.place(x=325, y=50)

    EtyISBN = Ctk.CTkEntry(app, placeholder_text="ISBN", corner_radius=50, border_width=1,
                           border_color="#FFFFFF", fg_color="#000000", text_color="white",
                           placeholder_text_color="gray")
    EtyISBN.place(x=100, y=100)

    EtyCategoria = Ctk.CTkEntry(app, placeholder_text="Categoria", width=250, corner_radius=50,
                                border_width=1, border_color="#FFFFFF", fg_color="#000000",
                                text_color="white", placeholder_text_color="gray")
    EtyCategoria.place(x=370, y=100)

    #Función para cargar libros desde SQL
    def cargar_libros():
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
            for item in tvLibro.get_children():
                tvLibro.delete(item)

            # Insertar datos
            for libro in registros:
                valores_limpios = tuple(
                    str(campo).strip(" ,()'") if campo is not None else "" for campo in libro
                )
                tvLibro.insert("", "end", values=valores_limpios)

        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar libros:\n{e}")
        finally:
            conexion.close()

    #Evento doble clic ---
    def seleccionar_libro(event):
        seleccion = tvLibro.selection()
        if seleccion:
            valores = tvLibro.item(seleccion, "values")
            EtyID.delete(0, "end")
            EtyTitulo.delete(0, "end")
            EtyISBN.delete(0, "end")
            EtyCategoria.delete(0, "end")

            EtyID.insert(0, valores[0])
            EtyTitulo.insert(0, valores[1])
            EtyISBN.insert(0, valores[2])
            EtyCategoria.insert(0, valores[3])

    tvLibro.bind("<Double-1>", seleccionar_libro)

    #EtyPrecio = Ctk.CTkEntry(app, placeholder_text="$", corner_radius=50, border_width=1, border_color="#FFFFFF", fg_color="#000000", text_color="white", placeholder_text_color="gray")
    #EtyPrecio.place(x=750, y=50)

    
    #Botones
    BtnCargar = Ctk.CTkButton(app, text="Cargar Libros", fg_color="#026D75", hover_color="#001D9D",
                              text_color="white", corner_radius=50, command=cargar_libros)
    BtnCargar.place(x=500, y=500)

    #BtnGrafico = Ctk.CTkButton(app, text="Grafica inventario", corner_radius=50, fg_color="#026D75", hover_color="#A41010", text_color="white", command=Funciones.abrir_formulario, font=("arial", 14, "bold"))
    #BtnGrafico.place(x=300, y=500)

    #BtnGrafico2 = Ctk.CTkButton(app, text="Grafica Libros mas vendidos", corner_radius=50, fg_color="#026D75", hover_color="#A41010", text_color="white", font=("arial", 14, "bold"), command=Funciones.abrir_vendidos)
    #BtnGrafico2.place(x=50, y=500)

    #Frame

    Frame_botones = Ctk.CTkFrame(app, width=300, height=50, corner_radius=50, fg_color="#000000", border_color="#FFFFFF", border_width=1)
    Frame_botones.place(x=60, y=385)

    #botones dentro del frame

    Btn1 = Ctk.CTkButton(Frame_botones, text="Agregar", corner_radius=50, fg_color="#026D75",
                          command=lambda: Funciones.agregar_libro(EtyTitulo.get(), EtyISBN.get(), EtyCategoria.get(), tvLibro),
                          border_color="#FFFFFF", border_width=1, hover_color="#001D9D")
    Btn1.grid(row=0, column=0, padx=5, pady=15)

    Btn2 = Ctk.CTkButton(Frame_botones, text="Modificar", corner_radius=50, fg_color="#026D75",
                         command=lambda:Funciones.modificar_libro(EtyID.get(), EtyTitulo.get(),EtyISBN.get(), EtyCategoria.get(), tvLibro),
                         border_color="#FFFFFF", border_width=1, hover_color="#001D9D")
    Btn2.grid(row=0, column=1, padx=5, pady=15)

    Btn3 = Ctk.CTkButton(Frame_botones, text="Eliminar", corner_radius=50, fg_color="#026D75",
                         command=lambda: Funciones.eliminar_libro(EtyID.get(), tvLibro),
                         border_color="#FFFFFF", border_width=1, hover_color="#001D9D")
    Btn3.grid(row=0, column=2, padx=5)

    Btn4 = Ctk.CTkButton(Frame_botones, text="Cerrar", corner_radius=50, fg_color="#026D75", border_color="#FFFFFF", border_width=1, hover_color="#9D0000",command=lambda: Funciones.salir(app))
    Btn4.grid(row=0, column=3, padx=5)

    app.mainloop()




# FUNCION PARA INTERFAZ DE PORTADA

def PortadaInicio():
    Portada = Ctk.CTk()
    Portada.geometry("300x500")
    Portada.title("INICIO BIBLIOTECA")

    imagen = Ctk.CTkImage(light_image=Image.open("Fondo.jpg"), size=(300, 500))

    FondoLabel = Ctk.CTkLabel(Portada, image=imagen, text="")
    FondoLabel.place(x=0, y=0, relwidth=1, relheight=1)

    BtnCrearUser = Ctk.CTkButton(Portada, text="Crear Usuario", corner_radius=50,
                                 fg_color="#FFFFFF", hover_color="#FFF3F3",
                                 text_color="#000000", font=("arial", 14, "bold"),
                                 command=Funciones.CrearUsuario)
    BtnCrearUser.place(x=80, y=5)

    BtnPrestamo = Ctk.CTkButton(Portada, text="Prestamo de libro", corner_radius=50,
                                fg_color="#FFFFFF", hover_color="#FFF3F3",
                                  text_color="#000000", command=Funciones.abrir_Prestamo, font=("arial", 14, "bold"))
    BtnPrestamo.place(x=70, y=50)

    BtnAbrirFormulario = Ctk.CTkButton(
        Portada, text="Entrar a Biblioteca",
        fg_color="#FFFFFF", hover_color="#FFF3F3", text_color="#000000", border_width=0,
        font=("Arial", 14, "bold"),
        command=lambda:iniciar_app()  # Cierra portada y abre formulario
    )
    BtnAbrirFormulario.place(x=75, y=100)

    BtnGrafico = Ctk.CTkButton(Portada, text="Top 5 autores", corner_radius=50,
                                fg_color="#FFFFFF", hover_color="#FFF3F3",
                                  text_color="#000000", command=Funciones.TopAutores, font=("arial", 14, "bold"))
    BtnGrafico.place(x=70, y=150)

    BtnGrafico2 = Ctk.CTkButton(Portada, text="5 Libros mas vendidos", corner_radius=50,
                                 fg_color="#FFFFFF", hover_color="#FFF3F3", text_color="#000000", 
                                 font=("arial", 14, "bold"), command=Funciones.abrir_vendidos)
    BtnGrafico2.place(x=50, y=200)


    Portada.mainloop()