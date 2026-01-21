# messages.py
import json


class LogEntry:
    def __init__(self, term, key, value):
        self.term = term
        self.key = key
        self.value = value

    def to_dict(self):
        return {"term": self.term, "key": self.key, "value": self.value}


class RPC:
    def __init__(self, type, sender, term, payload=None):
        self.type = type  # "VoteRequest", "VoteResponse", "AppendEntries", "ClientRequest"
        self.sender = sender  # Node ID of sender
        self.term = term  # Current term of sender
        self.payload = payload  # Payload data

    def to_json(self):
        # Flatten payload if it's a LogEntry object
        p = self.payload
        if hasattr(p, 'to_dict'):
            p = p.to_dict()

        data = {
            "type": self.type,
            "sender": self.sender,
            "term": self.term,
            "payload": p
        }
        return json.dumps(data)

    @staticmethod
    def from_json(json_str):
        try:
            d = json.loads(json_str)
        except json.JSONDecodeError:
            return None

        payload = d.get("payload")

        # Reconstruct LogEntry if payload looks like one
        if isinstance(payload, dict) and "key" in payload and "value" in payload:
            payload = LogEntry(payload["term"], payload["key"], payload["value"])

        return RPC(d["type"], d["sender"], d["term"], payload)