import threading
import tornado.ioloop
import tornado.websocket


class AESWebSocketClient:
    def __init__(self, io_loop):
        self.connection = None
        self.io_loop = io_loop
        self.input_started = False

    def start(self):
        self.connect_and_read()

    def connect_and_read(self):
        print("Connecting to ws://localhost:8889/websocket/ ...")
        tornado.websocket.websocket_connect(
            url="ws://localhost:8889/websocket/",
            callback=self.on_connect,
            on_message_callback=self.on_message,
            ping_interval=10,
            ping_timeout=30,
        )

    def on_connect(self, future):
        try:
            self.connection = future.result()
            print("Connected to AES WebSocket Server!")
            if not self.input_started:
                self.input_started = True
                threading.Thread(target=self.input_loop, daemon=True).start()
        except Exception:
            print("Could not connect, retrying in 3 seconds...")
            self.io_loop.call_later(3, self.connect_and_read)

    def input_loop(self):
        while True:
            try:
                message = input("Enter message to encrypt ('exit' to quit): ")
            except EOFError:
                break
            if message == "exit":
                self.io_loop.add_callback(self.close_and_stop)
                break
            if self.connection is not None:
                self.io_loop.add_callback(self.connection.write_message, message)

    def on_message(self, message):
        if message is None:
            print("Disconnected from server.")
            self.io_loop.stop()
            return
        print(f"\nAES Encrypted from server: {message}")

    def close_and_stop(self):
        if self.connection is not None:
            self.connection.close()
        self.io_loop.stop()


def main():
    io_loop = tornado.ioloop.IOLoop.current()
    client = AESWebSocketClient(io_loop)
    io_loop.add_callback(client.start)
    io_loop.start()


if __name__ == "__main__":
    main()
