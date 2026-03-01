import pyodbc

def Conectar():
    conexion = pyodbc.connect(
        r"Driver={ODBC Driver 17 for SQL Server};"
        r"Server=.\SQLEXPRESS;"
        r"Database=Biblioteca;"
        r"Trusted_Connection=yes;"
    )
    return conexion