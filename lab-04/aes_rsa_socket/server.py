from Crypto.Cipher import AES, PKCS1_OAEP
from Crypto.PublicKey import RSA
from Crypto.Random import get_random_bytes
from Crypto.Util.Padding import pad, unpad
import socket
import threading
import hashlib

# List of connected clients
clients = []
clients_lock = threading.Lock()


# Function to encrypt message
def encrypt_message(key, message):
    cipher = AES.new(key, AES.MODE_CBC)
    ciphertext = cipher.encrypt(pad(message.encode(), AES.block_size))
    return cipher.iv + ciphertext


# Function to decrypt message
def decrypt_message(key, encrypted_message):
    iv = encrypted_message[:AES.block_size]
    ciphertext = encrypted_message[AES.block_size:]
    cipher = AES.new(key, AES.MODE_CBC, iv)
    decrypted_message = unpad(cipher.decrypt(ciphertext), AES.block_size)
    return decrypted_message.decode()


# Function to handle client connection
def handle_client(client_socket, client_address, server_key):
    print(f"Connected with {client_address}")
    aes_key = None
    try:
        # Send server's public key to client
        client_socket.send(server_key.publickey().export_key(format='PEM'))

        # Receive client's public key
        client_key_data = client_socket.recv(2048)
        if not client_key_data:
            return
        client_received_key = RSA.import_key(client_key_data)

        # Generate AES key for message encryption
        aes_key = get_random_bytes(16)

        # Encrypt the AES key using the client's public key
        cipher_rsa = PKCS1_OAEP.new(client_received_key)
        encrypted_aes_key = cipher_rsa.encrypt(aes_key)
        client_socket.send(encrypted_aes_key)

        # Add client to the list
        with clients_lock:
            clients.append((client_socket, aes_key))

        while True:
            encrypted_message = client_socket.recv(1024)
            if not encrypted_message:
                break
            decrypted_message = decrypt_message(aes_key, encrypted_message)
            print(f"Received from {client_address}: {decrypted_message}")

            if decrypted_message == "exit":
                break

            # Send received message to all other clients
            with clients_lock:
                other_clients = list(clients)
            for client, key in other_clients:
                if client != client_socket:
                    try:
                        encrypted = encrypt_message(key, decrypted_message)
                        client.send(encrypted)
                    except OSError:
                        pass
    except (ConnectionResetError, ConnectionAbortedError, OSError, ValueError):
        pass
    finally:
        if aes_key is not None:
            with clients_lock:
                if (client_socket, aes_key) in clients:
                    clients.remove((client_socket, aes_key))
        client_socket.close()
        print(f"Connection with {client_address} closed")


def main():
    # Initialize server socket
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind(('localhost', 12345))
    server_socket.listen(5)

    # Generate RSA key pair
    server_key = RSA.generate(2048)
    print("Server is listening on localhost:12345...")

    # Accept and handle client connections
    while True:
        client_socket, client_address = server_socket.accept()
        client_thread = threading.Thread(
            target=handle_client,
            args=(client_socket, client_address, server_key),
            daemon=True,
        )
        client_thread.start()


if __name__ == "__main__":
    main()
