#Pagina de inventario elaborada por Tracy Anahí Acosta Escobar  Contacto:4491297874
# Fecha de creación: 2025-05-12
# Fecha de última modificación: 09/06/2025
# Descripción: Aplicación web para gestionar inventario, entradas y salidas de productos, con autenticación de usuarios.
# Esta pagina cuenta con un sistema de login y registro de usuarios, así como con formularios para la gestión de productos.

from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, login_required, current_user
import sqlite3
import pandas as pd
import os



app = Flask(__name__)
app.secret_key = 'clave_secreta_segura'

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login_bp.login'



@login_manager.user_loader
def load_user(user_id):
    return User.get_by_id(user_id)

app.register_blueprint(login_bp)

def hash_password(password):
    return hashlib.sha256(password.encode('utf-8')).hexdigest()

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    c.execute('''CREATE TABLE IF NOT EXISTS productos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    material TEXT NOT NULL,
                    cantidad INTEGER NOT NULL,
                    medidas TEXT NOT NULL,
                    item INTEGER NOT NULL
                )''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS consumibles (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    medida TEXT NOT NULL,
                    minimo INTEGER NOT NULL,
                    maximo INTEGER NOT NULL,
                    cantidad INTEGER NOT NULL
                )''')

    c.execute('''CREATE TABLE IF NOT EXISTS herramienta (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    medida TEXT NOT NULL,
                    cantidad INTEGER NOT NULL
                )''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS baleros(
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    medida TEXT NOT NULL,
                    cantidad INTEGER NOT NULL
                )''')

    c.execute('''CREATE TABLE IF NOT EXISTS refracciones (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    descripcion TEXT NOT NULL,
                    maquina TEXT NOT NULL,
                    proveedor_sugerido TEXT NOT NULL,
                    minimo TEXT NOT NULL,
                    maximo TEXT NOT NULL,
                    cantidad TEXT NOT NULL
                )''')


    
    c.execute('''CREATE TABLE IF NOT EXISTS remision (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    fecha TEXT NOT NULL,
                    no_rem INTEGER NOT NULL,
                    cantidad INTEGER NOT NULL,
                    cliente TEXT NOT NULL,
                    responsable TEXT NOT NULL,
                    descripcion TEXT NOT NULL,
                    rem_recibida TEXT NOT NULL
                )''')

        # Insertar usuario T con contraseña 1 si no existe
    c.execute("SELECT * FROM users WHERE username = ?", ('T',))
    if not c.fetchone():
        password_hash = generate_password_hash('1')
        c.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)", ('T', password_hash))
        print("✅ Usuario 'T' creado con contraseña '1'")

    
    conn.commit()
    conn.close()

tables = ['productos', 'consumibles', 'herramienta', 'baleros', 'refracciones', 
          'ptstock', 'entradas', 'salidas', 'users', 'control', 'remision']

# Ruta para la página intermedia de exportación
@app.route('/exportar_bd')
def exportar_bd():
    return render_template('exportar_bd.html', tables=tables)

@app.route('/exportar_excel/<table_name>')
def export_excel(table_name):
    if table_name not in tables:
        return "Tabla no permitida", 400

    # Conectar y exportar a Excel
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query(f"SELECT * FROM {table_name}", conn)
    conn.close()

    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
        df.to_excel(writer, index=False, sheet_name=table_name)
    output.seek(0)

    return send_file(
        output,
        download_name=f"{table_name}.xlsx",
        as_attachment=True,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )


@app.route('/')
@login_required
def index():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('SELECT * FROM productos')
    productos = c.fetchall()
    c.execute('SELECT id, medida, minimo, maximo, cantidad FROM consumibles')
    consumibles = c.fetchall()
    c.execute('SELECT * FROM refracciones')
    refracciones = c.fetchall()
    c.execute('SELECT * FROM herramienta')

    conn.close()
    


    return render_template('index.html', productos=productos, entradas=entradas, salidas=salidas,control=control, consumibles=consumibles, herramienta=herramienta, remisiones=remisiones, refracciones=refracciones, ptstock=ptstock, baleros=baleros)


@app.route('/add', methods=['GET', 'POST'])
@login_required
def add():
    if request.method == 'POST':
        material = request.form['material']
        cantidad = request.form['cantidad']
        medidas = request.form['medidas']
        item = request.form['item']

        if not material or not cantidad.isdigit() or not medidas.strip() or not item.isdigit():
            return "Datos inválidos", 400

        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('INSERT INTO productos (material, cantidad, medidas, item) VALUES (?, ?, ?, ?)',
                  (material, cantidad, medidas, item))
        conn.commit()
        conn.close()
        return redirect(url_for('index'))
    return render_template('add.html')

