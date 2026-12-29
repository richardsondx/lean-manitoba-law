/- Manitoba Plumbing Code, M.R. 80/2023. Provincial amendments. See scope notes.
   https://web2.gov.mb.ca/laws/regs/current/080-2023.php
   Read README.md for scope, units, external inputs and unresolved questions. -/
namespace Manitoba.mb_80_2023

-- ss. 1–2 and 4. Edition selection under this regulation with its Schedule applied.
-- Subject to The Buildings Act. No superseding statutory authority is assumed.
def adopted (edition : Nat) (replacement : Prop) : Prop :=
  edition = 2020 ∧ ¬ replacement

-- Dates are valid YYYYMMDD values. This is a commencement check, not a version history.
abbrev commenced (date : Nat) : Prop := 20240101 ≤ date

inductive Language where
  | english | french
  deriving DecidableEq

-- s. 3. Repeal by this instrument alone, on commencement.
abbrev repealedByThisRegulation (date number year : Nat) : Prop :=
  commenced date ∧ number = 32 ∧ year = 2011


-- Sch. 1(2), Div. A 1.4.1.2.(1).
abbrev potable (meetsActStandards meetsRegulationStandards : Prop) : Prop :=
  meetsActStandards ∧ meetsRegulationStandards

abbrev historicBuilding (designatedHeritage designatedMunicipalHeritage : Prop) : Prop :=
  designatedHeritage ∨ designatedMunicipalHeritage

abbrev equalFlow (cold hot : Prop) : Prop := cold ∧ hot
abbrev unequalFlow (cold hot : Prop) : Prop := (cold ∧ ¬ hot) ∨ (hot ∧ ¬ cold)

inductive Flow where
  | equal | unequal
  deriving DecidableEq

-- Sch. 2(3), Div. B 2.2.1.7.(1). Same SCC-accredited body for all conditions.
abbrev materialRule (accredited certified approved bearsAuthorizedEvidence : Prop) : Prop :=
  accredited ∧ certified ∧ approved ∧ bearsAuthorizedEvidence

-- Sch. 2(4), Div. B 2.2.10.6.(8). Test the fixture presently under review.
abbrev historicException (historicFixture inHistoricBuilding : Prop) : Prop :=
  historicFixture ∧ inHistoricBuilding

abbrev replacementDuty (replacesExemptFixture newFixtureHasHistoricalImportance : Prop) : Prop :=
  replacesExemptFixture ∧ ¬ newFixtureHasHistoricalImportance

-- Sch. 2(5), Div. B 2.4.4.3.(5). A floor drain or trap in a vehicle garage,
-- parking garage, car wash or similar building. Size expressed in thousandths of an inch.
abbrev drainRule (listedBuilding servesInterceptor : Prop) (sizeMilliInches : Nat) : Prop :=
  listedBuilding ∧ servesInterceptor → 4000 ≤ sizeMilliInches

-- Sch. 2(6), Div. B 2.4.11.1.(1)–(2). Applies separately from the measured limits.
abbrev unitStandards (conformsB55_2 efficiencyMeasuredB55_1 lossMeasuredB55_1 : Prop) : Prop :=
  conformsB55_2 ∧ efficiencyMeasuredB55_1 ∧ lossMeasuredB55_1

-- Sentences (3)–(4). Measurements under the stated test condition in those sentences.
abbrev measuredRule (f : Flow) (showers efficiencyBps lossPa : Nat) : Prop :=
  4200 ≤ efficiencyBps ∧
    match f with
    | .equal => (showers ≤ 2 ∧ lossPa ≤ 20700) ∨ (2 < showers ∧ lossPa ≤ 13800)
    | .unequal => (showers ≤ 3 ∧ lossPa ≤ 20700) ∨ (3 < showers ∧ lossPa ≤ 13800)

-- Sch. 2(7), Div. B 2.6.1.6.(6). Permission for a nonconforming fixture under this Article.
abbrev permission (priorWrittenAuthorityApproval historic careOrDetention passengerStation : Prop) :
    Prop :=
  priorWrittenAuthorityApproval ∧ (historic ∨ careOrDetention ∨ passengerStation)

-- Sch. 2(8), Div. B 2.7.1.1.(6), for each installed non-potable system.
abbrev nonPotableRule (performanceB128_3 engineerDesignedAndCertified
    designB128_1 fabricationB128_1 installationB128_1 : Prop) : Prop :=
  performanceB128_3 ∧ engineerDesignedAndCertified ∧
  designB128_1 ∧ fabricationB128_1 ∧ installationB128_1

