# network_tcp.py
import socket
import threading
from config import NODES


class TCPServer:
    def __init__(self, node_id, message_handler):
        self.node_id = node_id
        self.host, self.port = NODES[node_id]
        self.handler = message_handler
        self.running = True

    def start(self):
        # Create socket
        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

        try:
            server.bind((self.host, self.port))
            server.listen(5)
            print(f"[Net] Node {self.node_id} listening on {self.host}:{self.port}")
            threading.Thread(target=self._listen_loop, args=(server,), daemon=True).start()
        except Exception as e:
            print(f"[Net] Error binding node {self.node_id}: {e}")

    def _listen_loop(self, server):
        while self.running:
            try:
                client, addr = server.accept()
                threading.Thread(target=self._handle_client, args=(client,), daemon=True).start()
            except Exception as e:
                print(f"[Net] Server accept error: {e}")

    def _handle_client(self, client):
        with client:
            buffer = ""
            while True:
                try:
                    data = client.recv(1024).decode('utf-8')
                    if not data:
                        break
                    buffer += data
                    # Handle concatenated JSON messages separated by newlines
                    while "\n" in buffer:
                        line, buffer = buffer.split("\n", 1)
                        if line.strip():
                            self.handler(line)
                except:
                    break

    def send(self, target_id, json_msg):
        if target_id < 0 or target_id >= len(NODES): return

        target_host, target_port = NODES[target_id]
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(0.2)  # Fail fast if node is down
                s.connect((target_host, target_port))
                s.sendall((json_msg + "\n").encode('utf-8'))
        except (ConnectionRefusedError, socket.timeout):
            pass  # Node is offline, ignore
        except Exception as e:
            print(f"[Net] Send error to {target_id}: {e}")