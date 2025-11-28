import simulation
import config

SCENARIOS = ["GOOD", "MEDIUM", "BAD", "WIFI"]
TEST_DURATION = 30

def calculate_score(results):
    avg_success = 0
    avg_recovery = 0
    total_scenarios = len(results)

    for res in results:
        avg_success += res['success_rate']
        avg_recovery += res['avg_recovery_time_ms']

    avg_success /= total_scenarios
    avg_recovery /= total_scenarios

    # Weight: Recovery time is very important.
    # Score = SuccessRate - (RecoveryTime / 5)
    # A 50ms recovery penalty is 10 points.
    score = avg_success - (avg_recovery * 0.2)
    return score

def run_batch(strategy_name, params):
    rx_config = {"strategy": strategy_name}
    rx_config.update(params)

    batch_results = []
    for scen in SCENARIOS:
        sim = simulation.Simulation(scenario=scen, duration_sec=TEST_DURATION, rx_config=rx_config)
        res = sim.run()
        batch_results.append(res)

    score = calculate_score(batch_results)
    return score, rx_config

def optimize():
    print(f"Starting Extended Optimization (Duration per step: {TEST_DURATION}s)...")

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
            timeouts = [8, 12] # Previous winner was 8. Test higher.
            scan_adds = [50000, 60000, 70000] # Around previous winner 60000
            for t in timeouts:
                for s in scan_adds:
                    param_grid.append({
                        "sync_timeout_packets": t,
                        "scan_duration_us": s
                    })

        elif strat == "RAPID_SCAN":
            timeouts = [8, 12]
            # Try dwell times that are non-harmonic to 5000 (e.g. primes)
            dwells = [1900, 2100, 2300, 2900]
            for t in timeouts:
                for d in dwells:
                    param_grid.append({
                        "sync_timeout_packets": t,
                        "rapid_dwell_us": d
                    })

        elif strat == "SLIP_SCAN":
            timeouts = [8, 12]
            # TX is 5000. Try slips.
            # 4200 (wait for TX to catch up)
            # 5800 (wait for TX to slow down relative to us)
            dwells = [4200, 4500, 5500, 5800]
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
