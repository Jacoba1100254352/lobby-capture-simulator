package lobbycapture.simulation;


import lobbycapture.arena.*;
import lobbycapture.metrics.MetricsAccumulator;
import lobbycapture.metrics.ScenarioReport;
import lobbycapture.policy.ContestArena;
import lobbycapture.policy.PolicyContest;
import lobbycapture.strategy.InfluenceResult;
import lobbycapture.strategy.LobbyAllocationEngine;
import lobbycapture.util.Values;

import java.util.EnumMap;
import java.util.List;
import java.util.Map;
import java.util.Random;
import java.util.function.BiConsumer;


public final class Simulator
{
	private final Map<ContestArena, InfluenceArena> arenas = new EnumMap<>(ContestArena.class);
	private final LobbyAllocationEngine lobbying = new LobbyAllocationEngine();
	
	public Simulator() {
		register(new LegislativeArena());
		register(new RulemakingArena());
		register(new ElectionArena());
		register(new ProcurementArena());
		register(new LitigationArena());
		register(new EnforcementArena());
		register(new PublicInformationArena());
	}
	
	static PolicyContest nextContest(List<PolicyContest> templates, Random random, int run, int index) {
		PolicyContest template = templates.get(random.nextInt(templates.size()));
		double publicBenefit = jitter(template.truePublicBenefit(), random, 0.08);
		double perceivedSupport = jitter(template.perceivedPublicSupport(), random, 0.10);
		double trueSupport = jitter(template.truePublicSupport(), random, 0.08);
		double privateGain = jitter(template.privateGain(), random, 0.09);
		double harm = jitter(template.concentratedHarm(), random, 0.07);
		double complexity = jitter(template.technicalComplexity(), random, 0.06);
		double salience = jitter(template.salience(), random, 0.08);
		PolicyContest contest = PolicyContest.of(
				template.id() + "-" + run + "-" + index,
				template.title(),
				template.issueDomain(),
				template.arena(),
				template.antiCaptureReform(),
				publicBenefit,
				perceivedSupport,
				trueSupport,
				privateGain,
				harm,
				complexity,
				salience
		).withDocket(template.docket());
		return contest.withInfluence(
				template.lobbyPressure(),
				perceivedSupport,
				publicBenefit,
				privateGain,
				template.publicAdvocatePressure(),
				template.watchdogPressure(),
				template.informationDistortion(),
				template.commentRecordDistortion(),
				template.darkMoneyInfluence(),
				template.revolvingDoorInfluence(),
				template.campaignFinanceInfluence(),
				template.litigationThreat()
		);
	}
	
	private static double jitter(double value, Random random, double range) {
		return Values.clamp(value + ((random.nextDouble() - 0.5) * 2.0 * range), 0.0, 1.0);
	}
	
	public ScenarioReport run(Scenario scenario, int runs, int contestsPerRun, long seed) {
		return run(scenario, runs, contestsPerRun, seed, null);
	}

	public ScenarioReport run(Scenario scenario, int runs, int contestsPerRun, long seed,
			BiConsumer<Integer, ScenarioReport> runObserver) {
		MetricsAccumulator metrics = new MetricsAccumulator();
		for (int run = 0; run < runs; run++) {
			MetricsAccumulator runMetrics = new MetricsAccumulator();
			WorldState world = new WorldState(scenario.worldSpec(), seed + (run * 10_007L));
			for (int index = 0; index < contestsPerRun; index++) {
				PolicyContest contest = nextContest(scenario.worldSpec().contestTemplates(), world.random(), run, index);
				ContestOutcome outcome = resolve(contest, world);
				metrics.add(outcome, world);
				runMetrics.add(outcome, world);
				world.clock().advance();
			}
			metrics.recordRun(runMetrics);
			if (runObserver != null) {
				runObserver.accept(run, runMetrics.toReport(scenario.key(), scenario.name()));
			}
		}
		return metrics.toReport(scenario.key(), scenario.name());
	}
	
	ContestOutcome resolve(PolicyContest contest, WorldState world) {
		InfluenceResult influence = lobbying.apply(contest, world);
		ContestOutcome outcome = arenas.get(influence.contest().arena()).resolve(influence, world);
		lobbying.observe(outcome, world);
		world.adaptInstitutions(outcome);
		return outcome;
	}

	private void register(InfluenceArena arena) {
		arenas.put(arena.arenaType(), arena);
	}
}
