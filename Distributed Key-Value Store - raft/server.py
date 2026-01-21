# server.py
import sys
import time
from raft import RaftNode

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python server.py <node_id>")
        sys.exit(1)

    node_id = int(sys.argv[1])
    node = RaftNode(node_id)
    node.start()

    # Keep main thread alive
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("Stopping...")