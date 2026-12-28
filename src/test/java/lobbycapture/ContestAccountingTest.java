package lobbycapture;

import lobbycapture.arena.ContestOutcome;
import lobbycapture.metrics.ContestCounts;
import lobbycapture.metrics.MetricsAccumulator;
import lobbycapture.metrics.ScenarioReport;
import lobbycapture.policy.PolicyContest;
import lobbycapture.reporting.CsvReportWriter;
import lobbycapture.reporting.ReportProvenance;
import lobbycapture.simulation.ScenarioCatalog;
import lobbycapture.simulation.WorldState;
import lobbycapture.strategy.ChannelAllocation;
import lobbycapture.strategy.InfluenceResult;

import java.util.Arrays;
import java.util.List;

final class ContestAccountingTest {
	private ContestAccountingTest() {}

	static void run() {
		check(new ContestCounts(4, 0, 4, 3), Double.NaN, 0, 0.75);
		check(new ContestCounts(4, 2, 0, 0), 0.5, 0.5, Double.NaN);
		check(new ContestCounts(4, 0, 2, 0), 0, 0, 0);
		check(new ContestCounts(4, 3, 1, 1), 1, 0.75, 1);
		check(new ContestCounts(5, 2, 2, 1), 2.0 / 3, 0.4, 0.5);
		MetricsAccumulator pooled = new MetricsAccumulator();
		for (ContestCounts counts : List.of(new ContestCounts(4, 0, 4, 2),
				new ContestCounts(4, 1, 3, 1), new ContestCounts(4, 0, 0, 0))) {
			MetricsAccumulator run = new MetricsAccumulator();
			populate(counts, run, pooled);
			pooled.recordRun(run);
		}
		ScenarioReport result = pooled.toReport("mixed", "Mixed runs");
		close(result.captureRate(), 0.2);
		close(result.capturePerGeneratedContest(), 1.0 / 12);
		close(result.captureRateSeedStdDev(), Math.sqrt(0.5));
		close(result.antiCaptureSuccessRate(), 3.0 / 7);
		if (result.runsWithEligibleContests() != 2 || result.runsWithReforms() != 2) {
			throw new AssertionError("Wrong defined-run denominators");
		}
	}

	private static void check(ContestCounts counts, double conditional, double frequency, double enactment) {
		MetricsAccumulator metrics = new MetricsAccumulator();
		populate(counts, metrics);
		ScenarioReport report = metrics.toReport("fixture", "Fixture");
		if (!report.counts().equals(counts)) {
			throw new AssertionError(report.counts());
		}
		close(report.captureRate(), conditional);
		close(report.capturePerGeneratedContest(), frequency);
		close(report.antiCaptureSuccessRate(), enactment);
		if (counts.eligible() > 0) {
			close(report.captureRate() * (1 - counts.reformShare()), frequency);
			close(report.totalInfluenceDistortion(), Math.min(1, report.distortionRawComponentSum()));
		} else {
			close(report.directionalScore(), Double.NaN);
		}
		String[] lines = new CsvReportWriter().write(List.of(report),
				ReportProvenance.now(1, 1, counts.generated())).split("\n");
		List<String> fields = Arrays.asList(lines[0].split(","));
		String[] row = lines[1].split(",", -1);
		if (row.length != fields.size() || lines[1].contains("NaN")
				|| row[fields.indexOf("antiCaptureSuccessLower95")].isEmpty() != (counts.reforms() == 0)
				|| row[fields.indexOf("captureRateUpper95")].isEmpty() != (counts.eligible() == 0)) {
			throw new AssertionError("Undefined rates or intervals serialized incorrectly");
		}
	}

	private static void populate(ContestCounts counts, MetricsAccumulator... accumulators) {
		var spec = ScenarioCatalog.require("open-access-lobbying").worldSpec();
		WorldState world = new WorldState(spec, 42);
		for (int i = 0; i < counts.generated(); i++) {
			boolean reform = i >= counts.eligible();
			PolicyContest contest = spec.contestTemplates().stream()
					.filter(c -> c.antiCaptureReform() == reform).findFirst().orElseThrow();
			var influence = new InfluenceResult(contest, ChannelAllocation.zero(), 0, 0, 0, 0,
					0, 0, 0, 0, 0, List.of());
			ContestOutcome outcome = new ContestOutcome(contest, contest.arena(), influence, i < counts.captured(),
					reform && i - counts.eligible() < counts.enacted(), false, false, false,
					0, 0, 0, 0, 0, 0, 0, 0, 0, 0, "fixture");
			for (MetricsAccumulator accumulator : accumulators) {
				accumulator.add(outcome, world);
			}
		}
	}

	private static void close(double actual, double expected) {
		if (!(Double.compare(actual, expected) == 0 || Math.abs(actual - expected) < 1e-12)) {
			throw new AssertionError("Expected " + expected + ", got " + actual);
		}
	}
}
