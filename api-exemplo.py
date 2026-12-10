"""API de exemplo do SANITapp Radar (só para teste, sem dependências).

Executar:  python api-exemplo.py      → http://localhost:8766/radar
Simula 4 técnicos: um em rota (o GPS anda a cada consulta), um no local, um que chega e conclui em ciclos, um disponível.
"""
import json, time
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

T0 = time.time()
CICLO = 180  # segundos para o técnico em rota ir da base até o cliente

def iso(dt): return dt.astimezone().isoformat(timespec="seconds")
def agora(): return datetime.now(timezone.utc)
def mins(m): return iso(agora() + timedelta(minutes=m))

def lerp(a, b, f): return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f]

# trajeto aproximado pelas avenidas (base → Supermercado Nova Era)
CAMINHO = [[-3.0955, -60.0195], [-3.0925, -60.0205], [-3.0890, -60.0215], [-3.0860, -60.0222], [-3.0838, -60.0225]]

def ponto(f):
    n = len(CAMINHO) - 1; seg = min(int(f * n), n - 1); g = f * n - seg
    return lerp(CAMINHO[seg], CAMINHO[seg + 1], g)

def dados():
    t = time.time() - T0
    f = (t % CICLO) / CICLO                      # 0 → 1 a cada ciclo
    pos_ana = ponto(f)
    chegou = f > 0.97
    prog = min(100, 40 + t * 0.4)                # Marcos avança ~0,4 %/s
    rastro = [ponto(i / 40 * f) for i in range(41)]
    return {
        "tecnicos": [
            {"id": "2", "nome": "Ana Lima", "funcao": "Técnica em controle de roedores", "veiculo": "Fiat Fiorino · PHA-2B17",
             "lat": pos_ana[0], "lng": pos_ana[1], "status": "no_local" if chegou else "em_rota", "os": "OS-2482", "rastro": rastro},
            {"id": "3", "nome": "Marcos Costa", "funcao": "Técnico em descupinização", "veiculo": "VW Saveiro · QZT-8C02",
             "lat": -3.0975, "lng": -60.0080, "status": "disponivel" if prog >= 100 else "no_local", "os": None if prog >= 100 else "OS-2483"},
            {"id": "7", "nome": "Carla Nunes", "funcao": "Técnica aplicadora", "veiculo": "VW Saveiro · QZT-3E61",
             "lat": -3.1000, "lng": -60.0320, "status": "disponivel", "os": None},
            {"id": "8", "nome": "Diego Alves", "funcao": "Técnico em controle de aves", "veiculo": "Fiat Strada · QZX-9G14",
             "lat": -3.0955, "lng": -60.0195, "status": "disponivel", "os": None},
        ],
        "ordens": [
            {"id": "OS-2482", "cliente": "Supermercado Nova Era", "servico": "Controle de roedores — docas e depósito",
             "endereco": "Av. Darcy Vargas, 654 · Chapada", "lat": -3.0838, "lng": -60.0225, "tipo": "desratizacao", "ordem_roteiro": 1,
             "status": "em_execucao" if chegou else "em_rota", "progresso": 2 if chegou else 0, "fotos": 0, "tecnico": "2",
             "sla": mins(80), "eventos": {"aberta": mins(-40), "despachado": mins(-12), "deslocamento": mins(-10),
                                          "no_local": mins(0) if chegou else None}},
            {"id": "OS-2483", "cliente": "Condomínio Rio Negro", "servico": "Descupinização do madeiramento do telhado",
             "endereco": "R. Recife, 2100 · Adrianópolis", "lat": -3.0975, "lng": -60.0080, "tipo": "descupinizacao",
             "status": "concluida" if prog >= 100 else "em_execucao", "progresso": prog, "fotos": int(prog // 25), "tecnico": "3",
             "sla": mins(120), "previsao_termino": mins((100 - prog) / 0.4 / 60),
             "eventos": {"aberta": mins(-90), "despachado": mins(-75), "deslocamento": mins(-70), "no_local": mins(-38),
                         "concluido": mins(0) if prog >= 100 else None}},
            {"id": "OS-2490", "cliente": "Farmácia Bem Estar", "servico": "Monitoramento de porta-iscas",
             "endereco": "Av. Ayrão, 512 · N. Sra. das Graças", "lat": -3.1110, "lng": -60.0230, "tipo": "desratizacao",
             "status": "agendada", "tecnico": "2", "ordem_roteiro": 2, "sla": mins(230), "eventos": {"aberta": mins(-280)}},
            {"id": "OS-2488", "cliente": "Galpão Logístico Norte", "servico": "Controle de pombos — espículas na cobertura",
             "endereco": "Av. Torquato Tapajós, 3500 · Flores", "lat": -3.0660, "lng": -60.0215, "tipo": "aves",
             "status": "aguardando", "sla": mins(150), "eventos": {"aberta": mins(-5)}},
            {"id": "OS-2487", "cliente": "Loja Central Calçados", "servico": "Descupinização do estoque",
             "endereco": "Av. Constantino Nery, 2789 · Chapada", "lat": -3.1000, "lng": -60.0320, "tipo": "descupinizacao",
             "status": "concluida", "progresso": 100, "fotos": 4, "tecnico": "7", "sla": mins(30),
             "eventos": {"aberta": mins(-200), "despachado": mins(-180), "deslocamento": mins(-176), "no_local": mins(-150), "concluido": mins(-12)}},
        ],
        "resumo": {"os_hoje": 12, "concluidas": 6, "no_prazo": 6},
        "eventos": [
            {"id": "e1", "hora": mins(-12), "tipo": "sucesso", "texto": "OS-2487 concluída por Carla Nunes"},
            {"id": "e2", "hora": mins(-5), "tipo": "alerta", "texto": "OS-2488 aberta — aguardando técnico"},
        ],
    }

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        if not self.path.startswith("/radar"):
            self.send_response(404); self.end_headers(); return
        body = json.dumps(dados(), ensure_ascii=False).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Cache-Control", "no-store")
        self.end_headers(); self.wfile.write(body)
    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Authorization")
        self.end_headers()
    def log_message(self, *a): pass

if __name__ == "__main__":
    print("API de exemplo em http://localhost:8766/radar")
    ThreadingHTTPServer(("127.0.0.1", 8766), H).serve_forever()
