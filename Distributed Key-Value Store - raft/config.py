# config.py

# List of (Host, Port) for each node ID (0-4)
NODES = [
    ("localhost", 5000),
    ("localhost", 5001),
    ("localhost", 5002),
    ("localhost", 5003),
    ("localhost", 5004),
]

NUM_NODES = len(NODES) # <--- ADD THIS LINE

HEARTBEAT_INTERVAL = 0.5
ELECTION_TIMEOUT_MIN = 1.5
ELECTION_TIMEOUT_MAX = 3.0
DB_PATH_PREFIX = "node_"