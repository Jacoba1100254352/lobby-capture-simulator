package lobbycapture.calibration;


import lobbycapture.budget.FundingSource;
import lobbycapture.util.CsvRows;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;


public final class CalibrationDataLoader
{
	private CalibrationDataLoader() {
	}
	
	public static CalibrationProfile loadOrEmbedded(Path directory) {
		try {
			Path lda = directory.resolve("lda-lobbying.csv");
			Path fec = directory.resolve("fec-campaign-finance.csv");
			Path publicFinancing = directory.resolve("public-financing.csv");
			Path darkMoney = directory.resolve("dark-money.csv");
			Path dockets = directory.resolve("regulatory-dockets.csv");
			Path procurement = directory.resolve("usaspending-awards.csv");
			Path revolvingDoor = directory.resolve("revolving-door.csv");
			Path intermediaries = directory.resolve("intermediaries.csv");
			if (Files.exists(lda) && Files.exists(fec) && Files.exists(dockets)) {
				return new CalibrationProfile(
						readLda(lda),
						readCampaignFinance(fec, publicFinancing, darkMoney),
						readDockets(dockets),
						Files.exists(procurement) ? readProcurement(procurement) : List.of(),
						Files.exists(intermediaries) ? readIntermediaries(intermediaries) : List.of(),
						Files.exists(revolvingDoor) ? readRevolvingDoor(revolvingDoor) : List.of()
				);
			}
		} catch (IOException exception) {
			throw new IllegalStateException("Unable to load calibration data from " + directory, exception);
		}
		return CalibrationProfile.embedded();
	}
	
	public static List<LdaRecord> readLda(Path path) throws IOException {
		return CsvRows.read(path).stream()
		              .map(row -> new LdaRecord(
				              row.get("client"),
				              row.get("registrant"),
				              row.get("issueDomain"),
				              parse(row, "amount"),
				              parse(row, "disclosureLag"),
				              parse(row, "coveredOfficialShare")
		              ))
		              .toList();
	}
	
	public static List<FecRecord> readFec(Path path) throws IOException {
		return CsvRows.read(path).stream()
		              .map(row -> new FecRecord(
				              row.get("source"),
				              row.get("recipient"),
				              row.get("issueDomain"),
				              parse(row, "amount"),
				              FundingSource.valueOf(row.get("flowType")),
				              parse(row, "traceability"),
				              parse(row, "largeDonorShare"),
				              parse(row, "disclosureLag")
		              ))
		              .toList();
	}
	
	public static List<FecRecord> readCampaignFinance(Path fec, Path publicFinancing, Path darkMoney) throws IOException {
		List<FecRecord> records = new ArrayList<>(readFec(fec));
		if (Files.exists(publicFinancing)) {
			records.addAll(readFec(publicFinancing));
		}
		if (Files.exists(darkMoney)) {
			records.addAll(readFec(darkMoney));
		}
		return List.copyOf(records);
	}
	
	public static List<RegulatoryDocketRecord> readDockets(Path path) throws IOException {
		return CsvRows.read(path).stream()
		              .map(row -> new RegulatoryDocketRecord(
				              row.get("docketId"),
				              row.get("issueDomain"),
				              row.get("agency"),
				              (int) parse(row, "commentVolume"),
				              parse(row, "genuineShare"),
				              parse(row, "templateShare"),
				              parse(row, "technicalClaimCredibility"),
				              parse(row, "authenticationShare")
		              ))
		              .toList();
	}
	
	public static List<ProcurementAwardRecord> readProcurement(Path path) throws IOException {
		return CsvRows.read(path).stream()
		              .map(row -> new ProcurementAwardRecord(
				              row.get("awardId"),
				              row.get("recipient"),
				              row.getOrDefault("agency", ""),
				              row.getOrDefault("subAgency", ""),
				              row.get("issueDomain"),
				              parse(row, "amount"),
				              offers(row),
				              priceOnly(row),
				              flag(row.get("exPostModification")) || modificationSequence(row.get("modificationNumber")) > 0,
				              row.getOrDefault("actionDate", ""),
				              row.getOrDefault("competitionType", ""),
				              observed(row, "protestFiled", "protestEvidenceSource"),
				              vendorExclusion(row),
				              observed(row, "firewallCovered", "firewallEvidenceSource"),
				              present(row.get("uei")),
				              present(row.get("piid")),
				              new ProcurementAwardRecord.Legacy(flag(row.get("priceOnlyAward")), flag(row.get("protestFiled")),
						              procurementExclusionFlag(row), flag(row.get("firewallCovered")))
		              ))
		              .toList();
	}
	
