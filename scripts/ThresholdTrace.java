package lobbycapture.simulation;

import lobbycapture.arena.ContestOutcome;
import lobbycapture.calibration.ProcurementPolicy;
import lobbycapture.strategy.LobbySpendRecord;
import lobbycapture.strategy.InfluenceStrategy;
import java.util.Arrays;
import java.util.stream.Collectors;

import java.util.List;
import java.util.Random;

/** Post-result trace on the same 600 runs. No additional simulation draws. */
public final class ThresholdTrace {
	private static final List<String> REGIMES = List.of("low", "moderate", "strong");
	private static final List<String> ARMS = List.of("off", "route", "score", "full");

	private record Step(ContestOutcome resolved, double pressure, boolean initial) {
		boolean captured() { return resolved.captured(); }
		List<LobbySpendRecord> payments() { return resolved.influenceResult().spendRecords(); }
	}

	private static final class Trace {
		int cases, payments, amountsDiffer, strategyDiffers, allocationsDiffer, directChanges;
		int lowShiftUp, moderateShiftUp;
		int[] destinations = new int[InfluenceStrategy.values().length];
		int above, nearBelow, routeUp, routeDown, routeReversed, offReversed;
		int routeGained, routeLost, scoreGained, scoreLost, bothGained, onlyTogether, neitherTogether;
		int offCount, routeCount, scoreCount, fullCount, lowerPressure;
		double delta, extra, direct, pre, scoreDelta;

		void add(Step[][] all, int regime) {
			Step low = all[0][1];
			Step[] steps = all[regime];
			Step off = steps[0], route = steps[1], score = steps[2], full = steps[3];
			if (!route.payments().equals(full.payments()) || !off.payments().equals(score.payments())
					|| low.payments().size() != route.payments().size()) throw new IllegalStateException("Cash interventions differ");
			cases++;
			for (int i = 0; i < low.payments().size(); i++) {
				var x = low.payments().get(i);
				var y = route.payments().get(i);
				var ref = off.payments().get(i);
				if (!x.lobbyId().equals(y.lobbyId()) || !ref.lobbyId().equals(y.lobbyId()) || ref.spend() != y.spend()) {
					throw new IllegalStateException("Actor or outlay mismatch");
				}
				payments++;
				destinations[y.strategy().ordinal()]++;
				if (ref.strategy() != y.strategy()) directChanges++;
				if (x.spend() != y.spend()) amountsDiffer++;
				if (x.strategy() != y.strategy()) strategyDiffers++;
			}
			if (!route.resolved().influenceResult().allocation().equals(low.resolved().influenceResult().allocation())) {
				allocationsDiffer++;
			}
			if (off.initial()) above++;
			if (!off.initial && off.pressure + (low.pressure - all[0][0].pressure) >= .48) lowShiftUp++;
			if (!off.initial && off.pressure + (all[1][1].pressure - all[1][0].pressure) >= .48) moderateShiftUp++;
			if (off.pressure >= .46 && off.pressure < .48) nearBelow++;
			if (route.initial && !off.initial) routeUp++;
			if (!route.initial && off.initial) routeDown++;
			if (route.initial && !route.captured()) routeReversed++;
			if (off.initial && !off.captured()) offReversed++;
			if (off.captured()) offCount++;
			if (route.captured()) routeCount++;
			if (score.captured()) scoreCount++;
			if (full.captured()) fullCount++;
			if (!off.captured() && route.captured()) routeGained++;
			if (off.captured() && !route.captured()) routeLost++;
			if (!off.captured() && score.captured()) scoreGained++;
			if (off.captured() && !score.captured()) scoreLost++;
			if (!off.captured() && route.captured() && score.captured()) bothGained++;
			if (!off.captured() && !route.captured() && !score.captured() && full.captured()) onlyTogether++;
			if (!off.captured() && (route.captured() || score.captured()) && !full.captured()) neitherTogether++;
			if (route.pressure < off.pressure) lowerPressure++;
			pre += off.pressure;
			delta += route.pressure - off.pressure;
			extra += full.pressure - route.pressure;
			scoreDelta += score.pressure - off.pressure;
			var profile = full.resolved.influenceResult();
			direct += .16 * profile.hiddenInfluenceShare() + .11 * profile.influencePreservationRate()
					+ .08 * profile.venueSubstitutionRate() + .05 * profile.messengerSubstitutionRate();
		}

