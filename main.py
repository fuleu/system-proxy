import simulation
import config

SCENARIOS = ["GOOD", "MEDIUM", "BAD", "WIFI"]
TEST_DURATION = 30

def calculate_stability_score(results):
    """
    Score focused on STABILITY (Minimizing Disconnects).
    """
    avg_success = 0
    avg_recovery = 0
    total_disconnects = 0
    total_scenarios = len(results)

    for res in results:
        avg_success += res['success_rate']
        avg_recovery += res['avg_recovery_time_ms']
        total_disconnects += res['recovery_events']

    avg_success /= total_scenarios
    avg_recovery /= total_scenarios

    # New Scoring Formula:
    # Base: Success Rate (0-100)
    # Penalty 1: Recovery Events. Huge penalty. We want this to be 0.
    # Penalty 2: Recovery Time.

    # 1 Disconnect per 30s test -> -10 points
    # 100ms avg recovery -> -2 points

    score = avg_success - (total_disconnects * 5) - (avg_recovery * 0.05)
    return score

def run_batch(strategy_name, params):
    rx_config = {"strategy": strategy_name}
    rx_config.update(params)

    batch_results = []
    for scen in SCENARIOS:
        sim = simulation.Simulation(scenario=scen, duration_sec=TEST_DURATION, rx_config=rx_config)
        res = sim.run()
        batch_results.append(res)

    score = calculate_stability_score(batch_results)
    return score, rx_config

def optimize():
    print(f"Starting Stability Optimization (Duration per step: {TEST_DURATION}s)...")

    best_overall_score = -9999
    best_overall_config = None
    best_algorithm = None

    strategies_to_test = ["PARK_AND_WAIT", "RAPID_SCAN", "SLIP_SCAN"]

    for strat in strategies_to_test:
        print(f"\n\n>>> Optimizing Strategy: {strat} <<<")

        current_best_score = -9999
        current_best_params = None

        param_grid = []

        if strat == "PARK_AND_WAIT":
            # Test "Smart Park" (short waits) vs "Deep Park" (long waits)
            # TX Cycle = 40ms.
            # 10ms = check 2 slots? Too risky.
            # 45ms = standard.
            # 90ms = double sure.
            timeouts = [8, 16]
            scan_adds = [5000, 20000, 50000] # + Slot*8
            for t in timeouts:
                for s in scan_adds:
                    param_grid.append({
                        "sync_timeout_packets": t,
                        "scan_duration_us": (config.NUM_CHANNELS * config.SLOT_DURATION_US) + s
                    })

        elif strat == "RAPID_SCAN":
            timeouts = [8, 16]
            # Primes and non-harmonics
            dwells = [1100, 1300, 1700, 2300, 2900, 3100, 3700]
            for t in timeouts:
                for d in dwells:
                    param_grid.append({
                        "sync_timeout_packets": t,
                        "rapid_dwell_us": d
                    })

        elif strat == "SLIP_SCAN":
            timeouts = [8, 16]
            # TX=5000.
            dwells = [4100, 4300, 4700, 5300, 5700, 5900]
            for t in timeouts:
                for d in dwells:
                    param_grid.append({
                        "sync_timeout_packets": t,
                        "slip_dwell_us": d
                    })

        # Run Grid Search
        for params in param_grid:
            score, cfg = run_batch(strat, params)
            print(f"  Config: {params} -> Score: {score:.2f}")

            if score > current_best_score:
                current_best_score = score
                current_best_params = params

        print(f"--- Best for {strat}: Score {current_best_score:.2f} ---")

        if current_best_score > best_overall_score:
            best_overall_score = current_best_score
            best_overall_config = current_best_params
            best_algorithm = strat

    print("\n===============================")
    print("GLOBAL OPTIMIZATION COMPLETE")
    print("===============================")
    print(f"Winner Algorithm: {best_algorithm}")
    print(f"Best Configuration: {best_overall_config}")
    print(f"Final Score: {best_overall_score:.2f}")

if __name__ == "__main__":
    optimize()
