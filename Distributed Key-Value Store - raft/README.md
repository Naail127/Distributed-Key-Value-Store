# Raft Distributed Key-Value Store

A simplified Python implementation of the Raft consensus algorithm utilizing TCP sockets for inter-node communication.

## File Overview

* **`config.py`**: Configuration defining the cluster topology (5 nodes on localhost ports 5000-5004) and election timeouts.
* **`raft.py`**: Contains the core Raft logic for Leader Election, Heartbeats, and Log Replication.
* **`network_tcp.py`**: Manages the threaded TCP server and socket connections for message passing.
* **`messages.py`**: Defines `LogEntry` and `RPC` classes with JSON serialization methods.
* **`server.py`**: The entry point to launch a single Raft node process.
* **`client.py`**: A CLI tool that connects to the cluster to send write requests (`key=value`).
* **`main.py`**: A simulation script that starts all nodes in a single process and performs a test write.

## Usage

### Method 1: Local Simulation
Run the simulation script to boot the full cluster within a single process and trigger an automatic client request:
```bash
python main.py