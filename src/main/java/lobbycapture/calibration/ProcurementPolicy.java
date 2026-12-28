package lobbycapture.calibration;

/** Missing signals never silently become negative observations. */
public enum ProcurementPolicy {
	ZERO, OBSERVED, LOWER, UPPER, LEGACY
}
