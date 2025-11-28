import simulation
import config

SCENARIOS = ["GOOD", "MEDIUM", "BAD", "WIFI"]
TEST_DURATION = 45

def calculate_ultra_fast_score(results):
    """
    Score focused on THEORETICAL LIMIT (< 5ms).
    """
    total_post_burst_recov = 0
    valid_scenarios = 0
    total_success = 0

    for res in results:
        if res['avg_post_burst_recovery_ms'] > 0:
            total_post_burst_recov += res['avg_post_burst_recovery_ms']
            valid_scenarios += 1
        total_success += res['success_rate']

    avg_recov = total_post_burst_recov / valid_scenarios if valid_scenarios > 0 else 9999

    # Target: < 5ms.
    # Score formula:
    # If Recov < 3ms: Score = 200 (Perfect)
    # If Recov < 5ms: Score = 150 + (5 - Recov)*10
    # If Recov < 10ms: Score = 100 + (10 - Recov)*5
    # Else: Score = 100 - (Recov - 10)*2

    if avg_recov < 3:
        score = 200
    elif avg_recov < 5:
        score = 150 + (5 - avg_recov) * 10
    elif avg_recov < 10:
        score = 100 + (10 - avg_recov) * 5
    else:
        score = 100 - (avg_recov - 10) * 2

    # Tie breaker
    score += (total_success / len(results)) * 0.05

    return score

def run_batch(strategy_name, params):
    rx_config = {"strategy": strategy_name}
    rx_config.update(params)

    batch_results = []
    for scen in SCENARIOS:
        sim = simulation.Simulation(scenario=scen, duration_sec=TEST_DURATION, rx_config=rx_config)
        res = sim.run()
        batch_results.append(res)

    score = calculate_ultra_fast_score(batch_results)
    return score, rx_config

def optimize():
    print(f"Starting Ultra-Fast Optimization (Target < 5ms)...")

    best_overall_score = -9999
    best_overall_config = None
    best_algorithm = None

    strategies_to_test = ["RAPID_SCAN"]

    for strat in strategies_to_test:
        print(f"\n\n>>> Optimizing Strategy: {strat} <<<")

        current_best_score = -9999
        current_best_params = None

        param_grid = []

        if strat == "RAPID_SCAN":
            timeouts = [16]
            # Ultra fast dwells: 600us to 1500us
            # 600us is theoretically min safe.
            dwells = [500, 600, 700, 800, 900, 1000, 1200, 1500]
            for t in timeouts:
                 for d in dwells:
                    param_grid.append({
                        "sync_timeout_packets": t,
                        "rapid_dwell_us": d
                    })

        # Run Grid Search
        for params in param_grid:
            score, cfg = run_batch(strat, params)

            # Extract metric
            sim_temp = simulation.Simulation(scenario="BAD", duration_sec=10, rx_config=cfg)
            res_temp = sim_temp.run()
            recov = res_temp['avg_post_burst_recovery_ms']

            print(f"  Config: {params} -> Recov(Bad10s): {recov:.2f}ms | Score: {score:.2f}")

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
