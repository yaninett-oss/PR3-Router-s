def xor_encrypt(text: str, key: str) -> str:
    data = text.encode("utf-8")
    key_bytes = key.encode("utf-8")
    if not key_bytes:
        raise ValueError("Ключ не может быть пустым")
    result = bytearray()
    for i in range(len(data)):
        result.append(data[i] ^ key_bytes[i % len(key_bytes)])
    return result.hex()


def xor_decrypt(data_hex: str, key: str) -> str:
    data = bytes.fromhex(data_hex)
    key_bytes = key.encode("utf-8")
    if not key_bytes:
        raise ValueError("Ключ не может быть пустым")
    result = bytearray()
    for i in range(len(data)):
        result.append(data[i] ^ key_bytes[i % len(key_bytes)])
    try:
        return result.decode("utf-8")
    except UnicodeDecodeError:
        return "[ОШИБКА] Не удалось расшифровать — неверный ключ"


if __name__ == "__main__":
    msg = "Секретное сообщение"
    key = "12345"
    enc = xor_encrypt(msg, key)
    print("Зашифровано:", enc)
    print("Расшифровано:", xor_decrypt(enc, key))
    print("Неверный ключ:", xor_decrypt(enc, "54321"))