		String row(String name) {
			if (routeCount-offCount != routeUp-routeDown-routeReversed+offReversed) throw new IllegalStateException();
			return name+","+cases+","+payments+","+directChanges+","+amountsDiffer+","+strategyDiffers+","+allocationsDiffer
					+","+offCount+","+routeCount+","+scoreCount+","+fullCount+","+above+","+nearBelow+","+routeUp+","+routeDown
					+","+offReversed+","+routeReversed+","+routeGained+","+routeLost+","+scoreGained+","+scoreLost+","+bothGained
					+","+onlyTogether+","+neitherTogether+","+lowerPressure+","+pre/cases+","+delta/cases+","+extra/cases
					+","+direct/cases+","+scoreDelta/cases+","+lowShiftUp+","+moderateShiftUp+","
					+Arrays.stream(destinations).mapToObj(Integer::toString).collect(Collectors.joining(","));
		}
	}

	public static void main(String[] args) {
		var simulator = new Simulator();
		var traces = new Trace[3];
		var specs = new WorldSpec[3][4];
		for (int j=0; j<3; j++) {
			traces[j] = new Trace();
			for (int k=0; k<4; k++) specs[j][k] = ScenarioCatalog.experiment(REGIMES.get(j), false, .60, false, k>0).worldSpec();
		}
		for (int run=0; run<600; run++) {
			long seed = 20261228L + 10007L*run;
			var cases = new Random(seed);
			var shocks = new Random(seed ^ 0xd1b54a32d192ed03L);
			var worlds = new WorldState[3][4];
			for (int j=0; j<3; j++) for (int k=0; k<4; k++) {
				var settings = new ExperimentSettings(k==1 || k==3, k>=2 ? 1 : 0, false, 0, 0, .48, .31, ProcurementPolicy.ZERO);
				worlds[j][k] = new WorldState(specs[j][k], seed, settings, null);
			}
			for (int tick=0; tick<80; tick++) {
				var contest = Simulator.nextContest(specs[0][0].contestTemplates(), cases, run, tick);
				double[] draws = {shocks.nextDouble(), shocks.nextDouble(), shocks.nextDouble(), shocks.nextDouble()};
				Step[][] all = new Step[3][ARMS.size()];
				for (int j=0; j<3; j++) {
					var steps = all[j];
					for (int k=0; k<ARMS.size(); k++) {
						var world = worlds[j][k];
						world.setShocks(draws);
						var outcome = simulator.resolve(contest, world);
						world.clock().advance();
						steps[k] = new Step(outcome, world.pressure(), world.beforeAudit());
					}
				}
				if (!contest.antiCaptureReform()) {
					for (int j=0; j<3; j++) traces[j].add(all, j);
				}
			}
		}
		System.out.println("regime,eligible,payments,switched,amountVsLow,strategyVsLow,portfolioVsLow,"
				+ "off,route,score,full,initialOff,belowWithin02,up,down,reversedOff,reversedRoute,routeGain,routeLoss,"
				+ "scoreGain,scoreLoss,overlap,newTogether,lostTogether,routePressureLower,pressureOff,routeIncrement,"
				+ "fullMinusRoutePressure,directProfileTerms,scoreIncrement,upWithLowShift,upWithModerateShift,"
				+Arrays.stream(InfluenceStrategy.values()).map(Enum::name).collect(Collectors.joining(",")));
		for (int j=0; j<3; j++) System.out.println(traces[j].row(REGIMES.get(j)));
	}
}
