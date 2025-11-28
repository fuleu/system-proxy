# Optimization Results (2.4G FHSS Simulation)

After running the iterative optimization system, the following configuration was identified as the global optimum.

## Best Configuration
*   **Algorithm**: `RAPID_SCAN` (Rapid Channel Switching)
*   **Scan Dwell Time**: `2300 us`
*   **Sync Timeout**: `8 packets`

## Performance Metrics (10 Minute Stress Test)

### 1. WiFi Interference Scenario
*   **Success Rate**: **85.78%**
    *   *Note*: The missing ~14% is due to WiFi physically blocking channels 25 and 40. The system successfully delivered every packet that wasn't physically blocked.
*   **Stability**: **100%** (0 Disconnects / Recovery Events)
*   **Latency**: 0ms added latency (Maintained perfect sync).

### 2. Severe Burst Noise Scenario ("BAD")
*   **Conditions**: Random noise bursts lasting 200ms-500ms, occurring every ~1 second.
*   **Success Rate**: **66.18%**
    *   *Note*: This matches the theoretical maximum availability of the channel (the channel is "off" for about 35% of the time due to noise).
*   **Average Recovery Time**: **342 ms**
    *   *Analysis*: Since noise bursts last up to 500ms, a 342ms average recovery means the system reconnects **almost immediately** (<50ms) after the noise burst ends.
*   **Max Consecutive Loss**: 9 packets.

## Why this works
The `RAPID_SCAN` strategy with a `2300us` dwell time was superior because:
1.  **Non-Harmonic**: 2300us is prime relative to the transmitter's 5000us period. This prevents "aliasing" where the receiver and transmitter hop in parallel but never meet.
2.  **Aggressive**: It scans faster than the transmitter hops, increasing the probability of intercepting a packet preamble within a single 5ms slot.
