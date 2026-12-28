package lobbycapture.simulation;

import lobbycapture.calibration.ProcurementPolicy;
import lobbycapture.metrics.MetricsAccumulator;
import lobbycapture.policy.PolicyContest;
import lobbycapture.strategy.ChannelAllocation;

import java.io.BufferedWriter;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.util.HexFormat;
import java.util.List;
import java.util.Random;

/** Runs an explicit design file through exactly the same allocator and arenas as the campaign. */
public final class PairedExperiment {
	private static final int TICKS = 80;
	private static final long SHOCK_STREAM = 0xd1b54a32d192ed03L;
	private static final String HEADER = "cell,regime,mix,evasion,adaptive,response,finance,fee,detection,cutoff,trigger,procurement,stream,weight";
	private static final String OUT = "cell,run,seed,caseHash,shockHash,inputHash,outlayHash,decisions,arenas,"
			+ "eligible,captured,reform,enacted,preAudit,detected,sanctioned,pressure,publicInterest,benefit,"
			+ "policyDistortion,visible,net,eligibleVisible,eligibleNet,hidden,distortion,nonCapturePart,"
			+ "opening,clients,performance,requested,blocked,gross,setup,residual,closing,ordinaryPayments,"
			+ "reroutes,reroutedGross,unpaidCount";
	private final Simulator simulator = new Simulator();

	private record Cell(String id, WorldSpec spec, ExperimentSettings settings, boolean fixed, String inputs) {}

	private static Cell parse(String row) {
		String[] f = row.split(",", -1);
		if (f.length != 14 || !f[0].matches("[a-z0-9_]+") || !List.of("0", "1").contains(f[4])
				|| !List.of("standard", "heavy").contains(f[2]) || !List.of("open", "fixed").contains(f[6])
				|| !List.of("indexed", "sequential").contains(f[12])) {
			throw new IllegalArgumentException("Malformed design row");
		}
		boolean enabled = !f[5].equals("off");
		boolean reroute = switch (f[5]) {
			case "off", "placebo", "score" -> false;
			case "route", "full" -> true;
			default -> throw new IllegalArgumentException("Unknown response");
		};
		double weight = Double.parseDouble(f[13]);
		if ((f[5].equals("off") || f[5].equals("placebo") || f[5].equals("route")) && weight != 0) {
			throw new IllegalArgumentException("A score-free arm has a positive weight");
		}
		WorldSpec spec = ScenarioCatalog.experiment(f[1], f[2].equals("heavy"), Double.parseDouble(f[3]),
				f[4].equals("1"), enabled).worldSpec();
		var settings = new ExperimentSettings(reroute, weight, f[6].equals("fixed"), Double.parseDouble(f[7]),
				Double.parseDouble(f[8]), Double.parseDouble(f[9]), Double.parseDouble(f[10]), ProcurementPolicy.valueOf(f[11]));
		StringBuilder inputs = new StringBuilder();
		for (var actor : spec.lobbyOrganizations()) inputs.append(actor.id()).append('=').append(actor.totalBudget()).append('\n');
		inputs.append(spec.reformRegime()).append(spec.enforcementAgencies()).append(spec.evasionProfile())
				.append(spec.evasionFreedom()).append(spec.spendScale()).append(spec.pressurePerSpend())
				.append(spec.publicCampaignEffect()).append(settings.detectionShift()).append(settings.captureCutoff())
				.append(settings.procurement());
		return new Cell(f[0], spec, settings, f[12].equals("indexed"), hex(SpendingAudit.digest().digest(
				inputs.toString().getBytes(StandardCharsets.UTF_8))));
	}

	private static String hex(byte[] bytes) {
		return HexFormat.of().formatHex(bytes);
	}

	private record Tick(PolicyContest contest, double[] shocks) {}
	private record Tape(Tick[] ticks, String cases, String shocks) {}

	private static void hash(MessageDigest digest, String value) {
		digest.update(value.getBytes(StandardCharsets.UTF_8));
		digest.update((byte) '\n');
	}

	// The same immutable contest and four enforcement draws are used at every index in the pair.
	private static Tape tape(List<PolicyContest> templates, int run, long seed) {
		Random cases = new Random(seed);
		Random shocks = new Random(seed ^ SHOCK_STREAM);
		var caseDigest = SpendingAudit.digest();
		var shockDigest = SpendingAudit.digest();
		Tick[] ticks = new Tick[TICKS];
		for (int i = 0; i < ticks.length; i++) {
			PolicyContest contest = Simulator.nextContest(templates, cases, run, i);
			double[] draws = {shocks.nextDouble(), shocks.nextDouble(), shocks.nextDouble(), shocks.nextDouble()};
			ticks[i] = new Tick(contest, draws);
			hash(caseDigest, contest.toString());
			hash(shockDigest, contest.id() + java.util.Arrays.toString(draws));
		}
		return new Tape(ticks, hex(caseDigest.digest()), hex(shockDigest.digest()));
	}

	private static double visible(ChannelAllocation a) {
		return a.directAccess() + a.agendaAccess() + a.publicCampaign() + a.campaignFinance();
	}

