from flask import Flask, url_for, request, redirect, render_template, flash, get_flashed_messages, session
import sqlite3, requests, os, datetime
from werkzeug.security import check_password_hash, generate_password_hash
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)
app.secret_key=os.getenv('secreto')

def create_table():
    conexion = sqlite3.connect('database.db')
    cursor = conexion.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS usuarios(
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   nombre TEXT,
                   email TEXT UNIQUE,
                   password_hash TEXT,
                   fecha_registro DATE,
                   inicio_sesion DATE
                   )''')
    conexion.commit()
    conexion.close()
    conexion = sqlite3.connect('favoritos.db')
    cursor = conexion.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS favoritos(
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   email TEXT,
                   name TEXT,
                   image TEXT
                   )''')
    conexion.commit()
    conexion.close()

@app.route('/')
def inicio():
    return render_template('inicio.html')

@app.errorhandler(404)
def error_404(e):
    return render_template('404.html'), 404

@app.route('/dashboard')
def dashboard():
    if not session.get('email'):
        flash("Debes iniciar sesion")
        return redirect('/login')
    conexion = sqlite3.connect('database.db')
    cursor = conexion.cursor()
    cursor.execute('''SELECT fecha_registro, inicio_sesion FROM usuarios WHERE email =?''',(session['email'],))
    fechas = cursor.fetchone()
    if not fechas:
        conexion.close()
        flash("Error de fechas")
        return redirect('/login')
    conexion.close()
    return render_template('dashboard.html', fecha_registro=fechas[0], inicio_sesion=fechas[1])

#===REGISTRO===

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        nombre = request.form['nombre'].strip()
        email = request.form['email'].strip().lower()
        password = request.form['password'].strip()

        if not nombre or not email or not password:
            flash("Campos vacios")
            return redirect('/register')
        conexion = sqlite3.connect('database.db')
        cursor = conexion.cursor()
        cursor.execute('''SELECT * FROM usuarios WHERE email=?''', (email,))
        usuario_registrado = cursor.fetchone()
        if usuario_registrado:
            flash('Usuario previamente registrado')
            conexion.close()
            return redirect('/register')
        
        fecha_registro = datetime.datetime.now()
        inicio_sesion = ""

        password_hash = generate_password_hash(password)

        cursor.execute('''INSERT INTO usuarios(nombre, email, password_hash, fecha_registro, inicio_sesion) VALUES(?,?,?,?,?)''',
                       (nombre, email, password_hash, fecha_registro, inicio_sesion)
                       )
        conexion.commit()
        conexion.close()
        flash("Registro exitoso")
        session['nombre'] = nombre
        session['email'] = email
        return redirect('/dashboard')

    return render_template('register.html')   

#===LOGIN=== 
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email'].strip().lower()
        password = request.form['password'].strip()

        if  not email or not password:
            flash("Campos vacios")
            return redirect('/login')
        
        conexion = sqlite3.connect('database.db')
        cursor = conexion.cursor()
        cursor.execute('''SELECT * FROM usuarios WHERE email=?''', (email,))
        usuario_registrado = cursor.fetchone()

        if not usuario_registrado:
            flash('Usuario no encontrado')
            conexion.close()
            return redirect('/login')
        if usuario_registrado:
            if check_password_hash(usuario_registrado[3], password):
                inicio_sesion = datetime.datetime.now()
                cursor.execute('''UPDATE usuarios SET inicio_sesion =? WHERE email =?''', (inicio_sesion, email))
                conexion.commit()
                conexion.close()
                flash("Inicio de sesion exitoso")
                session['nombre'] = usuario_registrado[1]
                session['email'] = email
                return redirect('/dashboard')
            else:
                flash("Contraseña incorrecta")
                conexion.close()
                return redirect('/login')
    return render_template('login.html')

@app.route('/cerrarsesion')
def cerrarsesion():
    session.clear()
    flash("Sesion cerrada")
    return redirect('/login')

@app.route('/api')
def api():
    if not session.get('email'):
        flash("Debes iniciar sesion")
        return redirect('/login')
    url = "https://dragonball-api.com/api/characters"

    respuesta = requests.get(url, timeout=5)

    data = respuesta.json()

    personajes = data['items']

    return render_template('api.html', personajes=personajes)

@app.route('/favoritos', methods=['GET', 'POST'])
def favoritos():
    if not session.get('email'):
        flash("Debes iniciar sesion")
        return redirect('/login')
    if request.method == 'POST':
        name = request.form['name']
        image = request.form['image']
        
        conexion = sqlite3.connect('favoritos.db')
        cursor = conexion.cursor()
        cursor.execute('''INSERT INTO favoritos(email, name, image) VALUES(?,?,?)''', (session['email'], name, image))

        conexion.commit()

        cursor.execute('''SELECT name, image FROM favoritos WHERE email=?''', (session['email'],))

        lista = cursor.fetchall()
        conexion.close()

    return render_template('favoritos.html', favoritos=lista)
    



if __name__ == '__main__':
    create_table()
    app.run(debug=True)