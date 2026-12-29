/- Manitoba Energy Code for Buildings, M.R. 79/2023. Provincial amendments. See scope notes.
   https://web2.gov.mb.ca/laws/regs/current/079-2023.php
   Read README.md for scope, units, external inputs and unresolved questions. -/
namespace Manitoba.mb_79_2023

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
  commenced date ∧ number = 213 ∧ year = 2013


-- Sch. 1(2)–(3), Div. A 1.1.1.1.(3), 1.4.1.2.(1). Includes construction camps
-- that are temporary buildings. Do not infer authorization from camp status.
abbrev temporaryBuildingNew (authorizedPeriodEnded removedByDeadline : Prop) : Prop :=
  authorizedPeriodEnded ∧ ¬ removedByDeadline

abbrev backUpSystem (installedToRunOnPrimaryOutage hasAnotherPurpose : Prop) : Prop :=
  installedToRunOnPrimaryOutage ∧ ¬ hasAnotherPurpose

-- Sch. 1(4), Div. A 1.5.3.1. Only the listed references in this Code.
inductive Reference where
  | nationalEnergyCodeOfCanadaForBuildings | nationalEnergyCodeForBuildings | necb | other

def useLatestManitobaEnergyCode : Reference → Bool
  | .other => false
  | _ => true

-- Sch. 2(2), Div. B 3.2.3.1.(5). All measurements are in mm.
structure Insulation where
  floorTopFromPerimeter : Nat
  floorBottomFromPerimeter : Nat
  belowGradeFromWall : Nat

abbrev footingCondition (depthMm : Nat) : Prop := depthMm < 600
abbrev insulationExtent (lengthMm : Nat) : Prop := 1200 ≤ lengthMm

abbrev footingRule (depthMm : Nat) (i : Insulation) : Prop :=
  footingCondition depthMm →
    insulationExtent i.floorTopFromPerimeter ∨
    insulationExtent i.floorBottomFromPerimeter ∨
    insulationExtent i.belowGradeFromWall


-- Sch. 1(2)–(3). Div. A 1.1.1.1.(3) extends the existing list. Do not
-- apply the rest of that sentence to a building that is merely a camp.
abbrev temporaryAtLocation (placedForAuthorizedPeriod periodEnded removedInTime : Prop) : Prop :=
  placedForAuthorizedPeriod ∧ ¬ temporaryBuildingNew periodEnded removedInTime

abbrev listedInSentenceThree (alreadyListed temporaryIncludingCamp : Prop) : Prop :=
  alreadyListed ∨ temporaryIncludingCamp

-- Sch. 2(3). Div. B 5.2.4.1.(3). Qualify the existing continuous-operation
-- phrase only. The consequence and all other conditions come from the NECB.
abbrev amendedContinuousOperation (continuous requiredUnderEnactment : Prop) : Prop :=
  continuous ∧ requiredUnderEnactment

-- Sch. 2(2), 3.2.3.1.(5)(b). Distinguish the qualifying lengths measured
-- under the English grade term and French mean-ground-level wording.
def footingReading (language : Language) (depth top bottom belowGrade belowMeanGround : Nat) : Bool :=
  footingCheckForReading depth top bottom
    (if language = .english then belowGrade else belowMeanGround)
where
  footingCheckForReading (d t b w : Nat) : Bool := decide (footingRule d ⟨t,b,w⟩)


-- NECB 2020 Division A 1.1.1.1, as amended by M.R. 79/2023, Sch. 1(2).
-- Scope of NBC Division A 1.3.3.2.(1) is supplied as a legal finding.
structure ApplicationFacts where
  newBuildingInNbcScope : Bool
  additionInScope : Bool
  subsequentAlterationOfOriginallyCompliantBuilding : Bool
  farmBuilding : Bool
  temporaryBuildingAtAuthorizedLocation : Bool

def energyCodeApplies (f : ApplicationFacts) : Prop :=
  f.farmBuilding = false ∧ f.temporaryBuildingAtAuthorizedLocation = false ∧
    (f.newBuildingInNbcScope = true ∨ f.additionInScope = true ∨
      f.subsequentAlterationOfOriginallyCompliantBuilding = true)

-- NECB 2020 Division B 5.2.4.1.(1)–(4), as amended by Sch. 2(3).
-- Evaluate a single opening. The continuous-operation exception requires
-- an enactment. A small opening permits an alternative damper type.
inductive OpeningKind where | intake | conditionedDischargeToOutsideOrUnconditioned | other
  deriving DecidableEq
inductive DamperKind where | motorized | manual | gravityOrSpring | other
  deriving DecidableEq
structure DamperFacts where
  opening : OpeningKind
  damper : DamperKind
  areaMm2 : Nat
  prohibitedByOtherRegulation : Bool
  systemRequiredToOperateContinuously : Bool
  continuousOperationRequiredUnderEnactment : Bool

def damperExemption (f : DamperFacts) : Prop :=
  f.prohibitedByOtherRegulation = true ∨
    (f.systemRequiredToOperateContinuously = true ∧ f.continuousOperationRequiredUnderEnactment = true)

def damperRequiredTypeMet (f : DamperFacts) : Prop :=
  f.opening = .other ∨ damperExemption f ∨ f.damper = .motorized ∨
    (f.areaMm2 ≤ 80000 ∧
      ((f.opening = .intake ∧ f.damper = .manual) ∨
       (f.opening = .conditionedDischargeToOutsideOrUnconditioned ∧ f.damper = .gravityOrSpring)))

-- Sch. 2(2) incorporates the level in NECB 3.2.3.1.(1). The three
-- placements must each be assessed at that level. A qualifying length
-- denotes the continuous extent meeting that level, in millimetres.
def qualifiedFooting (depthMm : Nat) (i : Insulation)
    (topMeetsLevel bottomMeetsLevel belowMeetsLevel : Prop) : Prop :=
  depthMm < 600 →
    (1200 ≤ i.floorTopFromPerimeter ∧ topMeetsLevel) ∨
    (1200 ≤ i.floorBottomFromPerimeter ∧ bottomMeetsLevel) ∨
    (1200 ≤ i.belowGradeFromWall ∧ belowMeetsLevel)


-- NECB 2020 Table 3.2.3.1., wall row. HDD is taken at 18 C for
-- Sentence (1). Values are thousandths of W/(m² K).
def groundWallMaxU (hdd18 : Nat) : Nat :=
  if hdd18 < 3000 then 568
  else if hdd18 < 4000 then 379
  else if hdd18 < 7000 then 284
  else 210

def groundWallSentenceOne (hdd18 actualMilliU : Nat) : Prop :=
  actualMilliU ≤ groundWallMaxU hdd18

-- NECB 5.2.4.2. Evaluate a required damper. Location permissions
-- concern the position; automatic closure is assessed separately.
-- Leakage is in thousandths of L/(s m²), at 250 Pa.
def damperLocationDuty (nearEnvelope inboardDuctInsulated
    inExternalHeatingOrCoolingEquipment : Prop) : Prop :=
  nearEnvelope ∨ inboardDuctInsulated ∨ inExternalHeatingOrCoolingEquipment

def motorizedLeakageDuty (requiredMotorized testedBothStandards : Prop)
    (leakageAt250Pa : Nat) : Prop :=
  requiredMotorized → testedBothStandards ∧ leakageAt250Pa ≤ 15000

-- Boundary cases for the source predicates.
example : adopted 2020 False := by simp [adopted]
example : ¬ adopted 2020 True := by simp [adopted]

end Manitoba.mb_79_2023
