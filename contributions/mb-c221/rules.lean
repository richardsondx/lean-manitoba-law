/- mb-c221 · Manitoba Laws bilingual consolidation. See README.md for statutory scope, language differences and external inputs. -/
namespace Manitoba.mb_c221

def developDue (monthsSinceCommencement : Nat) (developed : Prop) : Prop :=
  12 ≤ monthsSinceCommencement ∧ ¬ developed
def reviewDue (yearsSinceReview : Nat) (reviewed : Prop) : Prop :=
  5 ≤ yearsSinceReview ∧ ¬ reviewed
def reportDue (monthsAfterFiscalYear : Nat) (prepared : Prop) : Prop :=
  6 ≤ monthsAfterFiscalYear ∧ ¬ prepared

def consultationMet (members sectorRepresentatives othersMinisterConsidersAppropriate : Prop) : Prop :=
  members ∧ sectorRepresentatives ∧ othersMinisterConsidersAppropriate

-- ss. 3, 6 and 7. The deadline depends on the event: 12 months after commencement
-- for development, or the end of the applicable five-year period for review.
def completedAfterConsultationBy (consultationComplete : Prop)
    (consultationThenActionInOrder : Prop) (actionDay deadline : Nat) : Prop :=
  consultationComplete ∧ consultationThenActionInOrder ∧ actionDay ≤ deadline

def strategyPrinciples (consultation cooperativeAdvantage diversification innovation : Prop) : Prop :=
  consultation ∧ cooperativeAdvantage ∧ diversification ∧ innovation

def strategyContents (goals objectives activities : Prop) : Prop :=
  goals ∧ objectives ∧ activities -- each directed to promoting, stimulating and sustaining cooperative housing

def publicationMet (descriptionOnGovernmentWebsite types establishment governance : Prop) : Prop :=
  descriptionOnGovernmentWebsite ∧ types ∧ establishment ∧ governance

def annualReportMet (preparedDay sixMonthDeadline : Nat)
    (previousYearProgress previousYearActivities includedInDepartmentAnnualReport : Prop) : Prop :=
  preparedDay ≤ sixMonthDeadline ∧ previousYearProgress ∧ previousYearActivities ∧ includedInDepartmentAnnualReport

def delegationValid (written ownDepartmentEmployee manitobaHousingAndRenewalCorporation : Prop) : Prop :=
  written ∧ (ownDepartmentEmployee ∨ manitobaHousingAndRenewalCorporation)

-- ss. 1, 10. A power/duty must arise under this Act; a delegate must receive the
-- relevant power/duty in writing. The minister is the appointee administering C221.
def authorizedActor (appointedMinister underThisAct written ownDepartmentEmployee
    housingAndRenewalCorporation : Prop) : Prop :=
  underThisAct ∧ (appointedMinister ∨ delegationValid written ownDepartmentEmployee housingAndRenewalCorporation)
def cooperativeHousing (providedByCoopUnderCooperativesAct : Prop) : Prop :=
  providedByCoopUnderCooperativesAct

-- ss. 2, 4–5. The listed forms of diversification and innovative uses are examples.
structure StrategyFindings where
  basedOnConsultationConsideringParticipatoryNature : Prop
  profilesDistinctMemberAndCommunityBenefits : Prop
  diversifiesFinancialAndOrganizationalModels : Prop
  raisesAwarenessOfModels : Prop
  raisesAwarenessOfInnovativeUsesMeetingHousingNeeds : Prop
  goalsForPromotionStimulationAndSustainmentInManitoba : Prop
  objectivesForSamePurposes : Prop
  activitiesForSamePurposes : Prop

def strategyMeetsEn (f : StrategyFindings) : Prop :=
  strategyPrinciples f.basedOnConsultationConsideringParticipatoryNature
    f.profilesDistinctMemberAndCommunityBenefits f.diversifiesFinancialAndOrganizationalModels
    (f.raisesAwarenessOfModels ∧ f.raisesAwarenessOfInnovativeUsesMeetingHousingNeeds) ∧
  strategyContents f.goalsForPromotionStimulationAndSustainmentInManitoba
    f.objectivesForSamePurposes f.activitiesForSamePurposes

-- French s. 5 names objectifs and activités. No separate goals category is stated there.
def strategyContentsFr (objectifs activites : Prop) : Prop := objectifs ∧ activites
-- French s. 8 identifies the strategy as what is published, and the website
-- as the location of the information. English refers to the description and its contents.
def publicationFr (strategyOnGovernmentWebsite siteExplainsTypes siteExplainsEstablishment
    siteExplainsGovernance : Prop) : Prop :=
  strategyOnGovernmentWebsite ∧ siteExplainsTypes ∧ siteExplainsEstablishment ∧ siteExplainsGovernance

-- ss. 3, 6–7. Time order may be established even when two events occur on one day.
-- Supply the commission of the reviewer/developer separately under ss. 1 and 10.
def strategyActionMet (authorized members representatives otherAppropriate consultedBeforeAction : Prop)
    (actionDate firstPermittedDate deadline : Nat) : Prop :=
  authorized ∧ firstPermittedDate ≤ actionDate ∧
    completedAfterConsultationBy (consultationMet members representatives otherAppropriate)
      consultedBeforeAction actionDate deadline

-- s. 9. Apply to each fiscal year using legally calculated calendar deadlines.
def fiscalReportMet (authorized : Prop) (yearEnd preparedDay sixMonthDeadline : Nat)
    (progress activities includedInDepartmentReport : Prop) : Prop :=
  authorized ∧ yearEnd < preparedDay ∧
    annualReportMet preparedDay sixMonthDeadline progress activities includedInDepartmentReport

-- ss. 11–12. Both dates are valid civil dates in YYYYMMDD form here.
def chapter : String := "C221"
def inForce (date : Nat) : Bool := decide (20140612 ≤ date)
def initialDevelopmentDeadline : Nat := 20150612

-- s. 4. English profiles the advantages specific to members and communities.
-- French calls for determining the individual and collective advantages.
def cooperativeAdvantageEn (profilesDistinctMemberBenefits profilesDistinctCommunityBenefits : Prop) : Prop :=
  profilesDistinctMemberBenefits ∧ profilesDistinctCommunityBenefits
def cooperativeAdvantageFr (determinesIndividualAdvantages determinesCollectiveAdvantages : Prop) : Prop :=
  determinesIndividualAdvantages ∧ determinesCollectiveAdvantages

-- s. 9(1). English calls the reference period "the previous year" after
-- referring to the fiscal year end. French specifies the preceding fiscal
-- exercise. These inputs refer to the report actually being assessed.
def reportPeriodEn (progressAndActivitiesInPreviousYear : Bool) : Bool :=
  progressAndActivitiesInPreviousYear
def reportPeriodFr (progressAndActivitiesInPreviousFiscalExercise : Bool) : Bool :=
  progressAndActivitiesInPreviousFiscalExercise

-- Boundary cases for the source predicates.
example : developDue 12 False := by simp [developDue]
example : ¬ publicationMet True True True False := by simp [publicationMet]

end Manitoba.mb_c221
