package lobbycapture.calibration;


/** Null indicators and NaN offers are unobserved. The archived proxy values are for replay only. */
public record ProcurementAwardRecord(
		String awardId,
		String recipient,
		String agency,
		String subAgency,
		String issueDomain,
		double amount,
		double numberOfOffers,
		Boolean priceOnlyAward,
		boolean exPostModification,
		String actionDate,
		String competitionType,
		Boolean protestFiled,
		Boolean exclusionFlag,
		Boolean firewallCovered,
		boolean knownUei,
		boolean knownPiid,
		Legacy legacy
)
{
	public record Legacy(boolean price, boolean protest, boolean exclusion, boolean firewall) {}

	public ProcurementAwardRecord(String awardId, String recipient, String agency, String subAgency, String issueDomain,
			double amount, double numberOfOffers, boolean priceOnlyAward, boolean exPostModification,
			String actionDate, String competitionType, boolean protestFiled, boolean exclusionFlag,
			boolean firewallCovered, boolean knownUei, boolean knownPiid) {
		this(awardId, recipient, agency, subAgency, issueDomain, amount, numberOfOffers, null, exPostModification,
				actionDate, competitionType, null, null, null, knownUei, knownPiid,
				new Legacy(priceOnlyAward, protestFiled, exclusionFlag, firewallCovered));
	}

	public boolean initialAward() {
		return !exPostModification;
	}
	
	public boolean limitedCompetition() {
		String text = competitionType == null ? "" : competitionType.toUpperCase();
		return text.contains("NOT COMPETED")
				|| text.contains("LIMITED")
				|| text.contains("SOLE SOURCE")
				|| text.contains("EXCLUSION");
	}
}