@app.route('/add_consumibles', methods=['GET', 'POST'])
@login_required
def add_consumibles():
    if request.method == 'POST':
        medida = request.form['medida']
        minimo = request.form['minimo']
        maximo = request.form['maximo']
        cantidad = request.form['cantidad']
        if not medida or not minimo.isdigit() or not maximo or not cantidad.isdigit():
            return "Datos inválidos", 400

        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('INSERT INTO consumibles (medida, minimo, maximo, cantidad) VALUES (?, ?, ?, ?)',
                  (medida, minimo, maximo, cantidad))
        conn.commit()
        conn.close()
        return redirect(url_for('index'))

    # GET: cargar consumibles y pasarlos a la plantilla
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('SELECT * FROM consumibles')
    consumibles = c.fetchall()
    conn.close()

    return render_template('add_consumibles.html', consumibles=consumibles)

@app.route('/add_herramienta', methods=['GET', 'POST'])
@login_required
def add_herramienta():
    if request.method == 'POST':
        medida = request.form['medida']
        cantidad = request.form['cantidad']
        if not medida or not cantidad.isdigit():
            return "Datos inválidos", 400

        

        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('INSERT INTO herramienta (medida, cantidad) VALUES (?, ?)',
                  (medida, cantidad))
        conn.commit()
        conn.close()
        return redirect(url_for('index'))

    # GET: cargar herramienta y pasarlos a la plantilla
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('SELECT * FROM herramienta')
    herramienta= c.fetchall()
    conn.close()
    return render_template('add_herramienta.html',herramienta=herramienta)

@app.route('/add_baleros', methods=['GET', 'POST'])
@login_required
def add_baleros():
    if request.method == 'POST':
        medida = request.form['medida']
        cantidad = request.form['cantidad']
        if not medida or not cantidad.isdigit():
            return "Datos inválidos", 400
        
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('INSERT INTO baleros (medida, cantidad) VALUES (?, ?)',
                  (medida, cantidad))
        conn.commit()
        conn.close()
        return redirect(url_for('index'))

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('SELECT * FROM baleros')
    baleros = c.fetchall()
    conn.close()
    return render_template('add_baleros.html', baleros=baleros)

@app.route('/add_refracciones', methods=['GET', 'POST'])
@login_required
def add_refracciones():
    if request.method == 'POST':
        # Obtener datos del formulario
        descripcion = request.form['descripcion']
        maquina = request.form['maquina']
        proveedor_sugerido = request.form['proveedor_sugerido']
        minimo = request.form['minimo']
        maximo = request.form['maximo']
        cantidad = request.form['cantidad']

        if not descripcion or not maquina or not proveedor_sugerido or not minimo.isdigit() or not maximo.isdigit() or not cantidad.isdigit():
            return "Datos inválidos", 400

        # Conectar a la base de datos e insertar
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute(
            'INSERT INTO refracciones (descripcion, maquina, proveedor_sugerido, minimo, maximo, cantidad) VALUES (?, ?, ?, ?, ?, ?)',
            (descripcion, maquina, proveedor_sugerido, minimo, maximo, cantidad)
        )
        conn.commit()
        conn.close()

        return redirect(url_for('index'))

    # GET: cargar refracciones (o consumibles) y mostrarlas
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('SELECT * FROM consumibles')
    refracciones = c.fetchall()
    conn.close()

    return render_template('add_refracciones.html', refracciones=refracciones)


@app.route('/add_ptstock', methods=['GET', 'POST'])
@login_required
def add_ptstock():
    if request.method == 'POST':
        # Obtener datos del formulario
        item = request.form['item']
        cantidad = request.form['cantidad']
        descripcion = request.form['descripcion']
        mro = request.form['mro']
        if not item or not cantidad.isdigit():
            return "Datos inválidos", 400
        # Conectar a la base de datos
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        # Insertar datos en la tabla consumibles
        c.execute('INSERT INTO ptstock (item, cantidad, descripcion, mro) VALUES (?, ?, ?, ?)',
                  (item, cantidad, descripcion, mro))
        conn.commit()
        conn.close()
        return redirect(url_for('index'))
    return render_template('add_ptstock.html')



