/- mb-o8 · Manitoba Laws bilingual consolidation. See README.md for statutory scope, language differences and external inputs. -/
namespace Manitoba.mb_o8

-- ss. 1, 3(4.1)(c)(v), 9.1. A designated marker is a designated non-profit.
def recreationalTrail (publicFreeMultipurpose reasonableMarking associationOrDesignatedMarker : Bool) : Bool :=
  publicFreeMultipurpose && reasonableMarking && associationOrDesignatedMarker

structure PremisesFacts where
  publicHighwayOrRoad : Bool := false
  drainageWorks : Bool := false
  bodyOfWater : Bool := false
  crownDevelopedSwimmingOrBoatArea : Bool := false
  recreationalTrail : Bool := false
  publicWalkwayOrSidewalk : Bool := false

def crownExclusion (p : PremisesFacts) : Bool :=
  p.publicHighwayOrRoad || p.drainageWorks || (p.bodyOfWater && !p.crownDevelopedSwimmingOrBoatArea) ||
    p.recreationalTrail
def municipalExclusion (p : PremisesFacts) : Bool :=
  p.publicHighwayOrRoad || p.publicWalkwayOrSidewalk || p.recreationalTrail

-- ss. 8–10. Exclusions attach to a particular duty or particular occupier, even
-- when there is another occupier. The order or date of an agreement/lease alone
-- is no bar under ss. 4(5), 6(6). The date test here concerns the cause of action.
def sections3to6Apply (causeAfter30Sep1983 crownOccupier municipalOccupier : Bool)
    (p : PremisesFacts) (employerToEmployee transportHireOrCarriageForReward
    hotelkeepersAct bailment : Bool) : Bool :=
  causeAfter30Sep1983 && !(crownOccupier && crownExclusion p) &&
    !(municipalOccupier && municipalExclusion p) &&
    !(employerToEmployee || transportHireOrCarriageForReward || hotelkeepersAct || bailment)

-- s. 3(4.1)(c). For a utility corridor the structure exception is specific to that branch.
def specifiedLand (agriculture forestryOrGrazing vacantOrUndeveloped forestOrWilderness
    trail golfCourseClosedForPlay privateRoad utilityRightOfWayOrCorridor structureOnUtilityLand : Bool) : Bool :=
  agriculture || forestryOrGrazing || vacantOrUndeveloped || forestOrWilderness || trail ||
    golfCourseClosedForPlay || privateRoad || (utilityRightOfWayOrCorridor && !structureOnUtilityLand)

def limitedDuty (unauthorizedOffRoad : Prop) (age : Nat)
    (criminalPurpose specifiedLand withoutPermission : Prop) : Prop :=
  unauthorizedOffRoad ∨ (12 ≤ age ∧ withoutPermission ∧ (criminalPurpose ∨ specifiedLand))

-- s. 3(1)–(3). The ordinary standard requires reasonable care for persons/property
-- on the premises including as to condition, activities and third-party conduct.
def ordinaryDuty (withinScope occupier entrantOrOwnerOfPropertyOnPremises
    assumedThisRisk limitedCircumstances : Prop) : Prop :=
  withinScope ∧ occupier ∧ entrantOrOwnerOfPropertyOnPremises ∧ ¬ assumedThisRisk ∧ ¬ limitedCircumstances

def limitedStandardMet (deliberatelyCreatedDangerToDoHarmOrDamage recklesslyDisregardedPresence : Prop) : Prop :=
  ¬ deliberatelyCreatedDangerToDoHarmOrDamage ∧ ¬ recklesslyDisregardedPresence

-- s. 3(5). A separately imposed special standard survives the exceptions in s. 3.
def higherStandardPreserved (specialStandardAppliesToClassAndCase : Prop) : Prop :=
  specialStandardAppliesToClassAndCase

-- ss. 4(1)–(4). Reasonableness includes relationship, injury or damage and hazard,
-- scope of the restriction, and steps taken to bring it to the affected person's attention.
def restrictionPermissible (expressAgreementStipulationOrNotice reasonableInAllCircumstances
    legallyEntitledToEnterOrUseWithoutPermission contraryToStatutoryLimit : Prop) : Prop :=
  expressAgreementStipulationOrNotice ∧ reasonableInAllCircumstances ∧
    ¬ legallyEntitledToEnterOrUseWithoutPermission ∧ ¬ contraryToStatutoryLimit