-- Sch. 2(9), Div. B 2.7.3.1.–2.7.3.2.
abbrev compostingRule (designNSF41 fabricationNSF41 priorWrittenAuthorityApproval
    installedPerManufacturer : Prop) : Prop :=
  designNSF41 ∧ fabricationNSF41 ∧ priorWrittenAuthorityApproval ∧ installedPerManufacturer


-- Sch. 1(2)(a), Div. A 1.4.1.2.(1). The designator is the same responsible body.
abbrev authority (responsibleGovernmentBody designatedOfficialOrAgency : Prop) : Prop :=
  responsibleGovernmentBody ∨ designatedOfficialOrAgency

abbrev passengerStation (lang : Language) (building boarding alighting : Prop) : Prop :=
  building ∧ match lang with
    | .english => boarding ∧ alighting
    | .french => boarding ∨ alighting

-- Sch. 1(3). Div. A 1.5.3.1.–2. Includes all listed names and abbreviations.
inductive Reference where | nbc | npc | other
inductive ManitobaCode where | building | plumbing
  deriving DecidableEq
def latestUnderBuildingsAct : Reference → Option ManitobaCode
  | .nbc => some .building
  | .npc => some .plumbing
  | .other => none

-- Sch. 2(2). Div. B Table 1.3.1.2. Regulatory references by function.
inductive StandardUse where
  | recoveryMeasurement | recoveryUnit | nonPotablePerformance | compostingDesign
def standardAndArticle : StandardUse → String × String
  | .recoveryMeasurement => ("CSA B55.1:20", "2.4.11.1")
  | .recoveryUnit => ("CSA B55.2:20", "2.4.11.1")
  | .nonPotablePerformance => ("CAN/CSA B128.3:12 (R2021)", "2.7.1.1.(6)")
  | .compostingDesign => ("NSF/ANSI 41-2018", "2.7.3.1.(1)")

-- Sch. 2(4). Apply only to a replacement of an exempt fixture.
abbrev replacementRule (replacesExempt historicallyImportant meetsSentenceTwo : Prop) : Prop :=
  replacementDuty replacesExempt historicallyImportant → meetsSentenceTwo

-- Sch. 2(5). Div. B 2.4.4.3.(5). Apply the four-inch rule to each relevant drain/trap.
inductive Site where | vehicleGarage | parkingGarage | carWash | similar | other
  deriving DecidableEq
abbrev siteDrainRule (site : Site) (servesInterceptor : Prop) (sizeMilliInches : Nat) : Prop :=
  drainRule (site ≠ .other) servesInterceptor sizeMilliInches

-- Sch. 2(8). The non-potable classification comes from The Drinking Water
-- Safety Act s. 1(1). Engineer status comes from the professions statute.
abbrev installedSystemRule (installed classifiedUnderDrinkingWaterSafetyAct
    performance engineer design fabrication installation : Prop) : Prop :=
  installed ∧ classifiedUnderDrinkingWaterSafetyAct →
    nonPotableRule performance engineer design fabrication installation

-- Sch. 1(2)(a). English official and French mandataire are supplied separately.
abbrev authorityReading (lang : Language) (responsibleBody designatedAgency
    designatedOfficial designatedAgent : Prop) : Prop :=
  authority responsibleBody (designatedAgency ∨
    if lang = .english then designatedOfficial else designatedAgent)

-- Sch. 2(3), Div. B 2.2.1.7.(1)(b). All findings concern the same body and item.
abbrev materialReading (lang : Language) (accredited certified approved
    bearsEvidenceOfAuthorizedAcceptance markIndicatesAcceptance markIndicatesAuthorizedForm : Prop) :
    Prop :=
  materialRule accredited certified approved
    (if lang = .english then bearsEvidenceOfAuthorizedAcceptance
     else markIndicatesAcceptance ∧ markIndicatesAuthorizedForm)

-- Sch. 2(5), Div. B 2.4.4.3.(5). National "size" and diameter may require
-- different facts. Units for both are thousandths of an inch.
abbrev drainReading (lang : Language) (site : Site) (servesInterceptor : Prop)
    (size diameter : Nat) : Prop :=
  siteDrainRule site servesInterceptor (if lang = .english then size else diameter)


