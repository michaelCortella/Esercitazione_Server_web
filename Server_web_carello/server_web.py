import socket
import threading
import yaml

def handle_client(client_socket:socket.socket, client_address):
    try:
        # 1. Ricezione (buffer di 4096 byte come suggerito nel manuale)
        request = client_socket.recv(4096).decode('utf-8')
        if not request:
            print("Richiesta assente")

        for route in Configurazione['routes']:
            if route['path'] == request.split()[1]:
                File = route['file']

        with open(File, "rb") as html_file:
            html_body = html_file.read()

        response = "HTTP/1.1 200 OK\r\n"
        response += "Content-Type: text/html; charset=utf-8\r\n"
        response += "\r\n" # Riga vuota obbligatoria

        # 4. Invio della risposta
        client_socket.sendall(response.encode('utf-8'))
        client_socket.sendall(html_body)

    except FileNotFoundError:
        error_msg = "HTTP/1.1 404 Not Found\r\n content-type: text/html\r\n\r\n<h1>File non trovato</h1>".encode()
        client_socket.sendall(error_msg)
    except Exception as e:
        print(f"Errore con il client {client_address}: {e}")
    finally:
        # 5. Chiusura corretta della connessione (Capitolo 3.7)
        client_socket.close()

try:
    with open("server_config.yaml", "r") as file_yaml:
        Configurazione = yaml.safe_load(file_yaml)
        print(Configurazione)

except FileNotFoundError as fnf:
    print(f"Errore, file non trovato: {fnf}")

Host = f"{Configurazione['server']['host']}"
Porta = int(f"{Configurazione['server']['port']}")



Server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
Server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
Server_socket.bind((Host, Porta))
Server_socket.listen(5)
print("Server in ascolto: ")


while True:
    client_socket, client_address = Server_socket.accept()
    client_Thread = threading.Thread(target=handle_client, args=(client_socket, client_address), daemon=True)
    client_Thread.start()
    



