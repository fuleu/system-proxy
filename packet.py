from dataclasses import dataclass

@dataclass
class Packet:
    seq: int          # Sequence number
    hop_index: int    # Index in the hopping table (0-7)
    channel: int      # Actual frequency/channel
    timestamp: int    # Time when packet was sent (us)
    payload: str = "" # Data
    is_ack: bool = False
