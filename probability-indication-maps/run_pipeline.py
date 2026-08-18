from pathlib import Path
import pandas as pd
from pim.scenario_io import load_scenarios
from pim.frequency import create_frequency_maps
from pim.stability import create_stability_maps

# USER SETTINGS
APPROACH = "frequency"  # "frequency" or "stability"
SCENARIO_FILE = Path("Data/ScenarioInputs/scenarios.csv")
FREQUENCY_SIMULATIONS = Path("Data/SimulationResults/frequency")
STABILITY_SIMULATIONS = Path("Data/SimulationResults/stability")
RELEASE_AREAS = Path("Data/Terrain/release_areas.csv")
RESULTS_DIR = Path("Results")
CORE_THRESHOLD_M = 0.10
CLOUD_THRESHOLD_KPA = 0.5
S50 = 1.5
SIGMA_S = 0.25


def main():
    scenarios = load_scenarios(SCENARIO_FILE)
    if APPROACH == "frequency":
        weights, outputs = create_frequency_maps(
            scenarios, FREQUENCY_SIMULATIONS, RESULTS_DIR / "frequency",
            CORE_THRESHOLD_M, CLOUD_THRESHOLD_KPA
        )
    elif APPROACH == "stability":
        release_areas = pd.read_csv(RELEASE_AREAS)
        weights, outputs = create_stability_maps(
            scenarios, release_areas, STABILITY_SIMULATIONS, RESULTS_DIR / "stability",
            CORE_THRESHOLD_M, CLOUD_THRESHOLD_KPA, S50, SIGMA_S
        )
    else:
        raise ValueError("APPROACH must be 'frequency' or 'stability'.")

    print(f"Approach: {APPROACH}")
    print(f"Weight rows: {len(weights)}")
    for path in outputs:
        print(path)


if __name__ == "__main__":
    main()
