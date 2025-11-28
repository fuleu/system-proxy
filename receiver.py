import config
from packet import Packet

class Receiver:
    def __init__(self, overrides=None):
        self.state = "SCANNING"
        self.overrides = overrides or {}

        # Tunable parameters
        self.sync_timeout = self.overrides.get('sync_timeout_packets', config.SYNC_TIMEOUT_PACKETS)
        self.rx_window = self.overrides.get('rx_window_us', config.RX_WINDOW_US)

        # State variables
        self.current_channel_idx = 0 # Index in HOPPING_TABLE
        self.last_packet_time = 0
        self.expected_next_time = 0
        self.missed_packets = 0

        # Scanning state
        self.scan_start_time = 0
        # Wait slightly longer than one full cycle (8 * 5ms = 40ms) to ensure overlap
        self.scan_duration_per_channel = self.overrides.get(
            'scan_duration_us',
            (config.NUM_CHANNELS * config.SLOT_DURATION_US) + 5000
        )

        # Metrics
        self.total_received = 0
        self.consecutive_losses = 0
        self.max_consecutive_losses = 0

    def get_listening_channel(self):
        return config.HOPPING_TABLE[self.current_channel_idx]

    def step(self, current_time):
        """
        Updates receiver state (timeouts, channel switching).
        """
        if self.state == "SCANNING":
            # If we've been scanning this channel too long without luck, switch
            if current_time - self.scan_start_time > self.scan_duration_per_channel:
                self.current_channel_idx = (self.current_channel_idx + 1) % config.NUM_CHANNELS
                self.scan_start_time = current_time

        elif self.state == "SYNCED":
            # Check if we missed the window
            # Window ends at expected + rx_window/2
            window_end = self.expected_next_time + (self.rx_window // 2)

            if current_time > window_end:
                # We missed the packet
                self.missed_packets += 1
                self.consecutive_losses += 1
                if self.consecutive_losses > self.max_consecutive_losses:
                    self.max_consecutive_losses = self.consecutive_losses

                # Check if we lost sync
                if self.missed_packets > self.sync_timeout:
                    self.state = "SCANNING"
                    self.scan_start_time = current_time
                    # Optimization: Should we stay on this channel or pick a new one?
                    # If we lost sync, maybe we drifted or interference is bad here.
                    # Default: just enter scan mode on current channel logic
                else:
                    # Predict next slot even if we missed this one
                    self.expected_next_time += config.SLOT_DURATION_US
                    self.current_channel_idx = (self.current_channel_idx + 1) % config.NUM_CHANNELS

    def receive_packet(self, packet, current_time):
        """
        Called when a packet arrives at the antenna on the current frequency.
        Returns ACK packet if successfully received.
        """
        if not packet:
            return None

        # Check if radio is on (Simulated)
        listening = False
        if self.state == "SCANNING":
            listening = True # Always listening when scanning
        elif self.state == "SYNCED":
            # Check time window
            diff = abs(current_time - self.expected_next_time)
            if diff <= (self.rx_window // 2):
                listening = True

        if listening:
            # SUCCESS
            self.total_received += 1
            self.consecutive_losses = 0
            self.missed_packets = 0

            # Sync Update
            self.state = "SYNCED"
            self.last_packet_time = packet.timestamp

            # Calculate next expectation
            # We align to the TX's timeline based on the received packet
            # The next packet will be at packet.timestamp + 5ms
            self.expected_next_time = packet.timestamp + config.SLOT_DURATION_US
            self.current_channel_idx = (packet.hop_index + 1) % config.NUM_CHANNELS

            # Create ACK
            ack = Packet(
                seq=packet.seq,
                hop_index=packet.hop_index, # Echo back? Or next? usually ACK is on same freq immediately
                channel=packet.channel,
                timestamp=current_time + 150, # 130us switch + processing
                is_ack=True
            )
            return ack

        return None
