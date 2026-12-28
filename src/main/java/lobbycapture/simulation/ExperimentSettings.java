package lobbycapture.simulation;

import lobbycapture.calibration.ProcurementPolicy;
import lobbycapture.util.Values;

/** Interventions on the existing resolution algorithm. Defaults preserve its sequential draws. */
public record ExperimentSettings(boolean reroute, double scoreWeight, boolean freezeFinance,
		double setupFraction, double detectionShift, double captureCutoff,
		double strategyCutoff, ProcurementPolicy procurement) {
	public static final ExperimentSettings DEFAULT =
			new ExperimentSettings(true, 1, false, 0, 0, .48, .31, ProcurementPolicy.ZERO);

	public ExperimentSettings {
		Values.requireRange("scoreWeight", scoreWeight, 0, 1);
		Values.requireRange("setupFraction", setupFraction, 0, 1);
		Values.requireRange("detectionShift", detectionShift, -1, 1);
		Values.requireRange("captureCutoff", captureCutoff, 0, 1);
		Values.requireRange("strategyCutoff", strategyCutoff, 0, 1);
		if (procurement == null) throw new IllegalArgumentException("Missing procurement policy");
	}
}