-- s. 4(3). Reasonable steps are a separate duty. The steps taken also inform the
-- overall reasonableness finding under s. 4(2).
def restrictionRequirementsMet (permissible reasonableNoticeSteps : Prop) : Prop :=
  permissible ∧ reasonableNoticeSteps

-- s. 5. Any co-occupier may rely on this statutory defence concerning the contractor
-- engaged by an occupier; liability independently imposed by another Act is preserved.
def contractorProtection (soleContractorNegligence reasonableSelection reasonableSupervision
    reasonableToUndertakeWork : Prop) : Prop :=
  soleContractorNegligence ∧ reasonableSelection ∧ reasonableSupervision ∧ reasonableToUndertakeWork

-- s. 6. A duty exists on the lease responsibility; actionability is requisite for default.
-- Statutorily imposed obligations count as lease obligations, including for subleases.
def qualifyingLeaseResponsibility (sublet maintenance repair : Prop) : Prop :=
  (¬ sublet ∧ (maintenance ∨ repair)) ∨ (sublet ∧ maintenance ∧ repair)
def landlordDuty (withinScope qualifyingLeaseMaintenanceOrRepairResponsibility claimantInScope : Prop) : Prop :=
  withinScope ∧ qualifyingLeaseMaintenanceOrRepairResponsibility ∧ claimantInScope
def landlordDefault (duty breach actionableAtOccupiersSuit : Prop) : Prop :=
  duty ∧ breach ∧ actionableAtOccupiersSuit

-- s. 1. The common-law status is a legal determination. Possession and relevant
-- control identify candidates for inclusion; the text says they may be included.
def candidateOccupier (physicalPossession controlsAndIsResponsibleForCondition
    controlsAndIsResponsibleForActivities controlsAndIsResponsibleForEntrants : Bool) : Bool :=
  physicalPossession || controlsAndIsResponsibleForCondition || controlsAndIsResponsibleForActivities ||
    controlsAndIsResponsibleForEntrants
def isOccupier (commonLawOccupier includedOnStatutoryGrounds : Bool) : Bool :=
  commonLawOccupier || includedOnStatutoryGrounds

inductive PremisesKind where
  | landOrNonportableStructure | water | shipOrVessel | trailerOrPortableStructure
  | railwayRollingStockVehicleOrAircraft | portableEquipment | other
  deriving DecidableEq
def expresslyIncludedPremises (kind : PremisesKind) (designedOrUsedAsResidenceBusinessShelter
    inOperation : Bool) : Bool :=
  match kind with
  | .landOrNonportableStructure | .water | .shipOrVessel => true
  | .trailerOrPortableStructure => designedOrUsedAsResidenceBusinessShelter
  | .railwayRollingStockVehicleOrAircraft => !inOperation
  | .portableEquipment | .other => false

-- s. 2. Common law still identifies the occupier; this Act displaces the specified
-- common-law duty and liability rules on matters within its temporal/subject scope.
inductive CommonLawQuestion where | occupierIdentity | dutyToClaimant | liabilityForBreach | other
def replacesCommonLaw (withinStatutoryScope : Bool) : CommonLawQuestion → Bool
  | .dutyToClaimant | .liabilityForBreach => withinStatutoryScope
  | _ => false

-- s. 3(1)–(3). Property owner presence is immaterial if the property is on the premises.
def protectedClaimant (entrant propertyOnPremises : Bool) : Bool := entrant || propertyOnPremises
inductive RiskSource where | premisesCondition | premisesActivity | thirdPartyConduct
def ordinaryStandardMet (_source : RiskSource) (reasonableCareForReasonableSafety : Prop) : Prop :=
  reasonableCareForReasonableSafety

-- s. 3(4.1)(a). 'Off-road' is the definition under The Off-Road Vehicles Act.
def unauthorizedOffRoadCircumstances (statutoryOffRoadVehicle permission drivingOrRiding
    personallyTowed ridingInOrOnTowedConveyance : Bool) : Bool :=
  statutoryOffRoadVehicle && !permission && (drivingOrRiding || personallyTowed || ridingInOrOnTowedConveyance)

