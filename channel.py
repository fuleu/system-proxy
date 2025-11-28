import random
import config

class ChannelEnvironment:
    def __init__(self, scenario="GOOD"):
        self.scenario = scenario
        self.current_time = 0

        # Burst Noise State
        self.burst_active = False
        self.burst_end_time = 0
        self.last_burst_end_time = 0 # To track recovery speed

        # WiFi State
        self.wifi_active = False
        self.wifi_next_toggle = 0
        self.wifi_period_on = 3000   # 3ms busy
        self.wifi_period_off = 7000  # 7ms idle
        self.wifi_channels = [25, 40] # Channels affected by WiFi

        # Scenario Params
        if scenario == "GOOD":
            self.base_loss_rate = 0.02
            self.burst_prob = 0.0
        elif scenario == "MEDIUM":
            self.base_loss_rate = 0.05
            # Target: ~0.5 bursts/sec. Steps/sec = 10000. Prob = 0.5/10000 = 0.00005
            self.burst_prob = 0.00005
            self.burst_min_dur = 50000  # 50ms
            self.burst_max_dur = 200000 # 200ms
        elif scenario == "BAD":
            self.base_loss_rate = 0.10
            # Target: ~1 burst/sec. Prob = 1/10000 = 0.0001
            self.burst_prob = 0.0001
            self.burst_min_dur = 200000 # 200ms
            self.burst_max_dur = 500000 # 500ms
        elif scenario == "WIFI":
            self.base_loss_rate = 0.02
            self.burst_prob = 0.0
            # WiFi logic handled separately
        else:
            self.base_loss_rate = 0.0
            self.burst_prob = 0.0

    def update_time(self, time_us):
        self.current_time = time_us

        # Update Burst State
        if self.burst_active:
            if self.current_time >= self.burst_end_time:
                self.burst_active = False
                self.last_burst_end_time = self.current_time
        else:
            if self.scenario in ["MEDIUM", "BAD"] and random.random() < self.burst_prob:
                duration = random.randint(self.burst_min_dur, self.burst_max_dur)
                self.burst_active = True
                self.burst_end_time = self.current_time + duration

        # Update WiFi State
        if self.scenario == "WIFI":
            if self.current_time >= self.wifi_next_toggle:
                self.wifi_active = not self.wifi_active
                duration = self.wifi_period_on if self.wifi_active else self.wifi_period_off
                self.wifi_next_toggle = self.current_time + duration

    def can_deliver(self, packet):
        # 1. Burst Interference (Global block)
        if self.burst_active:
            return False

        # 2. WiFi Interference (Channel specific)
        if self.scenario == "WIFI" and self.wifi_active:
            if packet.channel in self.wifi_channels:
                return False

        # 3. Random Packet Loss
        if random.random() < self.base_loss_rate:
            return False

        return True
