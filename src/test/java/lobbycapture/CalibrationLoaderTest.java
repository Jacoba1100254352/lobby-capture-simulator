package lobbycapture;


import lobbycapture.budget.FundingSource;
import lobbycapture.calibration.CalibrationDataLoader;
import lobbycapture.calibration.FecRecord;
import lobbycapture.calibration.CalibrationProfile;
import lobbycapture.calibration.ProcurementPolicy;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;


public final class CalibrationLoaderTest
{
	private CalibrationLoaderTest() {
	}

	public static void main(String[] args) throws IOException {
		require(args.length == 1, "Supply the synthetic normalized procurement CSV");
		var records = CalibrationDataLoader.readProcurement(Path.of(args[0]));
		require(records.size() == 1, "Synthetic integration fixture has one row");
		require(records.get(0).exclusionFlag() == null, "Normalization must not introduce vendor exclusion evidence");
		require(records.get(0).limitedCompetition(), "Competition procedure remains a separate proxy");
		System.out.println("Synthetic SAM normalization-to-Java exclusion check passed.");
	}
	
	public static void run() throws IOException {
		verifiesElectoralCommunicationFundingSources();
		verifiesProcurementExclusionEvidenceBoundary();
		verifiesKnownSignalDenominators();
		System.out.println("Calibration loader tests passed.");
	}
	
	private static void verifiesElectoralCommunicationFundingSources() throws IOException {
		Path source = Files.createTempFile("fec-electoral-communication", ".csv");
		try {
			Files.writeString(
					source,
					"source,recipient,issueDomain,amount,flowType,traceability,largeDonorShare,disclosureLag\n"
							+ "Electioneering Filer,Candidate A,democracy,0.2500,ELECTIONEERING,0.5000,0.7400,0.2800\n"
							+ "Communication Spender,Candidate B,democracy,0.0100,COMMUNICATION_COST,0.6400,0.6600,0.1800\n"
			);
			List<FecRecord> records = CalibrationDataLoader.readFec(source);
			require(records.size() == 2, "FEC loader should read both electoral-communication rows");
			require(records.get(0).flowType() == FundingSource.ELECTIONEERING, "FEC loader should preserve electioneering rows");
			require(records.get(1).flowType() == FundingSource.COMMUNICATION_COST, "FEC loader should preserve communication-cost rows");
			require(records.get(0).disclosureLag() == 0.2800, "FEC loader should preserve disclosure lag rows");
		} finally {
			Files.deleteIfExists(source);
		}
	}
	
	private static void verifiesProcurementExclusionEvidenceBoundary() throws IOException {
		Path source = Files.createTempFile("synthetic-procurement-evidence", ".csv");
		String header = "awardId,recipient,issueDomain,amount,numberOfOffers,competitionType,exclusionFlag";
		String row = "SYNTHETIC-ORDER,SYNTHETIC VENDOR,procurement,1,4,FULL AND OPEN COMPETITION AFTER EXCLUSION OF SOURCES,false";
		try {
			Files.writeString(source, header + ",exclusionEvidenceStatus\n" + row + ",not_observed_in_contract_awards\n");
			var record = CalibrationDataLoader.readProcurement(source).get(0);
			require(record.exclusionFlag() == null, "Unobserved SAM status must override the competition-text heuristic");
			require(record.limitedCompetition(), "The competition-procedure proxy remains separate");
			Files.writeString(source, header + "\n" + row + "\n");
			require(CalibrationDataLoader.readProcurement(source).get(0).legacy().exclusion(), "Unmarked legacy fixtures retain proxy replay, not vendor-status evidence");
			Files.writeString(source, header + ",exclusionEvidenceStatus\n" + row + ",legacy_competition_proxy\n");
			require(CalibrationDataLoader.readProcurement(source).get(0).legacy().exclusion(), "Explicit legacy proxy keeps its declared meaning");
			for (String status : List.of("", "unknown", "observed_vendor_exclusion")) {
				Files.writeString(source, header + ",exclusionEvidenceStatus\n" + row + "," + status + "\n");
				try {
					CalibrationDataLoader.readProcurement(source);
					throw new AssertionError("Unsupported exclusion evidence status must fail closed");
				} catch (IllegalArgumentException expected) {
					require(expected.getMessage().contains("exclusion evidence status"), "Reject unsupported evidence metadata");
				}
			}
			Files.writeString(source, header + ",exclusionEvidenceStatus\n" + row.replace(",false", ",true") + ",not_observed_in_contract_awards\n");
			try {
				CalibrationDataLoader.readProcurement(source);
				throw new AssertionError("A true flag must not contradict unobserved status");
			} catch (IllegalArgumentException expected) {
				require(expected.getMessage().contains("exclusion flag contradicts"), "Reject contradictory evidence metadata");
			}
		} finally {
			Files.deleteIfExists(source);
		}
	}

	private static void verifiesKnownSignalDenominators() throws IOException {
		Path source = Files.createTempFile("synthetic-signals", ".csv");
		try {
			Files.writeString(source,
					"awardId,recipient,issueDomain,amount,numberOfOffers,offersEvidenceStatus,competitionType,"
					+ "priceOnlyAward,selectionBasis,protestFiled,protestEvidenceSource,firewallCovered,firewallEvidenceSource\n"
					+ "1,X,procurement,100,1,,OPEN,true,,false,,false,\n"
					+ "2,X,procurement,100,0,,OPEN,true,LPTA,false,,false,\n"
					+ "3,X,procurement,100,0,reported,OPEN,true,TO,false,register,false,review\n"
					+ "4,X,procurement,100,3,,OPEN,false,PRICE ONLY,true,register,true,review\n");
			var rows = CalibrationDataLoader.readProcurement(source);
			var first = rows.get(0);
			require(first.priceOnlyAward() == null && !first.limitedCompetition(), "A single offer is not a selection rule");
			require(first.protestFiled() == null && first.firewallCovered() == null, "Blank provenance leaves coverage unknown");
			require(Double.isNaN(rows.get(1).numberOfOffers()) && rows.get(1).priceOnlyAward() == null, "Legacy zero and LPTA stay unresolved");
			require(rows.get(2).numberOfOffers() == 0 && !rows.get(2).priceOnlyAward(), "Explicit zero and tradeoff");
			require(rows.get(3).priceOnlyAward() && !rows.get(2).firewallCovered(), "Independent evidence for true and false");
			var calibration = new CalibrationProfile(List.of(), List.of(), List.of(), rows, List.of(), List.of());
			double risk = calibration.procurementBridgeRisk("procurement", ProcurementPolicy.OBSERVED);
			require(Math.abs(risk - (.24 + .18/3 + .12/2 + .07/2 + .10/2 - .04)) < 1e-12, "Field-specific denominators");
			require(calibration.procurementBridgeRisk("procurement") == 0, "Default bridge has no weight");
			require(calibration.procurementBridgeRisk("procurement", ProcurementPolicy.LOWER) < risk
					&& calibration.procurementBridgeRisk("procurement", ProcurementPolicy.UPPER) > risk, "Bounds should bracket observed-only risk");
		} finally {
			Files.deleteIfExists(source);
		}
	}

	private static void require(boolean condition, String message) {
		if (!condition) {
			throw new AssertionError(message);
		}
	}
}
