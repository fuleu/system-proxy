import simulation
import config

SCENARIOS = ["GOOD", "MEDIUM", "BAD", "WIFI"]
DURATION_SEC = 600  # 10 minutes

def optimize():
    print(f"Starting Optimization over {SCENARIOS}")

    # We can iterate over parameters here.
    # For now, let's run the baseline for all scenarios.

    results = {}

    # Example parameter sweep: Sync Timeout
    # 2 is aggressive, 5 is lenient.
    for timeout in [2, 5, 10]:
        print(f"\n--- Testing Sync Timeout: {timeout} ---")
        rx_config = {"sync_timeout_packets": timeout}

        for scen in SCENARIOS:
            print(f"Running {scen}...", end="", flush=True)
            sim = simulation.Simulation(scenario=scen, duration_sec=DURATION_SEC, rx_config=rx_config)
            res = sim.run()
            print(" Done.")
            print(f"  Success: {res['success_rate']:.2f}% | Max Loss: {res['max_consecutive_loss']} | Avg Recov: {res['avg_recovery_time_ms']:.2f}ms")

if __name__ == "__main__":
    optimize()