@app.route('/entrada', methods=['GET', 'POST'])
@login_required
def entrada():
    if request.method == 'POST':
        item = int(request.form['item'])
        orden_compra = request.form['orden_compra']
        material = request.form['material']
        cantidad = int(request.form['cantidad'])
        proveedor = request.form['proveedor']
        medidas = request.form['medidas']
        factura = request.form['factura']
        responsable = request.form['responsable']
        fecha = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        c = conn.cursor()

        # Insertar en tabla de entradas
        c.execute('''
            INSERT INTO entradas (item, orden_compra, material, cantidad, proveedor, medidas, factura, responsable, fecha)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (item, orden_compra, material, cantidad, proveedor, medidas, factura, responsable, fecha))
        conn.commit()
        conn.close()
        return redirect(url_for('index'))

    return render_template('entrada.html')


@app.route('/eliminar_consumibles/<int:id>')
@login_required
def eliminar_consumibles(id):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # Verifica si el consumible existe
    c.execute("SELECT id FROM consumibles WHERE id = ?", (id,))
    consumible = c.fetchone()

    if consumible:
        c.execute("DELETE FROM consumibles WHERE id = ?", (id,))
        conn.commit()
        flash('Consumible eliminado correctamente.', 'success')
    else:
        flash('Consumible no encontrado.', 'danger')

    conn.close()
    return redirect(url_for('index'))

@app.route('/eliminar_herramienta/<int:id>')
@login_required
def eliminar_herramienta(id):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # Verifica si la herramienta existe
    c.execute("SELECT id FROM herramientas WHERE id = ?", (id,))
    herramienta = c.fetchone()

    if herramienta:
        c.execute("DELETE FROM herramientas WHERE id = ?", (id,))
        conn.commit()
        flash('Herramienta eliminada correctamente.', 'success')
    else:
        flash('Herramienta no encontrada.', 'danger')

    conn.close()
    return redirect(url_for('index'))



@app.route('/eliminar_baleros/<int:id>')
@login_required
def eliminar_baleros(id):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # Verifica si el balero existe
    c.execute("SELECT id FROM baleros WHERE id = ?", (id,))
    balero = c.fetchone()

    if balero:
        c.execute("DELETE FROM baleros WHERE id = ?", (id,))
        conn.commit()
        flash('Balero eliminado correctamente.', 'success')
    else:
        flash('Balero no encontrado.', 'danger')

    conn.close()
    return redirect(url_for('index'))


@app.route('/eliminar_refracciones/<int:id>')
@login_required
def eliminar_refracciones(id):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # Verifica si la refracción existe
    c.execute("SELECT id FROM refracciones WHERE id = ?", (id,))
    refraccion = c.fetchone()

    if refraccion:
        c.execute("DELETE FROM refracciones WHERE id = ?", (id,))
        conn.commit()
        flash('Refracción eliminada correctamente.', 'success')
    else:
        flash('Refracción no encontrada.', 'danger')

    conn.close()
    return redirect(url_for('index'))

@app.route('/eliminar_ptstock/<int:id>')
@login_required
def eliminar_ptstock(id):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # Verifica si el PT existe
    c.execute("SELECT id FROM ptstock WHERE id = ?", (id,))
    ptstock = c.fetchone()

    if ptstock:
        c.execute("DELETE FROM ptstock WHERE id = ?", (id,))
        conn.commit()
        flash('PT eliminado correctamente.', 'success')
    else:
        flash('PT no encontrado.', 'danger')

    conn.close()
    return redirect(url_for('index'))

@app.route('/eliminar_salida/<int:id>')
@login_required
def eliminar_salida(id):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # Verifica si la salida existe
    c.execute("SELECT id FROM salidas WHERE id = ?", (id,))
    salida = c.fetchone()

    if salida:
        c.execute("DELETE FROM salidas WHERE id = ?", (id,))
        conn.commit()
        flash('Salida eliminada correctamente.', 'success')
    else:
        flash('Salida no encontrada.', 'danger')

    conn.close()
    return redirect(url_for('index'))


@app.route('/editar_salida/<int:id>', methods=['GET', 'POST'])
@login_required
def editar_salida(id):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    if request.method == 'POST':
        item = request.form['item']
        libero = request.form['libero']
        fecha_ingreso = request.form['fecha_ingreso']
        cantidad = request.form['cantidad']
        descripcion = request.form['descripcion']
        fecha_salida = request.form['fecha_salida']
        remision_factura = request.form['remision_factura']
        responsable = request.form['responsable']
        empresa = request.form['empresa']

        c.execute("""
            UPDATE salidas SET
                item = ?, libero = ?, fecha_ingreso = ?, cantidad = ?, descripcion = ?,
                fecha_salida = ?, remision_factura = ?, responsable = ?, empresa = ?
            WHERE id = ?
        """, (item, libero, fecha_ingreso, cantidad, descripcion, fecha_salida,
              remision_factura, responsable, empresa, id))

        conn.commit()
        conn.close()
        flash('Salida actualizada correctamente.', 'success')
        return redirect(url_for('index'))

    # GET: cargar datos actuales de la salida
    c.execute("SELECT * FROM salidas WHERE id = ?", (id,))
    salida = c.fetchone()
    conn.close()

    if salida:
        return render_template('editar_salida.html', salida=salida)
    else:
        flash('Salida no encontrada.', 'danger')
        return redirect(url_for('index'))

@app.route('/control', methods=['GET', 'POST'])
@login_required
def control():
    if request.method == 'POST':
        item = request.form['item']
        no_vale = request.form['no_vale']
        fecha_ingreso = request.form['fecha_ingreso']
        descripcion = request.form['descripcion']
        cantidad = request.form['cantidad']
        proceso = request.form['proceso']
        proveedor = request.form['proveedor']
        salida = request.form['salida']
        entrada = request.form['entrada']
        factura = request.form['factura']

        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("""
            INSERT INTO control (item, no_vale, fecha_ingreso, descripcion, cantidad, proceso, proveedor, salida, entrada, factura)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (item, no_vale, fecha_ingreso, descripcion, cantidad, proceso, proveedor, salida, entrada, factura))
        conn.commit()
        conn.close()
        return redirect(url_for('index'))

    return render_template('control.html')


@app.route('/buscar_productos')
def buscar_productos():
    query = request.args.get('query', '').strip()
    seccion = request.args.get('seccion', 'Almacen')

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    if query:
        c.execute("""
            SELECT * FROM productos
            WHERE material LIKE ?
               OR medidas LIKE ?
               OR CAST(item AS TEXT) LIKE ?
        """, (f'%{query}%', f'%{query}%', f'%{query}%'))
    else:
        c.execute("SELECT * FROM productos")
    productos = c.fetchall()

    # Cargar las demás pestañas para que no desaparezcan
    c.execute("SELECT * FROM herramienta")
    herramienta = c.fetchall()

    c.execute("SELECT * FROM consumibles")
    consumibles = c.fetchall()

    c.execute("SELECT * FROM baleros")
    baleros = c.fetchall()
   
    c.execute("SELECT * FROM refracciones")
    refracciones = c.fetchall()

    c.execute("SELECT * FROM ptstock")
    ptstock = c.fetchall()

    c.execute("SELECT * FROM entradas")
    entradas = c.fetchall()

    c.execute("SELECT * FROM salidas")
    salidas = c.fetchall()

    c.execute("SELECT * FROM control")
    control = c.fetchall()

    c.execute("SELECT * FROM remision")
    remision = c.fetchall()

    conn.close()

    return render_template(
        'index.html',
        productos=productos,
        herramienta=herramienta,
        consumibles=consumibles,
        baleros=baleros,
        refracciones=refracciones,
        seccion=seccion,
        ptstock=ptstock,
        entradas=entradas,
        salidas=salidas,
        remision=remision,
        query=query
    )


@app.route('/buscar_consumibles')
def buscar_consumibles():
    query = request.args.get('query', '').strip()
    seccion = request.args.get('seccion', 'Consumibles')

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    if query:
        c.execute("""
            SELECT * FROM consumibles
            WHERE medida LIKE ?
               OR CAST(minimo AS TEXT) LIKE ?
               OR CAST(maximo AS TEXT) LIKE ?
               OR CAST(cantidad AS TEXT) LIKE ?
        """, (f'%{query}%', f'%{query}%', f'%{query}%', f'%{query}%'))
    else:
        c.execute("SELECT * FROM consumibles")
    consumibles = c.fetchall()

    # Cargar las demás pestañas para que no desaparezcan


    c.execute("SELECT * FROM consumibles")
    consumibles = c.fetchall()

    c.execute("SELECT * FROM baleros")
    baleros = c.fetchall()


    # Cargar las demás pestañas para que no desaparezcan
    c.execute("SELECT * FROM herramienta")
    herramienta = c.fetchall()

    c.execute("SELECT * FROM productos")
    productos = c.fetchall()

    c.execute("SELECT * FROM baleros")
    baleros = c.fetchall()
   
    c.execute("SELECT * FROM refracciones")
    refracciones = c.fetchall()

    c.execute("SELECT * FROM ptstock")
    ptstock = c.fetchall()

    c.execute("SELECT * FROM entradas")
    entradas = c.fetchall()

    c.execute("SELECT * FROM salidas")
    salidas = c.fetchall()

    c.execute("SELECT * FROM control")
    control = c.fetchall()

    c.execute("SELECT * FROM remision")
    remision = c.fetchall()

    conn.close()

    return render_template(
        'index.html',
        productos=productos,
        herramienta=herramienta,
        consumibles=consumibles,
        baleros=baleros,
        refracciones=refracciones,
        seccion=seccion,
        ptstock=ptstock,
        entradas=entradas,
        salidas=salidas,
        remision=remision,
        query=query
    )




@app.route('/buscar_remision')
def buscar_remision():
    query = request.args.get('query', '').strip()
    seccion = request.args.get('seccion', 'Notas de Remision')

    with sqlite3.connect(DB_PATH) as conn:
        c = conn.cursor()

        if query:
            search_query = """
                SELECT * FROM remision
                WHERE 
                    id LIKE ?
                    OR descripcion LIKE ?
                    OR CAST(no_rem AS TEXT) LIKE ?
                    OR CAST(cantidad AS TEXT) LIKE ?
                    OR cliente LIKE ?
                    OR responsable LIKE ?
                    OR rem_recibida LIKE ?
                    OR fecha LIKE ?
            """
            params = [f'%{query}%'] * 8
            c.execute(search_query, params)
        else:
            c.execute("SELECT * FROM remision")
        remisiones = c.fetchall()

        # Cargar las demás tablas
        c.execute("SELECT * FROM herramienta")
        herramienta = c.fetchall()
        c.execute("SELECT * FROM consumibles")
        consumibles = c.fetchall()
        c.execute("SELECT * FROM baleros")
        baleros = c.fetchall()
        c.execute("SELECT * FROM refracciones")
        refracciones = c.fetchall()
        c.execute("SELECT * FROM productos")
        productos = c.fetchall()
        c.execute("SELECT * FROM entradas")
        entradas = c.fetchall()
        c.execute("SELECT * FROM salidas")
        salidas = c.fetchall()
        c.execute("SELECT * FROM control")
        control = c.fetchall()
        c.execute("SELECT * FROM ptstock")
        ptstock = c.fetchall()

    return render_template(
        'index.html',
        remisiones=remisiones,  # Nota el cambio aquí
        query=query,
        seccion=seccion,
        productos=productos,
        herramienta=herramienta,
        consumibles=consumibles,
        baleros=baleros,
        refracciones=refracciones,
        entradas=entradas,
        salidas=salidas,
        control=control,
        ptstock=ptstock
    )


@app.route('/buscar_ptstock')
def buscar_ptstock():
    query = request.args.get('query', '').strip()
    seccion = request.args.get('seccion', 'PT Stock')

    with sqlite3.connect(DB_PATH) as conn:
        c = conn.cursor()

        if query:
            search_query = """
                SELECT * FROM ptstock
                WHERE 
                    id LIKE ?
                    OR mro LIKE ?
                    OR descripcion LIKE ?
                    OR CAST(cantidad AS TEXT) LIKE ?
                    OR CAST(item AS TEXT) LIKE ?
            """
            params = [f'%{query}%'] * 5
            c.execute(search_query, params)
        else:
            c.execute("SELECT * FROM ptstock")
        ptstock = c.fetchall()

        # Cargar las demás tablas para mantener consistencia
        c.execute("SELECT * FROM herramienta")
        herramienta = c.fetchall()
        c.execute("SELECT * FROM consumibles")
        consumibles = c.fetchall()
        c.execute("SELECT * FROM baleros")
        baleros = c.fetchall()
        c.execute("SELECT * FROM refracciones")
        refracciones = c.fetchall()
        c.execute("SELECT * FROM productos")
        productos = c.fetchall()
        c.execute("SELECT * FROM entradas")
        entradas = c.fetchall()
        c.execute("SELECT * FROM salidas")
        salidas = c.fetchall()
        c.execute("SELECT * FROM control")
        control = c.fetchall()
        c.execute("SELECT * FROM remision")
        remisiones = c.fetchall()

    return render_template(
        'index.html',
        ptstock=ptstock,  # La lista filtrada de ptstock
        remisiones=remisiones,
        query=query,
        seccion=seccion,
        productos=productos,
        herramienta=herramienta,
        consumibles=consumibles,
        baleros=baleros,
        refracciones=refracciones,
        entradas=entradas,
        salidas=salidas,
        control=control
    )


@app.route('/buscar_entrada')
def buscar_entrada():
    query = request.args.get('query', '').strip()
    seccion = request.args.get('seccion', 'Entradas de material')

    with sqlite3.connect(DB_PATH) as conn:
        c = conn.cursor()

        if query:
            search_query = """
                SELECT * FROM entradas
                WHERE 
                    id LIKE ?
                    OR item LIKE ?
                    OR orden_compra LIKE ?
                    OR material LIKE ?
                    OR cantidad LIKE ?
                    OR proveedor LIKE ?
                    OR medidas LIKE ?
                    OR factura LIKE ?
                    OR responsable LIKE ?
                    OR fecha LIKE ?
            """
            params = [f'%{query}%'] * 10
            c.execute(search_query, params)
        else:
            c.execute("SELECT * FROM entradas")
        entradas = c.fetchall()

        # También cargar las otras tablas para renderizar el index
        c.execute("SELECT * FROM herramienta")
        herramienta = c.fetchall()
        c.execute("SELECT * FROM consumibles")
        consumibles = c.fetchall()
        c.execute("SELECT * FROM baleros")
        baleros = c.fetchall()
        c.execute("SELECT * FROM refracciones")
        refracciones = c.fetchall()
        c.execute("SELECT * FROM productos")
        productos = c.fetchall()
        c.execute("SELECT * FROM ptstock")
        ptstock = c.fetchall()
        c.execute("SELECT * FROM salidas")
        salidas = c.fetchall()
        c.execute("SELECT * FROM control")
        control = c.fetchall()
        c.execute("SELECT * FROM remision")
        remisiones = c.fetchall()

    return render_template(
        'index.html',
        query=query,
        seccion=seccion,
        entradas=entradas,
        productos=productos,
        herramienta=herramienta,
        consumibles=consumibles,
        baleros=baleros,
        refracciones=refracciones,
        ptstock=ptstock,
        salidas=salidas,
        control=control,
        remisiones=remisiones
    )

@app.route('/buscar_control')
def buscar_control():
    query = request.args.get('query', '').strip()
    seccion = request.args.get('seccion', 'Control de Proceso Externo')

    with sqlite3.connect(DB_PATH) as conn:
        c = conn.cursor()

        if query:
            search_query = """
                SELECT * FROM control
                WHERE 
                    id LIKE ?
                    OR item LIKE ?
                    OR no_vale LIKE ?
                    OR fecha_ingreso LIKE ?
                    OR descripcion LIKE ?
                    OR cantidad LIKE ?
                    OR proceso LIKE ?
                    OR proveedor LIKE ?
                    OR salida LIKE ?
                    OR entrada LIKE ?
                    OR factura LIKE ?
            """
            params = [f'%{query}%'] * 11
            c.execute(search_query, params)
        else:
            c.execute("SELECT * FROM control")
        control = c.fetchall()

        # Cargar las demás tablas
        c.execute("SELECT * FROM herramienta")
        herramienta = c.fetchall()
        c.execute("SELECT * FROM consumibles")
        consumibles = c.fetchall()
        c.execute("SELECT * FROM baleros")
        baleros = c.fetchall()
        c.execute("SELECT * FROM refracciones")
        refracciones = c.fetchall()
        c.execute("SELECT * FROM productos")
        productos = c.fetchall()
        c.execute("SELECT * FROM ptstock")
        ptstock = c.fetchall()
        c.execute("SELECT * FROM entradas")
        entradas = c.fetchall()
        c.execute("SELECT * FROM salidas")
        salidas = c.fetchall()
        c.execute("SELECT * FROM remision")
        remisiones = c.fetchall()

    return render_template(
        'index.html',
        query=query,
        seccion=seccion,
        control=control,
        productos=productos,
        herramienta=herramienta,
        consumibles=consumibles,
        baleros=baleros,
        refracciones=refracciones,
        ptstock=ptstock,
        entradas=entradas,
        salidas=salidas,
        remisiones=remisiones
    )