	private String run(Cell cell, int run, long seed, Tape tape) {
		var audit = new SpendingAudit();
		var world = new WorldState(cell.spec(), seed, cell.settings(), audit);
		var metrics = new MetricsAccumulator();
		var cases = SpendingAudit.digest();
		var decisions = new StringBuilder();
		var arenas = new StringBuilder();
		double pressure = 0, interest = 0, benefit = 0, policy = 0, visible = 0, net = 0, eVisible = 0, eNet = 0;
		int before = 0, detected = 0, sanctioned = 0;
		for (int i = 0; i < TICKS; i++) {
			PolicyContest contest;
			if (cell.fixed()) {
				var tick = tape.ticks()[i];
				world.setShocks(tick.shocks());
				contest = tick.contest();
			} else {
				contest = Simulator.nextContest(cell.spec().contestTemplates(), world.random(), run, i);
				hash(cases, contest.toString());
			}
			var out = simulator.resolve(contest, world);
			if (!out.contest().id().equals(contest.id()) || out.contest().antiCaptureReform() != contest.antiCaptureReform()
					|| out.arena() != contest.arena() || world.clock().tick() != i) {
				throw new IllegalStateException("Realized contest or tick differs from input");
			}
			metrics.add(out, world);
			var allocation = out.influenceResult().allocation();
			SpendingAudit.close(allocation.total(), out.influenceResult().totalSpend());
			visible += visible(allocation);
			net += allocation.total();
			arenas.append(out.arena().ordinal());
			if (contest.antiCaptureReform()) {
				if (out.captured()) throw new IllegalStateException("Reform marked captured");
				decisions.append(out.antiCaptureReformEnacted() ? 'E' : 'B');
			} else {
				decisions.append(out.captured() ? '1' : '0');
				before += world.beforeAudit() ? 1 : 0;
				detected += out.detected() ? 1 : 0;
				sanctioned += out.sanctioned() ? 1 : 0;
				pressure += world.pressure();
				interest += out.publicInterestScore();
				benefit += out.contest().truePublicBenefit();
				policy += out.policyDistortion();
				eVisible += visible(allocation);
				eNet += allocation.total();
			}
			world.clock().advance();
		}
		var r = metrics.toReport(cell.id(), cell.id());
		var c = r.counts();
		double closing = world.lobbyOrganizations().stream().mapToDouble(g -> world.remainingBudget(g.id())).sum();
		audit.verify(closing, net);
		if (c.eligible() > 0) SpendingAudit.close(c.capturePerGenerated(), c.captureAmongEligible() * (1 - c.reformShare()));
		// Remove the observed-capture term before pooling to avoid averaging run ratios.
		double other = r.distortionRawComponentSum() - .16 * c.captureAmongEligible();
		return cell.id() + "," + run + "," + seed + "," + (cell.fixed() ? tape.cases() : hex(cases.digest()))
				+ "," + (cell.fixed() ? tape.shocks() : "") + "," + cell.inputs() + "," + audit.signature()
				+ "," + decisions + "," + arenas + "," + c.eligible() + "," + c.captured() + "," + c.reforms()
				+ "," + c.enacted() + "," + before + "," + detected + "," + sanctioned + "," + pressure
				+ "," + interest + "," + benefit + "," + policy + "," + visible + "," + net + "," + eVisible
				+ "," + eNet + "," + r.hiddenInfluenceShare() + "," + r.totalInfluenceDistortion() + "," + other
				+ "," + audit.opening + "," + audit.clients + "," + audit.performance + "," + audit.requested
				+ "," + audit.blocked + "," + audit.gross + "," + audit.setup + "," + audit.residual + "," + closing
				+ "," + audit.ordinaryPayments + "," + audit.reroutes + "," + audit.reroutedGross + "," + audit.unsatisfied;
	}

	public static void main(String[] args) throws IOException {
		if (args.length != 4) throw new IllegalArgumentException("design.csv runs seed out.csv");
		var design = Files.readAllLines(Path.of(args[0]));
		if (!design.get(0).equals(HEADER)) throw new IllegalArgumentException("Unexpected design columns");
		var cells = design.stream().skip(1).map(PairedExperiment::parse).toList();
		if (cells.isEmpty() || cells.stream().map(Cell::id).distinct().count() != cells.size()) {
			throw new IllegalArgumentException("No cells or duplicate cells");
		}
		int runs = Integer.parseInt(args[1]);
		long initial = Long.parseLong(args[2]);
		PairedExperiment experiment = new PairedExperiment();
		try (BufferedWriter output = Files.newBufferedWriter(Path.of(args[3]))) {
			output.write(OUT + "\n");
			for (int run = 0; run < runs; run++) {
				long seed = initial + 10_007L * run;
				var tapes = new java.util.HashMap<List<PolicyContest>, Tape>();
				for (Cell cell : cells) {
					var key = cell.spec().contestTemplates();
					if (cell.fixed() && !tapes.containsKey(key)) tapes.put(key, tape(key, run, seed));
					output.write(experiment.run(cell, run, seed, tapes.get(key)) + "\n");
				}
			}
		}
	}
}
