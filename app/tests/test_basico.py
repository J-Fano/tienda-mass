import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import app as tienda

def test_salud():
    cliente = tienda.app.test_client()
    r = cliente.get("/health")
    assert r.status_code == 200
    assert r.data == b"ok"
