# raft.py
import threading
import time
import random
from config import *
from messages import LogEntry, RPC
from network_tcp import TCPServer


class RaftNode:
    def __init__(self, node_id):
        self.id = node_id
        self.peers = [i for i in range(len(NODES)) if i != node_id]

        # State
        self.state = "Follower"
        self.current_term = 0
        self.voted_for = None
        self.log = []
        self.store = {}

        # Timers
        self.last_heartbeat = time.time()
        self.votes_received = 0

        # Network
        self.server = TCPServer(node_id, self.on_message_received)

    def start(self):
        self.server.start()
        threading.Thread(target=self.run_loop, daemon=True).start()

    def run_loop(self):
        while True:
            # Election Logic (Follower/Candidate)
            if self.state != "Leader":
                timeout = random.uniform(ELECTION_TIMEOUT_MIN, ELECTION_TIMEOUT_MAX)
                if time.time() - self.last_heartbeat > timeout:
                    self.start_election()

            # Leader Heartbeat Logic
            if self.state == "Leader":
                self.broadcast_heartbeat()
                time.sleep(HEARTBEAT_INTERVAL)

            time.sleep(0.1)

    def on_message_received(self, msg_str):
        msg = RPC.from_json(msg_str)
        if not msg: return

        # Universal Step Down Rule
        if msg.term > self.current_term:
            self.current_term = msg.term
            self.state = "Follower"
            self.voted_for = None

        # RPC Handling
        if msg.type == "VoteRequest":
            self.handle_vote_request(msg)
        elif msg.type == "VoteResponse":
            self.handle_vote_response(msg)
        elif msg.type == "AppendEntries":
            self.handle_append_entries(msg)
        elif msg.type == "ClientRequest":
            self.handle_client_request(msg)

    def handle_vote_request(self, msg):
        grant = False
        if (self.voted_for is None or self.voted_for == msg.sender) and msg.term >= self.current_term:
            self.voted_for = msg.sender
            grant = True
            self.last_heartbeat = time.time()

        self.send(msg.sender, RPC("VoteResponse", self.id, self.current_term, grant))

    def handle_vote_response(self, msg):
        if self.state == "Candidate" and msg.payload is True:
            self.votes_received += 1
            if self.votes_received > len(NODES) / 2:
                print(f"--- I am LEADER (Term {self.current_term}) ---")
                self.state = "Leader"
                self.broadcast_heartbeat()

    def handle_append_entries(self, msg):
        if msg.term >= self.current_term:
            self.state = "Follower"
            self.last_heartbeat = time.time()
            if msg.payload:
                entry = msg.payload
                self.log.append(entry)
                self.store[entry.key] = entry.value
                print(f"COMMITTED: {entry.key} = {entry.value}")

    def handle_client_request(self, msg):
        if self.state == "Leader":
            entry = msg.payload
            print(f"Leader processing write: {entry.key}={entry.value}")
            # In real Raft, we wait for replication before committing.
            # Simplified: Commit locally then broadcast.
            self.log.append(entry)
            self.store[entry.key] = entry.value
            self.broadcast_log(entry)

    def start_election(self):
        self.state = "Candidate"
        self.current_term += 1
        self.voted_for = self.id
        self.votes_received = 1
        self.last_heartbeat = time.time()
        print(f"Starting Election: Term {self.current_term}")
        for peer in self.peers:
            self.send(peer, RPC("VoteRequest", self.id, self.current_term))

    def broadcast_heartbeat(self):
        for peer in self.peers:
            self.send(peer, RPC("AppendEntries", self.id, self.current_term))

    def broadcast_log(self, entry):
        for peer in self.peers:
            self.send(peer, RPC("AppendEntries", self.id, self.current_term, payload=entry))

    def send(self, target_id, rpc_obj):
        self.server.send(target_id, rpc_obj.to_json())