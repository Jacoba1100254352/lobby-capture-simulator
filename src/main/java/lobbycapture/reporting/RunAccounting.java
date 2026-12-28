package lobbycapture.reporting;

import lobbycapture.simulation.Scenario;
import lobbycapture.simulation.ScenarioCatalog;
import lobbycapture.simulation.Simulator;

import java.util.List;

/** Independent run records for the two historical comparisons. */
public final class RunAccounting {
	private RunAccounting() {}

	public static void main(String[] args) {
		System.out.println("family,scenarioKey,run,seed,generated,eligible,captured,reform,enacted,"
				+ "conditional,frequency,enactment,distortion,hidden");
		write("campaign", ScenarioCatalog.all(), 42);
		write("mechanism-comparison", ScenarioCatalog.mechanismComparison(), 542);
	}

	private static void write(String family, List<Scenario> scenarios, long initial) {
		Simulator simulator = new Simulator();
		for (int i = 0; i < scenarios.size(); i++) {
			long seed = initial + i * 1_009L;
			simulator.run(scenarios.get(i), 40, 80, seed, (run, report) -> {
				var c = report.counts();
				System.out.println(family + "," + report.scenarioKey() + "," + run + "," + (seed + run * 10_007L)
						+ "," + c.generated() + "," + c.eligible() + "," + c.captured() + "," + c.reforms()
						+ "," + c.enacted() + "," + value(c.captureAmongEligible()) + "," + c.capturePerGenerated()
						+ "," + value(c.enactmentAmongReforms()) + "," + value(report.totalInfluenceDistortion())
						+ "," + report.hiddenInfluenceShare());
			});
		}
	}

	private static String value(double number) {
		return Double.isFinite(number) ? Double.toString(number) : "";
	}
}
