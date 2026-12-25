import os
import socket
import ssl
import threading

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Thông tin server
server_address = ('localhost', 12345)

# Danh sách các client đã kết nối
clients = []
clients_lock = threading.Lock()


def handle_client(client_socket):
    # Thêm client vào danh sách
    with clients_lock:
        clients.append(client_socket)

    peer = client_socket.getpeername()
    print("Đã kết nối với:", peer)

    try:
        # Nhận và gửi dữ liệu
        while True:
            data = client_socket.recv(1024)
            if not data:
                break
            print("Nhận:", data.decode('utf-8'))

            # Gửi dữ liệu đến tất cả các client khác
            with clients_lock:
                other_clients = list(clients)
            for client in other_clients:
                if client != client_socket:
                    try:
                        client.send(data)
                    except OSError:
                        with clients_lock:
                            if client in clients:
                                clients.remove(client)
    except OSError:
        pass
    finally:
        print("Đã ngắt kết nối:", peer)
        with clients_lock:
            if client_socket in clients:
                clients.remove(client_socket)
        client_socket.close()


def main():
    # Tạo socket server
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind(server_address)
    server_socket.listen(5)

    print("Server đang chờ kết nối...")

    certfile = os.path.join(BASE_DIR, "certificates", "server-cert.crt")
    keyfile = os.path.join(BASE_DIR, "certificates", "server-key.key")

    # Tạo SSL context
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(certfile=certfile, keyfile=keyfile)

    # Lắng nghe các kết nối
    while True:
        client_socket, client_address = server_socket.accept()

        # Thiết lập kết nối SSL
        try:
            ssl_socket = context.wrap_socket(client_socket, server_side=True)
        except ssl.SSLError as e:
            print("Lỗi SSL handshake:", e)
            client_socket.close()
            continue

        # Bắt đầu một luồng xử lý cho mỗi client
        client_thread = threading.Thread(target=handle_client, args=(ssl_socket,), daemon=True)
        client_thread.start()


if __name__ == "__main__":
    main()
