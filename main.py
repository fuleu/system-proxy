import simulation
import config

SCENARIOS = ["GOOD", "MEDIUM", "BAD", "WIFI"]
TEST_DURATION = 30

def calculate_recovery_target_score(results):
    """
    Score focused on 10-25ms RECOVERY TARGET.
    """
    total_post_burst_recov = 0
    valid_scenarios = 0
    total_success = 0

    for res in results:
        # Only care about scenarios where bursts actually happen (BAD/MEDIUM)
        # But we aggregate all.
        if res['avg_post_burst_recovery_ms'] > 0:
            total_post_burst_recov += res['avg_post_burst_recovery_ms']
            valid_scenarios += 1
        total_success += res['success_rate']

    avg_recov = total_post_burst_recov / valid_scenarios if valid_scenarios > 0 else 9999

    # Target: < 25ms.
    # Score formula:
    # If Recov < 25ms: Score = 100 + (25 - Recov)
    # If Recov > 25ms: Score = 100 - (Recov - 25) * 5 (Heavy penalty)

    if avg_recov <= 25:
        score = 100 + (25 - avg_recov)
    else:
        score = 100 - (avg_recov - 25) * 2

    # Tie breaker: Success rate
    score += (total_success / len(results)) * 0.1

    return score

def run_batch(strategy_name, params):
    rx_config = {"strategy": strategy_name}
    rx_config.update(params)

    batch_results = []
    for scen in SCENARIOS:
        sim = simulation.Simulation(scenario=scen, duration_sec=TEST_DURATION, rx_config=rx_config)
        res = sim.run()
        batch_results.append(res)

    score = calculate_recovery_target_score(batch_results)
    return score, rx_config

def optimize():
    print(f"Starting Recovery-Focused Optimization (Target: 10-25ms post-burst)...")

    best_overall_score = -9999
    best_overall_config = None
    best_algorithm = None

    strategies_to_test = ["PARK_AND_WAIT", "RAPID_SCAN", "INTERCEPT_SCAN"]

    for strat in strategies_to_test:
        print(f"\n\n>>> Optimizing Strategy: {strat} <<<")

        current_best_score = -9999
        current_best_params = None

        param_grid = []

        if strat == "PARK_AND_WAIT":
            # To catch within 25ms:
            # We need to stay on channel at least 5ms?
            # Or stay on channel 40ms?
            # If we stay 40ms, avg wait is 20ms. Fits.
            # If we stay 20ms, we might miss it if we are out of phase.
            timeouts = [16]
            # Dwell times
            dwells = [20000, 40000, 45000, 60000]
            for t in timeouts:
                for d in dwells:
                    param_grid.append({
                        "sync_timeout_packets": t,
                        "scan_duration_us": d
                    })

        elif strat == "RAPID_SCAN":
            timeouts = [16]
            # Very fast sampling vs Slow sampling
            dwells = [1100, 2100, 2300, 3100, 5100, 6100]
            for t in timeouts:
                for d in dwells:
                    param_grid.append({
                        "sync_timeout_packets": t,
                        "rapid_dwell_us": d
                    })

        elif strat == "INTERCEPT_SCAN":
             timeouts = [16]
             # Step size: How many channels to skip?
             steps = [1, 2, 3, 5, 7]
             # Dwell time
             dwells = [3000, 4000, 5000, 6000]
             for t in timeouts:
                 for s in steps:
                     for d in dwells:
                        param_grid.append({
                            "sync_timeout_packets": t,
                            "intercept_step": s,
                            "intercept_dwell_us": d
                        })

        # Run Grid Search
        for params in param_grid:
            score, cfg = run_batch(strat, params)

            # Extract the actual recovery metric for printing
            sim_temp = simulation.Simulation(scenario="BAD", duration_sec=10, rx_config=cfg)
            res_temp = sim_temp.run()
            recov = res_temp['avg_post_burst_recovery_ms']

            print(f"  Config: {params} -> Recov: {recov:.1f}ms | Score: {score:.2f}")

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
