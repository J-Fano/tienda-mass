import os, time
import psycopg2
from flask import Flask, render_template_string, redirect

app = Flask(__name__)

IMAGENES = {
    "Arroz 1kg": "arroz.jpg",
    "Leche 1L": "leche.jpg",
    "Aceite 1L": "aceite.jpg",
    "Azucar 1kg": "azucar.jpg",
}
ICONOS = {"Arroz 1kg": "🍚", "Leche 1L": "🥛", "Aceite 1L": "🫒", "Azucar 1kg": "🍬"}

def db():
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "db"),
        dbname=os.getenv("DB_NAME", "tienda"),
        user=os.getenv("DB_USER", "tienda"),
        password=os.getenv("DB_PASSWORD", "tienda123"),
    )

def iniciar_db():
    for _ in range(20):
        try:
            conn = db()
            cur = conn.cursor()
            cur.execute("CREATE TABLE IF NOT EXISTS productos (id SERIAL PRIMARY KEY, nombre TEXT UNIQUE, precio NUMERIC(10,2))")
            cur.execute("CREATE TABLE IF NOT EXISTS carrito (id SERIAL PRIMARY KEY, producto_id INT REFERENCES productos(id))")
            cur.execute("INSERT INTO productos (nombre, precio) VALUES ('Arroz 1kg',4.50),('Leche 1L',5.20),('Aceite 1L',9.90),('Azucar 1kg',3.80) ON CONFLICT DO NOTHING")
            conn.commit()
            conn.close()
            return
        except Exception:
            time.sleep(2)

PAGINA = """
<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Tienda Mass</title>
<style>
  *{box-sizing:border-box}
  body{margin:0;font-family:Arial,sans-serif;background:#f4f6f8;color:#222}
  header{background:#d32f2f;color:#fff;padding:16px 24px;display:flex;justify-content:space-between;align-items:center}
  header h1{margin:0;font-size:26px}
  .badge{background:#fff;color:#d32f2f;border-radius:20px;padding:6px 14px;font-weight:bold}
  .banner{background:#fff3e0;text-align:center;padding:10px;color:#e65100;font-weight:bold}
  .contenedor{display:flex;gap:24px;padding:24px;flex-wrap:wrap;max-width:1100px;margin:auto}
  .catalogo{flex:3;min-width:300px}
  .carrito{flex:1;min-width:260px;background:#fff;border-radius:12px;padding:18px;height:fit-content;box-shadow:0 2px 8px rgba(0,0,0,.1)}
  .grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(190px,1fr));gap:18px}
  .tarjeta{background:#fff;border-radius:12px;overflow:hidden;text-align:center;box-shadow:0 2px 8px rgba(0,0,0,.1)}
  .tarjeta img{width:100%;height:150px;object-fit:cover;display:block}
  .emoji{display:none;font-size:70px;padding:30px 0;background:#fafafa}
  .info{padding:14px}
  .nombre{font-weight:bold;font-size:17px}
  .precio{color:#d32f2f;font-size:22px;font-weight:bold;margin:8px 0}
  .btn{display:inline-block;background:#d32f2f;color:#fff;padding:9px 20px;border-radius:8px;text-decoration:none}
  .btn:hover{background:#b71c1c}
  .btn-gris{background:#777}
  .item{display:flex;justify-content:space-between;border-bottom:1px solid #eee;padding:8px 0}
  .total{font-size:22px;font-weight:bold;margin:16px 0}
  footer{text-align:center;color:#666;padding:18px;font-size:13px}
</style>
</head>
<body>
<header>
  <h1>🛒 Tienda Mass</h1>
  <span class="badge">Carrito: {{ cantidad }}</span>
</header>
<div class="banner">Productos de primera necesidad al mejor precio</div>
<div class="contenedor">
  <div class="catalogo">
    <h2>Catálogo</h2>
    <div class="grid">
      {% for p in productos %}
      <div class="tarjeta">
        <img src="/static/img/{{ imagenes.get(p[1], 'x.jpg') }}" alt="{{ p[1] }}"
             onerror="this.style.display='none';this.nextElementSibling.style.display='block'">
        <div class="emoji">{{ iconos.get(p[1], '📦') }}</div>
        <div class="info">
          <div class="nombre">{{ p[1] }}</div>
          <div class="precio">S/ {{ p[2] }}</div>
          <a class="btn" href="/agregar/{{ p[0] }}">Agregar</a>
        </div>
      </div>
      {% endfor %}
    </div>
  </div>
  <div class="carrito">
    <h2>Mi carrito</h2>
    {% for c in carrito %}
      <div class="item"><span>{{ c[0] }}</span><span>S/ {{ c[1] }}</span></div>
    {% else %}
      <p>Tu carrito está vacío</p>
    {% endfor %}
    <div class="total">Total: S/ {{ total }}</div>
    <a class="btn btn-gris" href="/vaciar">Vaciar</a>
  </div>
</div>
<footer>Atendido por: {{ servidor }}</footer>
</body>
</html>
"""

@app.route("/")
def inicio():
    conn = db()
    cur = conn.cursor()
    cur.execute("SELECT id, nombre, precio FROM productos ORDER BY id")
    productos = cur.fetchall()
    cur.execute("SELECT p.nombre, p.precio FROM carrito c JOIN productos p ON p.id = c.producto_id ORDER BY c.id")
    carrito = cur.fetchall()
    conn.close()
    total = sum(c[1] for c in carrito)
    return render_template_string(PAGINA, productos=productos, carrito=carrito,
                                  total=total, cantidad=len(carrito),
                                  servidor=os.getenv("HOSTNAME", "local"),
                                  imagenes=IMAGENES, iconos=ICONOS)

@app.route("/agregar/<int:pid>")
def agregar(pid):
    conn = db()
    cur = conn.cursor()
    cur.execute("INSERT INTO carrito (producto_id) VALUES (%s)", (pid,))
    conn.commit()
    conn.close()
    return redirect("/")

@app.route("/vaciar")
def vaciar():
    conn = db()
    cur = conn.cursor()
    cur.execute("DELETE FROM carrito")
    conn.commit()
    conn.close()
    return redirect("/")

@app.route("/health")
def salud():
    return "ok"

if os.getenv("SKIP_DB_INIT") != "1":
    iniciar_db()
