from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
from Crypto.Util.Padding import pad
import tornado.ioloop
import tornado.web
import tornado.websocket

# Shared AES-128 key for server encryption
AES_KEY = get_random_bytes(16)


def encrypt_aes(key: bytes, message: str) -> str:
    cipher = AES.new(key, AES.MODE_CBC)
    ciphertext = cipher.encrypt(pad(message.encode("utf-8"), AES.block_size))
    return (cipher.iv + ciphertext).hex()


class AESWebSocketServer(tornado.websocket.WebSocketHandler):
    clients = set()

    def open(self):
        AESWebSocketServer.clients.add(self)
        print(f"Client connected. Total clients: {len(AESWebSocketServer.clients)}")

    def on_message(self, message):
        print(f"Received from client: {message}")
        encrypted_hex = encrypt_aes(AES_KEY, message)
        print(f"Sending AES encrypted result: {encrypted_hex}")
        self.write_message(encrypted_hex)

    def on_close(self):
        AESWebSocketServer.clients.discard(self)
        print(f"Client disconnected. Total clients: {len(AESWebSocketServer.clients)}")


def main():
    app = tornado.web.Application(
        [(r"/websocket/", AESWebSocketServer)],
        websocket_ping_interval=10,
        websocket_ping_timeout=30,
    )
    app.listen(8889)
    print(f"AES WebSocket Server listening on ws://localhost:8889/websocket/")
    print(f"Server AES-128 Key (hex): {AES_KEY.hex()}")

    io_loop = tornado.ioloop.IOLoop.current()
    io_loop.start()


if __name__ == "__main__":
    main()
