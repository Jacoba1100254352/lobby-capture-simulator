package lobbycapture.metrics;


public record ScenarioReport(
		String scenarioKey,
		String scenarioName,
		ContestCounts counts,
		int runsWithEligibleContests,
		int runsWithReforms,
		double capturePerGeneratedSeedStdDev,
		double enactmentSeedStdDev,
		double hiddenCaptureIndex,
		double substitutionRisk,
		double averageCaptureIndex,
		double averagePublicInterestScore,
		double publicPreferenceDistortion,
		double privateGainRatio,
		double lobbySpendPerContest,
		double clientFundingPerContest,
		double donorInfluenceGini,
		double averageDisclosureLag,
		double lobbyingDisclosureLag,
		double campaignDisclosureLag,
		double defensiveReformSpendShare,
		double captureReturnOnSpend,
		double publicBenefitPerInfluenceDollar,
		double visibleLobbyingSpendShare,
		double directAccessSpendShare,
		double agendaAccessSpendShare,
		double informationDistortionSpendShare,
		double publicCampaignSpendShare,
		double litigationThreatSpendShare,
		double campaignFinanceSpendShare,
		double darkMoneySpendShare,
		double revolvingDoorSpendShare,
		double intermediarySpendShare,
		double defensiveChannelSpendShare,
		double detectionRate,
		double reportingErrorDetectionRate,
		double campaignSanctionIncidence,
		double sanctionRate,
		double enforcementCapacityIndex,
		double averagePolicyDistortion,
		double regulatoryDrift,
		double enforcementForbearanceRate,
		double procurementBiasIndex,
		double darkMoneyTraceability,
		double darkMoneyDirectVisibility,
		double largeDonorDependence,
		double voucherParticipationRate,
		double voucherResidentParticipation,
		double publicFinancingShare,
		double publicFinancingCandidateUptake,
		double revolvingDoorInfluence,
		double commentRecordDistortion,
		double commentAuthenticity,
		double templateCommentSaturation,
		double commentUniqueInformationShare,
		double commentReviewBurden,
		double commentProceduralAckRate,
		double commentSubstantiveUptake,
		double commentCompressionRate,
		double commentFloodingIndex,
		double technicalClaimCredibility,
		double technicalRulemakingDistortion,
		double channelSwitchRate,
		double evasionShiftRate,
		double evasionPenaltyRate,
		double substitutionPressure,
		double influencePreservationRate,
		double hiddenInfluenceShare,
		double netTransparencyGain,
		double messengerSubstitutionRate,
		double venueSubstitutionRate,
		double clientFundingAdaptation,
		double regulatorAttentionIndex,
		double regulatorQueueBacklog,
		double watchdogFocusIndex,
		double watchdogBudgetConcentration,
		double adaptationSpeed,
		double reformDecayPressure,
		double legitimateAdvocacyChillRate,
		double constitutionalChallengeDelay,
		double administrativeCostIndex,
		double captureRateSeedStdDev,
		double hiddenInfluenceSeedStdDev,
		double totalInfluenceDistortionSeedStdDev,
		double networkOpacityIndex,
		double donorNetworkConcentration,
		double intermediaryCentrality,
		double officialAccessCentrality,
		double procurementNetworkExposure,
		double revolvingDoorBridgeIndex,
		double commentNetworkLoad,
		double venueShiftNetworkLoad,
		double networkLegibilityIndex,
		double crossVenueDetectionIndex,
		double participationProtectionIndex,
		double speechRestrictionRisk,
		double switchScoreEqualWeight,
		double switchScoreAnonymityHeavy,
		double switchScoreEnforcementCostHeavy,
		double switchDisclosureCost
)
{
	public int totalContests() { return counts.generated(); }
	public int capturedContests() { return counts.captured(); }
	public int antiCaptureReforms() { return counts.reforms(); }
	public int enactedAntiCaptureReforms() { return counts.enacted(); }
	public int eligibleContests() { return counts.eligible(); }
	public double captureRate() { return counts.captureAmongEligible(); }
	public double observedCaptureRate() { return captureRate(); }
	public double capturePerGeneratedContest() { return counts.capturePerGenerated(); }
	public double antiCaptureSuccessRate() { return counts.enactmentAmongReforms(); }

	/** V2 combines pooled terms before clamping. The capture term uses eligible cases. */
	public double totalInfluenceDistortion() {
		return Math.min(1.0, Math.max(0.0, distortionRawComponentSum()));
	}

	public double captureControlScore() {
		if (eligibleContests() == 0) {
			return Double.NaN;
		}
		double common = MetricDefinition.average(
				MetricDefinition.lowerIsBetter(captureRate()),
				MetricDefinition.lowerIsBetter(averageCaptureIndex),
				MetricDefinition.lowerIsBetter(hiddenCaptureIndex),
				MetricDefinition.lowerIsBetter(totalInfluenceDistortion()),
				MetricDefinition.lowerIsBetter(substitutionRisk),
				MetricDefinition.lowerIsBetter(privateGainRatio / 5.0),
				MetricDefinition.lowerIsBetter(publicPreferenceDistortion),
				MetricDefinition.lowerIsBetter(enforcementForbearanceRate),
				MetricDefinition.lowerIsBetter(evasionPenaltyRate),
				MetricDefinition.lowerIsBetter(hiddenInfluenceShare),
				MetricDefinition.lowerIsBetter(influencePreservationRate),
				MetricDefinition.lowerIsBetter(regulatorQueueBacklog),
				MetricDefinition.lowerIsBetter(reformDecayPressure),
				MetricDefinition.normalizeSigned(netTransparencyGain),
				crossVenueDetectionIndex,
				regulatorAttentionIndex,
				watchdogFocusIndex,
				enforcementCapacityIndex
		);
		// In a scenario without reform opportunities there are only 18 applicable terms.
		if (antiCaptureReforms() == 0) {
			return common;
		}
		return (18.0 * common + antiCaptureSuccessRate() * MetricDefinition.lowerIsBetter(substitutionRisk)) / 19.0;
	}
	
	public double distortionMinimizationScore() {
		if (eligibleContests() == 0) {
			return Double.NaN;
		}
		return MetricDefinition.average(
				MetricDefinition.lowerIsBetter(totalInfluenceDistortion()),
				MetricDefinition.lowerIsBetter(substitutionRisk),
				MetricDefinition.lowerIsBetter(hiddenCaptureIndex),
				MetricDefinition.lowerIsBetter(networkOpacityIndex),
				MetricDefinition.lowerIsBetter(venueShiftNetworkLoad),
				MetricDefinition.lowerIsBetter(speechRestrictionRisk),
				MetricDefinition.lowerIsBetter(administrativeCostIndex),
				crossVenueDetectionIndex
		);
	}

	public double designLoss() {
		return Math.max(
				0.0,
				(0.30 * totalInfluenceDistortion())
						+ (0.20 * hiddenCaptureIndex)
						+ (0.16 * substitutionRisk)
						+ (0.10 * administrativeCostIndex)
						+ (0.09 * networkOpacityIndex)
						+ (0.07 * legitimateAdvocacyChillRate)
						+ (0.06 * speechRestrictionRisk)
						- (0.05 * crossVenueDetectionIndex)
							- (0.03 * participationProtectionIndex)
		);
	}

	public double distortionObservedComponent() {
		return (0.16 * captureRate()) + (0.16 * averageCaptureIndex);
	}

	public double distortionHiddenSubstitutionComponent() {
		return (0.15 * hiddenCaptureIndex)
				+ (0.09 * hiddenInfluenceShare)
				+ (0.08 * influencePreservationRate);
	}

	public double distortionInformationProcurementComponent() {
		return (0.12 * averagePolicyDistortion)
				+ (0.07 * procurementBiasIndex)
				+ (0.05 * commentFloodingIndex)
				+ (0.04 * technicalRulemakingDistortion);
	}

	public double distortionNetworkVenueComponent() {
		return (0.04 * networkOpacityIndex)
				+ (0.03 * intermediaryCentrality)
				+ (0.03 * procurementNetworkExposure)
				+ (0.03 * venueShiftNetworkLoad);
	}

	public double distortionProcessBurdenComponent() {
		return (0.06 * enforcementForbearanceRate) + (0.02 * administrativeCostIndex);
	}

	public double distortionRawComponentSum() {
		return distortionObservedComponent()
				+ distortionHiddenSubstitutionComponent()
				+ distortionInformationProcurementComponent()
				+ distortionNetworkVenueComponent()
				+ distortionProcessBurdenComponent();
	}

	public double distortionEqualWeightDiagnostic() {
		if (eligibleContests() == 0) {
			return Double.NaN;
		}
		return MetricDefinition.average(
				captureRate(),
				hiddenCaptureIndex,
				averagePolicyDistortion,
				procurementBiasIndex,
				commentFloodingIndex,
				technicalRulemakingDistortion,
				networkOpacityIndex,
				venueShiftNetworkLoad,
				administrativeCostIndex
		);
	}

	public double distortionHiddenDiscountedDiagnostic() {
		return Math.min(
				1.0,
				Math.max(
						0.0,
						distortionObservedComponent()
								+ (0.50 * distortionHiddenSubstitutionComponent())
								+ distortionInformationProcurementComponent()
								+ distortionNetworkVenueComponent()
								+ distortionProcessBurdenComponent()
				)
		);
	}

	public double designLossBurdenHeavy() {
		return Math.max(
				0.0,
				(0.28 * totalInfluenceDistortion())
						+ (0.18 * hiddenCaptureIndex)
						+ (0.14 * substitutionRisk)
						+ (0.20 * administrativeCostIndex)
						+ (0.08 * networkOpacityIndex)
						+ (0.14 * legitimateAdvocacyChillRate)
						+ (0.07 * speechRestrictionRisk)
						- (0.05 * crossVenueDetectionIndex)
						- (0.04 * participationProtectionIndex)
		);
	}

	public double representationScore() {
		return MetricDefinition.average(
				averagePublicInterestScore,
				MetricDefinition.lowerIsBetter(largeDonorDependence),
				MetricDefinition.lowerIsBetter(donorInfluenceGini),
				voucherResidentParticipation,
				publicFinancingCandidateUptake,
				participationProtectionIndex,
				commentUniqueInformationShare,
				commentSubstantiveUptake,
				MetricDefinition.lowerIsBetter(watchdogBudgetConcentration),
				MetricDefinition.lowerIsBetter(Math.abs(clientFundingAdaptation - 1.0)),
				MetricDefinition.lowerIsBetter(publicPreferenceDistortion)
		);
	}
	
	public double reformFeasibilityScore() {
		return MetricDefinition.average(
				MetricDefinition.lowerIsBetter(administrativeCostIndex),
				MetricDefinition.lowerIsBetter(legitimateAdvocacyChillRate),
				MetricDefinition.lowerIsBetter(constitutionalChallengeDelay),
				MetricDefinition.lowerIsBetter(speechRestrictionRisk),
				participationProtectionIndex,
				detectionRate
		);
	}
	
	public double directionalScore() {
		if (eligibleContests() == 0) {
			return Double.NaN;
		}
		return MetricDefinition.average(captureControlScore(), representationScore(), reformFeasibilityScore(), distortionMinimizationScore());
	}
}
