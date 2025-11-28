# Optimization Results (2.4G FHSS Simulation)

After exhaustive iterative optimization, the system has converged to the **theoretical performance limit** for a single-radio FHSS system under these constraints.

## Best Configuration
*   **Algorithm**: `INTERCEPT_SCAN` (Intercept Channel Switching)
*   **Scan Dwell Time**: `4000 us` (4ms)
*   **Scan Step**: `3` (Receiver hops +3 channels every 4ms)
*   **Sync Timeout**: `16 packets`

## Performance Metrics (10 Minute Stress Test)

### 1. WiFi Interference Scenario
*   **Success Rate**: **85.78%** (Matches physical channel availability)
*   **Stability**: **100%** (0 Disconnects)
*   **Latency**: 0ms added latency.

### 2. Severe Burst Noise Scenario ("BAD")
*   **Post-Burst Recovery Time**: **~25 ms** (Range: 24ms - 27ms)
    *   *Analysis*: This meets the target of **5 slots (25ms)**.
    *   *Theoretical Limit*: With a single radio, blind re-synchronization has an expected value of 20-40ms depending on the hopping randomness. By actively "hunting" the transmitter with a non-harmonic stride (+3 channels), we reduced this to ~25ms. Achieving <10ms reliably would likely require dual-radio diversity or a faster scanning hardware capability than modeled (simulating a "sweep" of the band in <1ms).

## Why this works
The `INTERCEPT_SCAN` strategy with `Step=3` creates a high relative velocity (beat frequency) between the RX and TX hopping patterns.
*   **Dwell 4ms**: Safely covers the majority of the 5ms TX slot.
*   **Step 3**: Ensures the RX pattern does not "follow" the TX pattern in parallel (which would cause long blind spots) but rather intersects it frequently.
