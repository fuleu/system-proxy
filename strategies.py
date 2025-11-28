import config
import random

class ScanStrategy:
    def __init__(self, overrides=None):
        self.overrides = overrides or {}
        self.current_channel_idx = 0
        self.scan_start_time = 0

    def reset(self, current_time):
        self.scan_start_time = current_time
        self.current_channel_idx = random.randint(0, config.NUM_CHANNELS - 1)

    def update(self, current_time):
        """
        Called every time step.
        Returns the current channel index to listen on.
        """
        raise NotImplementedError

class ParkAndWaitStrategy(ScanStrategy):
    """
    Stays on one channel for slightly more than a full hopping cycle (e.g., 40ms+).
    Guarantees intercepting the transmitter if the channel is clean.
    """
    def __init__(self, overrides=None):
        super().__init__(overrides)
        # Default: 1 cycle (40ms) + 5ms buffer
        self.duration = self.overrides.get(
            'scan_duration_us',
            (config.NUM_CHANNELS * config.SLOT_DURATION_US) + 5000
        )

    def update(self, current_time):
        if current_time - self.scan_start_time > self.duration:
            # Move to next channel
            self.current_channel_idx = (self.current_channel_idx + 1) % config.NUM_CHANNELS
            self.scan_start_time = current_time

        return self.current_channel_idx

class InterceptScanStrategy(ScanStrategy):
    """
    Hops with a specific stride (step) to try and intercept the TX pattern.
    TX Hops +1.
    If RX Hops +2, relative speed is 1.
    If RX Hops +0 (Park), relative speed is 1.
    If RX Hops +1 (Match), relative speed is 0.
    """
    def __init__(self, overrides=None):
        super().__init__(overrides)
        self.step = self.overrides.get('intercept_step', 1)
        self.dwell_time = self.overrides.get('intercept_dwell_us', 5000)

    def update(self, current_time):
        if current_time - self.scan_start_time > self.dwell_time:
            self.current_channel_idx = (self.current_channel_idx + self.step) % config.NUM_CHANNELS
            self.scan_start_time = current_time

        return self.current_channel_idx

class SlipScanStrategy(ScanStrategy):
    """
    Hops through the channels with a period slightly different from the TX.
    This creates a 'beat frequency' or 'sliding window' effect, ensuring
    intersection without staying on a bad channel for too long.
    """
    def __init__(self, overrides=None):
        super().__init__(overrides)
        # Default slip: 90% or 110% of slot duration
        # If TX is 5000us.
        # If Slip is 4500us.
        # Hop 0: TX=0-5k, RX=0-4.5k (Match)
        # Hop 1: TX=5k-10k, RX=4.5k-9k (Overlap 4.5-5.0, 5.0-9.0)
        self.dwell_time = self.overrides.get('slip_dwell_us', 4200)

    def update(self, current_time):
        if current_time - self.scan_start_time > self.dwell_time:
            self.current_channel_idx = (self.current_channel_idx + 1) % config.NUM_CHANNELS
            self.scan_start_time = current_time

        return self.current_channel_idx

class RapidScanStrategy(ScanStrategy):
    """
    Switches channels very quickly to try to catch a packet "on the fly".
    Good for avoiding being stuck on a bad channel for 45ms,
    but risky because you might hop away just as the packet arrives.
    """
    def __init__(self, overrides=None):
        super().__init__(overrides)
        # Default: very short dwell time (e.g., 2ms)
        # If TX sends for ~200us every 5ms.
        self.dwell_time = self.overrides.get('rapid_dwell_us', 2000)

    def update(self, current_time):
        if current_time - self.scan_start_time > self.dwell_time:
            self.current_channel_idx = (self.current_channel_idx + 1) % config.NUM_CHANNELS
            self.scan_start_time = current_time

        return self.current_channel_idx
