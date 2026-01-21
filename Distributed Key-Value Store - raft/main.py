# main.py
import time
import threading
from config import NUM_NODES
from raft import RaftNode
from client import send_request # Use client's TCP sender instead of 'bus'

def run_simulation():
    print(f"Booting up {NUM_NODES} node cluster...")
    nodes = []

    # 1. Start Nodes
    for i in range(NUM_NODES):
        node = RaftNode(i)
        nodes.append(node)
        node.start()

    # 2. Wait for Leader Election (approx 3-4s)
    print("Waiting for leader election...")
    time.sleep(4)

    # 3. Identify Leader
    leader = None
    for n in nodes:
        if n.state == "Leader":
            leader = n
            break

    if leader:
        # 4. Simulate Client Write using TCP
        print(f"\n--- Client sending request to Leader {leader.id} ---")
        # Use the existing send_request function from client.py
        send_request(leader.id, "username", "root_user")
    else:
        print("No leader elected yet (Try increasing timeout in config.py)")

    # 5. Keep running to show replication
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("Shutting down...")

if __name__ == "__main__":
    run_simulation()