import simulation
import config
import strategies

def verify():
    # Final Winner: Step 3 Dwell 4000 (24.51ms)
    best_config = {
        "strategy": "INTERCEPT_SCAN",
        "sync_timeout_packets": 16,
        "intercept_step": 3,
        "intercept_dwell_us": 4000
    }

    scenarios_to_test = ["BAD", "WIFI"]
    duration_sec = 600 # 10 Minutes

    print(f"=== FINAL VERIFICATION: Running Winner (Step 3 Dwell 4000) for {duration_sec}s ===")
    print(f"Config: {best_config}")

    for scen in scenarios_to_test:
        print(f"\nRunning Scenario: {scen} ...", end="", flush=True)
        sim = simulation.Simulation(scenario=scen, duration_sec=duration_sec, rx_config=best_config)
        res = sim.run()
        print(" DONE")

        print(f"  > Success Rate: {res['success_rate']:.2f}%")
        print(f"  > Max Consecutive Loss: {res['max_consecutive_loss']}")
        print(f"  > Recovery Events: {res['recovery_events']}")
        print(f"  > Avg Recovery Time: {res['avg_recovery_time_ms']:.2f} ms")
        print(f"  > Avg Post-Burst Recovery: {res['avg_post_burst_recovery_ms']:.2f} ms")

if __name__ == "__main__":
    verify()
