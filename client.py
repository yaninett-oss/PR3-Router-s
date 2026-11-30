import socket
import threading
import json
import sys

from crypto import xor_encrypt, xor_decrypt

with open("clients.json", encoding="utf-8") as f:
    CLIENTS = json.load(f)

ROUTER_PORTS = {
    "Router1": 6001,
    "Router2": 6002,
    "Router3": 6003,
    "WirelessRouter": 6004,
}


def build_packet(source, target, transport, priority, key, text):
    encrypted_payload = xor_encrypt(text, key)
    return f"SRP|DATA|{source}|{target}|{transport}|{priority}|1|{encrypted_payload}"


def receive_loop(name, port, key):
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind(("127.0.0.1", port))
    server.listen(5)
    print(f"[{name}] Клиент слушает порт {port} (ожидание сообщений)")

    while True:
        conn, _ = server.accept()
        with conn:
            data = conn.recv(65535).decode("utf-8")
            if not data:
                continue
            parts = data.split("|", 7)
            if len(parts) < 8:
                print(f"[{name}] Некорректный пакет")
                continue
            proto, ptype, source, target, transport, priority, encrypted, payload = parts
            print(f"\n[{name}] Получен пакет от {source}")
            if encrypted == "1":
                text = xor_decrypt(payload, key)
                print(f"[{name}] Расшифрованное сообщение: {text}")
            else:
                print(f"[{name}] Открытое сообщение: {payload}")


def main():
    if len(sys.argv) < 2:
        print("Использование: python client.py <ClientName>")
        sys.exit(1)

    name = sys.argv[1]
    if name not in CLIENTS:
        print(f"Клиент {name} не найден в clients.json")
        sys.exit(1)

    info = CLIENTS[name]
    port = info["port"]
    key = input(f"[{name}] Введите ключ шифрования: ").strip()

    # поток приёма
    t = threading.Thread(target=receive_loop, args=(name, port, key), daemon=True)
    t.start()

    while True:
        print("\n1. Отправить сообщение")
        print("0. Выход")
        choice = input("Выбор: ").strip()
        if choice == "0":
            break
        if choice != "1":
            continue

        target = input("Получатель (Client1..Client4): ").strip()
        if target not in CLIENTS:
            print("Нет такого клиента")
            continue

        text = input("Сообщение: ")
        # Определим транспорт и приоритет по настройкам отправителя
        transport = info["protocol"]
        priority = info["priority"]

        packet = build_packet(name, target, transport, priority, key, text)
        print(f"[{name}] Отправляю: {packet[:70]}...")

        # отправляем своему роутеру
        my_router = info["router"]
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.connect(("127.0.0.1", ROUTER_PORTS[my_router]))
            s.sendall(packet.encode("utf-8"))


if __name__ == "__main__":
    main()