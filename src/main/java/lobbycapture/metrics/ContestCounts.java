package lobbycapture.metrics;

/** Mutually exclusive opportunities for capture and reform enactment. */
public record ContestCounts(int generated, int captured, int reforms, int enacted) {
	public ContestCounts {
		if (reforms < 0 || reforms > generated || captured < 0 || captured > generated - reforms
				|| enacted < 0 || enacted > reforms) {
			throw new IllegalArgumentException("Inconsistent contest and outcome counts");
		}
	}

	public int eligible() {
		return generated - reforms;
	}

	public double captureAmongEligible() {
		return rate(captured, eligible());
	}

	public double capturePerGenerated() {
		return rate(captured, generated);
	}

	public double enactmentAmongReforms() {
		return rate(enacted, reforms);
	}

	public double reformShare() {
		return rate(reforms, generated);
	}

	private static double rate(int events, int opportunities) {
		return opportunities == 0 ? Double.NaN : (double) events / opportunities;
	}
}
