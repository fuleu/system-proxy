import config
from packet import Packet

class Transmitter:
    def __init__(self):
        self.hop_idx = 0
        self.seq_num = 0
        self.next_tx_time = 0

    def step(self, current_time):
        """
        Returns a Packet if it's time to transmit, otherwise None.
        """
        if current_time >= self.next_tx_time:
            # Create Packet
            channel = config.HOPPING_TABLE[self.hop_idx]
            pkt = Packet(
                seq=self.seq_num,
                hop_index=self.hop_idx,
                channel=channel,
                timestamp=current_time
            )

            # Update state for next transmission
            self.seq_num += 1
            self.hop_idx = (self.hop_idx + 1) % config.NUM_CHANNELS
            self.next_tx_time += config.SLOT_DURATION_US

            return pkt
        return None