	public static List<IntermediaryRecord> readIntermediaries(Path path) throws IOException {
		return CsvRows.read(path).stream()
		              .map(row -> new IntermediaryRecord(
				              row.get("organization"),
				              row.get("subsection"),
				              row.get("issueDomain"),
				              parse(row, "revenue"),
				              parse(row, "politicalSpend"),
				              parse(row, "grantmaking"),
				              parse(row, "donorDisclosure")
		              ))
		              .toList();
	}
	
	public static List<RevolvingDoorRecord> readRevolvingDoor(Path path) throws IOException {
		return CsvRows.read(path).stream()
		              .map(row -> new RevolvingDoorRecord(
				              row.get("person"),
				              row.get("organization"),
				              row.get("sector"),
				              row.get("agency"),
				              present(row.get("formerOfficialRole")),
				              parse(row, "coolingOffMonths"),
				              parse(row, "influenceShare"),
				              parse(row, "confidence")
		              ))
		              .toList();
	}
	
	private static double parse(Map<String, String> row, String key) {
		String value = row.get(key);
		if (value == null || value.isBlank()) {
			return 0.0;
		}
		return Double.parseDouble(value);
	}
	
	private static double offers(Map<String, String> row) {
		if (!present(row.get("numberOfOffers"))) return Double.NaN;
		double n = parse(row, "numberOfOffers");
		if (!Double.isFinite(n) || n < 0 || Math.floor(n) != n) {
			throw new IllegalArgumentException("Invalid offer count");
		}
		return n == 0 && !"reported".equals(row.get("offersEvidenceStatus")) ? Double.NaN : n;
	}

	private static Boolean observed(Map<String, String> row, String field, String source) {
		if (!present(row.get(source)) || !present(row.get(field))) return null;
		return switch (row.get(field).trim().toLowerCase(java.util.Locale.ROOT)) {
			case "1", "true", "yes", "y" -> true;
			case "0", "false", "no", "n" -> false;
			default -> throw new IllegalArgumentException("Invalid documented " + field);
		};
	}

	private static Boolean priceOnly(Map<String, String> row) {
		return switch (row.getOrDefault("selectionBasis", "").strip().toUpperCase(java.util.Locale.ROOT)) {
			case "PRICE ONLY", "PRICE_ONLY" -> true;
			case "TRADEOFF", "TO" -> false;
			default -> null;
		};
	}

	private static Boolean vendorExclusion(Map<String, String> row) {
		if (!"dated_vendor_coverage".equals(row.get("exclusionEvidenceStatus"))) return null;
		if (!present(row.get("uei")) || !"signed_action".equals(row.get("dateBasis"))) return null;
		LocalDate signed = LocalDate.parse(row.getOrDefault("actionDate", "").split("[ T]")[0]);
		if (signed.isBefore(LocalDate.parse(row.getOrDefault("exclusionCoverageFrom", ""))) ||
				signed.isAfter(LocalDate.parse(row.getOrDefault("exclusionCoverageThrough", "")))) return null;
		return observed(row, "exclusionFlag", "exclusionEvidenceSource");
	}

	private static boolean procurementExclusionFlag(Map<String, String> row) {
		// Unmarked fixtures retain their historical competition-proxy semantics.
		// Neither that replay nor a false placeholder establishes vendor status.
		if (row.containsKey("exclusionEvidenceStatus")) {
			String status = row.get("exclusionEvidenceStatus").trim();
			if (status.equals("not_observed_in_contract_awards")) {
				if (flag(row.get("exclusionFlag"))) {
					throw new IllegalArgumentException("Procurement exclusion flag contradicts unobserved evidence status");
				}
				return false;
			}
			if (status.equals("dated_vendor_coverage")) return flag(row.get("exclusionFlag"));
			if (!status.equals("legacy_competition_proxy")) {
				throw new IllegalArgumentException("Unsupported procurement exclusion evidence status");
			}
		}
		return flag(row.get("exclusionFlag")) || row.getOrDefault("competitionType", "").toUpperCase().contains("EXCLUSION");
	}

	private static boolean flag(String value) {
		return value != null && List.of("1", "true", "yes", "y").contains(value.trim().toLowerCase());
	}
	
	private static boolean present(String value) {
		return value != null && !value.isBlank();
	}
	
	private static int modificationSequence(String value) {
		if (value == null || value.isBlank()) {
			return 0;
		}
		String text = value.trim();
		int index = text.length() - 1;
		while (index >= 0 && Character.isDigit(text.charAt(index))) {
			index--;
		}
		if (index == text.length() - 1) {
			return 0;
		}
		return Integer.parseInt(text.substring(index + 1));
	}
}
