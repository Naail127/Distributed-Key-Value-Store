# client.py
import socket
import json
import sys
from config import NODES


def send_request(node_id, key, value):
    host, port = NODES[node_id]

    # Construct the raw JSON message
    # Sender -1 indicates external client
    msg = {
        "type": "ClientRequest",
        "sender": -1,
        "term": 0,
        "payload": {"term": 0, "key": key, "value": value}
    }
    json_msg = json.dumps(msg) + "\n"

    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(1)
            s.connect((host, port))
            s.sendall(json_msg.encode('utf-8'))
            print(f"Sent to Node {node_id}: {key}={value}")
            return True
    except ConnectionRefusedError:
        print(f"Node {node_id} is down.")
        return False
    except Exception as e:
        print(f"Error: {e}")
        return False


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python client.py <key> <value>")
        sys.exit(1)

    key = sys.argv[1]
    val = sys.argv[2]

    print(f"Attempting to write {key}={val}...")

    # Attempt to write to any node (the cluster will ignore if not leader in this version,
    # or ideally redirect). We just broadcast to find the leader for simplicity.
    success = False
    for i in range(len(NODES)):
        if send_request(i, key, val):
            success = True

    if not success:
        print("Could not connect to any nodes.")