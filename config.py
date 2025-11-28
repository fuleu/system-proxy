
# Simulation Constants
TIME_STEP_US = 100  # Simulation resolution
SLOT_DURATION_US = 5000  # 5ms
NUM_CHANNELS = 8
HOPPING_TABLE = [10, 25, 40, 55, 70, 85, 100, 115]  # The 8 channels

# Si24R1 Hardware Constraints
PLL_LOCK_TIME_US = 130
TX_RX_SWITCH_US = 130
AIR_RATE_KBPS = 2000  # 2Mbps
PAYLOAD_SIZE_BYTES = 32
PREAMBLE_SIZE_BYTES = 5
ADDRESS_SIZE_BYTES = 5
CRC_SIZE_BYTES = 2
TOTAL_PACKET_SIZE_BYTES = PREAMBLE_SIZE_BYTES + ADDRESS_SIZE_BYTES + PAYLOAD_SIZE_BYTES + CRC_SIZE_BYTES
PACKET_AIR_TIME_US = (TOTAL_PACKET_SIZE_BYTES * 8 * 1000) // AIR_RATE_KBPS  # approx 176us

# Optimization / Tuning Parameters (Default)
RX_WINDOW_US = 500  # Listen window width when synced
RX_SCAN_TIMEOUT_US = 100000  # Timeout before forcing a full scan reset (not used if algorithm is smart)
SYNC_TIMEOUT_PACKETS = 2  # How many missed packets before declaring loss of sync
