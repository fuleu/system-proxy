import simulation
import config

SCENARIOS = ["GOOD", "MEDIUM", "BAD", "WIFI"]
TEST_DURATION = 30

def calculate_flywheel_score(results):
    """
    Score focused on ZERO LATENCY RECOVERY.
    """
    total_post_burst_recov = 0
    valid_scenarios = 0

    for res in results:
        if res['avg_post_burst_recovery_ms'] >= 0: # 0 is possible now!
            total_post_burst_recov += res['avg_post_burst_recovery_ms']
            valid_scenarios += 1

    avg_recov = total_post_burst_recov / valid_scenarios if valid_scenarios > 0 else 9999

    # Target: 0-5ms.
    if avg_recov < 1:
        score = 500 # JACKPOT
    elif avg_recov < 5:
        score = 300 + (5 - avg_recov) * 20
    elif avg_recov < 25:
        score = 100 + (25 - avg_recov) * 5
    else:
        score = 100 - (avg_recov - 25) * 2

    return score

def run_batch(strategy_name, params):
    rx_config = {"strategy": strategy_name}
    rx_config.update(params)

    batch_results = []
    for scen in SCENARIOS:
        sim = simulation.Simulation(scenario=scen, duration_sec=TEST_DURATION, rx_config=rx_config)
        res = sim.run()
        batch_results.append(res)

    score = calculate_flywheel_score(batch_results)
    return score, rx_config

def optimize():
    print(f"Starting Flywheel Optimization (Target ~0ms)...")

    best_overall_score = -9999
    best_overall_config = None
    best_algorithm = None

    # We apply the High Timeout to our best scanning strategy.
    # Actually, if we hold sync, the scanning strategy matters less (only for initial sync).
    # But let's use INTERCEPT_SCAN as the base since it's good for initial sync.

    strategies_to_test = ["INTERCEPT_SCAN"]

    for strat in strategies_to_test:
        print(f"\n\n>>> Optimizing Strategy: {strat} <<<")

        current_best_score = -9999
        current_best_params = None

        param_grid = []

        # Timeout:
        # Burst max = 500ms.
        # Packets = 500 / 5 = 100 packets.
        # So we need timeout > 100.
        # Let's test [100, 150, 200, 300, 500]
        timeouts = [50, 100, 120, 150, 200, 500]

        # Keep the best scanning params found previously
        intercept_steps = [3]
        intercept_dwells = [4000]

        for t in timeouts:
             for s in intercept_steps:
                 for d in intercept_dwells:
                    param_grid.append({
                        "sync_timeout_packets": t,
                        "intercept_step": s,
                        "intercept_dwell_us": d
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