-- ss. 4(1),(5). Prior express agreements are covered as are new ones. English
-- requires express agreement or express stipulation or notice. French s. 4(1)
-- does not attach 'expresse' to 'convention', unlike s. 4(5).
def variationMeansEn (expressAgreement expressStipulation notice : Bool) : Bool :=
  expressAgreement || expressStipulation || notice
def variationMeansFr (agreement expressStipulation notice : Bool) : Bool :=
  agreement || expressStipulation || notice
def ordinaryDutyExtension (occupier actingByStatutoryMeans : Prop) : Prop :=
  occupier ∧ actingByStatutoryMeans
def expressAgreementCoveredByS4 (expressAgreement : Bool) (_agreementDate : Nat) : Bool := expressAgreement

-- s. 4(2). These factors are mandatory and non-exhaustive. They do not by
-- themselves decide the reasonableness of the restriction.
def reasonablenessAssessment (relationship injuryAndHazard restrictionScope noticeSteps
    otherCircumstancesConsidered reasonableOnMerits : Prop) : Prop :=
  relationship ∧ injuryAndHazard ∧ restrictionScope ∧ noticeSteps ∧
    otherCircumstancesConsidered ∧ reasonableOnMerits

-- s. 5. Protects an occupier from liability under this Act on account of this
-- contractor alone. One occupier can invoke it when a different occupier hired the contractor.
def contractorDefenceForOccupier (claimUnderThisAct defendantOccupiesPremises
    contractorEngagedByAnOccupier damageOnPremises soleNegligence
    reasonableSelection reasonableSupervision reasonableWork : Prop) : Prop :=
  claimUnderThisAct ∧ defendantOccupiesPremises ∧ contractorEngagedByAnOccupier ∧ damageOnPremises ∧
  contractorProtection soleNegligence reasonableSelection reasonableSupervision reasonableWork

-- s. 6(5)–(6). Substantive duties imposed under an Act/law are deemed lease duties.
def leaseInScope (ordinaryLease statutoryLease contractOrLawConfersOccupationOnNonowner : Bool)
    (_leaseDate : Nat) : Bool :=
  ordinaryLease || statutoryLease || contractOrLawConfersOccupationOnNonowner
def leaseResponsibility (imposedUnderLease imposedUnderActOrLaw : Bool) : Bool :=
  imposedUnderLease || imposedUnderActOrLaw

-- ss. 3(5), 5(2), 6(4), 7–9. The first three rights/liabilities survive the
-- corresponding provision if externally established. Section 7 refers damages
-- arising from breach of a duty under this Act to the specified damages Act.
inductive Preserved where | higherStandard | otherActContractorLiability | landlordDutyUnderOtherLaw
def preservedObligation (_kind : Preserved) (imposedByApplicableLaw : Prop) : Prop := imposedByApplicableLaw
def damagesActApplies (damagesAriseFromBreachOfDutyUnderThisAct : Prop) : Prop :=
  damagesAriseFromBreachOfDutyUnderThisAct
def crownBoundForSection (sectionNumber : Nat) (crownOccupiesExcludedPremises : Bool) : Bool :=
  !(decide (3 ≤ sectionNumber ∧ sectionNumber ≤ 6) && crownOccupiesExcludedPremises)

-- s. 9.1. Designation of a different nonprofit requires a regulation by the
-- minister appointed to administer the Act. The named Association needs no designation.
def mayDesignateMarker (appointedMinister nonprofit byRegulation : Bool) : Bool :=
  appointedMinister && nonprofit && byRegulation

-- s. 10. Earlier express agreements and leases are recognized by ss. 4(5) and
-- 6(6); an earlier agreement alone does not revive a pre-cutoff cause of action.
def causeInTime (causeDate : Nat) : Bool := decide (19830930 < causeDate)

-- s. 6(4) uses 'landlord' in English and 'propriétaire' in French. The actor
-- need not be the same in each reading. Independently verify the other-law duty.
def preservedUnder6_4En (isLandlord dutyOtherwiseImposed : Bool) : Bool :=
  isLandlord && dutyOtherwiseImposed
def preservedUnder6_4Fr (isOwner dutyOtherwiseImposed : Bool) : Bool :=
  isOwner && dutyOtherwiseImposed

-- Boundary cases for the source predicates.
example : variationMeansEn false false true = true := rfl
example : causeInTime 19830930 = false := by decide

end Manitoba.mb_o8
