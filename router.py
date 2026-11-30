import socket
import threading
import json
import sys

from routing import build_graph, shortest_path

with open("network.json", encoding="utf-8") as f:
    NETWORK = json.load(f)

with open("clients.json", encoding="utf-8") as f:
    CLIENTS = json.load(f)

# Порты роутеров — начнём с 6000
ROUTER_PORTS = {
    "Router1": 6001,
    "Router2": 6002,
    "Router3": 6003,
    "WirelessRouter": 6004,
}

GRAPH = build_graph(NETWORK)


def client_to_router(client_name: str) -> str:
    return CLIENTS[client_name]["router"]


def send_next_hop(target_router: str, packet: str):
    """Отправляет пакет следующему роутеру (или клиенту)."""
    if target_router in ROUTER_PORTS:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.connect(("127.0.0.1", ROUTER_PORTS[target_router]))
            s.sendall(packet.encode("utf-8"))
    elif target_router in CLIENTS:
        port = CLIENTS[target_router]["port"]
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.connect(("127.0.0.1", port))
            s.sendall(packet.encode("utf-8"))


def process_packet(packet: str, my_name: str):
    parts = packet.split("|", 7)
    if len(parts) < 8:
        print(f"[{my_name}] Неверный формат пакета: {packet[:60]}...")
        return

    proto, ptype, source, target, transport, priority, encrypted, payload = parts

    if ptype != "DATA":
        print(f"[{my_name}] Пакет типа {ptype} — игнорируется")
        return

    src_router = client_to_router(source)
    dst_router = client_to_router(target)

    path, cost = shortest_path(GRAPH, src_router, dst_router)
    print(f"\n[{my_name}] Пакет: {source} → {target}")
    print(f"[{my_name}] Кратчайший путь: {' -> '.join(path) if path else 'НЕ НАЙДЕН'}")
    print(f"[{my_name}] Стоимость: {cost}")
    print(f"[{my_name}] Payload (зашифрован): {payload[:40]}...")

    if not path:
        print(f"[{my_name}] ОШИБКА: маршрут не найден")
        return

    if my_name not in path:
        print(f"[{my_name}] Я не в маршруте — пакет отбрасывается")
        return

    idx = path.index(my_name)
    if idx == len(path) - 1:
        # я последний роутер перед клиентом
        print(f"[{my_name}] Доставляю пакет клиенту {target}")
        send_next_hop(target, packet)
    else:
        next_router = path[idx + 1]
        print(f"[{my_name}] Следующий узел: {next_router}")
        send_next_hop(next_router, packet)


def serve_router(name: str, port: int):
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind(("127.0.0.1", port))
    server.listen(5)
    print(f"[{name}] Слушает порт {port}")

    while True:
        conn, _ = server.accept()
        with conn:
            data = conn.recv(65535).decode("utf-8")
            if not data:
                continue
            process_packet(data, name)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        router_name = sys.argv[1]
    else:
        router_name = "Router1"

    serve_router(router_name, ROUTER_PORTS[router_name])