-- NPC 2020 Division B 2.2.10.6.(1)–(3), with Manitoba Sch. 2(4).
-- The historic exception affects Sentence (2) only. Table flow rates are
-- supplied in tenths of L/min. The caller classifies the fitting and its use.
inductive SupplyUse where
  | privateLavatory | publicLavatory | ordinaryKitchen | shower | other
  deriving DecidableEq

def supplyFlowCap : SupplyUse → Option Nat
  | .privateLavatory => some 57
  | .publicLavatory => some 19
  | .ordinaryKitchen => some 83
  | .shower => some 76
  | .other => none

def fittingFlowDuty (use : SupplyUse) (healthcareLavatory emergencyEyewash
    emergencyShower historicFixture inHistoricBuilding integralLimiter : Prop)
    (flowTenths : Nat) : Prop :=
  ¬ healthcareLavatory → ¬ emergencyEyewash → ¬ emergencyShower →
    ¬ historicException historicFixture inHistoricBuilding →
      match supplyFlowCap use with
      | none => True
      | some cap => integralLimiter ∧ flowTenths ≤ cap

def fittingArticleDuty (supplyFittingStandard automaticValveDuty flowDuty : Prop) : Prop :=
  supplyFittingStandard ∧ automaticValveDuty ∧ flowDuty

-- NPC 2020 Division B 2.6.1.6.(1)–(5), with Manitoba Sch. 2(7).
-- The permission is limited to a fixture's nonconformity with this Article.
-- All other applicable articles remain separately evaluated.
def flushingArticleDuty (nonconforming : Prop) (priorWritten historic careOrDetention
    passenger : Prop) : Prop :=
  ¬ nonconforming ∨ permission priorWritten historic careOrDetention passenger

def flushingCapacityDuty (servesClosetOrUrinal sufficientCapacity adjustedThoroughly
    manual singleFixture : Prop) : Prop :=
  (servesClosetOrUrinal → sufficientCapacity ∧ adjustedThoroughly) ∧
    (manual → singleFixture)

def flushingLimitDuty (residentialRetrofit singleFlushCloset infrastructureImpracticable
    integralLimiter : Prop) (ordinaryCap measured : Nat) : Prop :=
  integralLimiter ∧
    (measured ≤ ordinaryCap ∨
      (residentialRetrofit ∧ singleFlushCloset ∧ infrastructureImpracticable ∧ measured ≤ 60))


-- NPC 2020 Division B 2.4.4.3.(1)–(4), with Sch. 2(5).
-- Each implication concerns the same fixture and its discharge.
def interceptorDuty (foodWaste publicKitchen restaurant careOrDetention
    greaseInterceptor oilOrGasolinePossible oilInterceptor sandOrGrit
    suitableInterceptor sufficientCapacity : Prop) : Prop :=
  (foodWaste ∧ (publicKitchen ∨ restaurant ∨ careOrDetention) → greaseInterceptor) ∧
  (oilOrGasolinePossible → oilInterceptor) ∧ (sandOrGrit → suitableInterceptor) ∧
  ((greaseInterceptor ∨ oilInterceptor ∨ suitableInterceptor) → sufficientCapacity)

-- NPC 2020 Division B 2.7.1.1.(1)–(5), with Sch. 2(8).
-- Rainwater permissions are assessed under 2.7.2. Healthcare fixtures
-- remain excluded. Pressure is in kPa, with the exceedance trigger strict.
def nonPotableGeneralDuty (designedPerSubsection goodPractice ordinaryAllowedUse
    permittedRainwaterUse healthcareFixture potableSupply protectedSupply
    pressureMayExceed pressureReducedToLimit : Prop) : Prop :=
  designedPerSubsection ∧ goodPractice ∧
  (ordinaryAllowedUse ∨ permittedRainwaterUse) ∧ ¬ healthcareFixture ∧
  (potableSupply → protectedSupply) ∧ (pressureMayExceed → pressureReducedToLimit)

def nonPotablePressureDuty (maximumPossibleKPa : Nat) (reducingValveLimitsTo550 : Prop) : Prop :=
  550 < maximumPossibleKPa → reducingValveLimitsTo550

-- Boundary cases for the source predicates.
example : adopted 2020 False := by simp [adopted]
example : ¬ adopted 2020 True := by simp [adopted]

end Manitoba.mb_80_2023
