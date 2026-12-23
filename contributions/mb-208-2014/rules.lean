/- mb-208-2014 · Manitoba Laws bilingual consolidation. See README.md for statutory scope, language differences and external inputs. -/
namespace Manitoba.mb_208_2014

inductive TableUse where
  | elderlyHousingUnitOrHostel | licensedChildCareCentre | personalCareHome
  | homeTypeCare | hospital | licensedPremises | publicOrIndependentSchool
  | recreationCentre | hotelOrMotel | restaurantInBuildingWithDwelling
  deriving DecidableEq

def intervalMonths : TableUse → Nat
  | .elderlyHousingUnitOrHostel | .licensedChildCareCentre | .personalCareHome
  | .homeTypeCare | .hospital => 12
  | .licensedPremises | .publicOrIndependentSchool | .recreationCentre
  | .hotelOrMotel | .restaurantInBuildingWithDwelling => 36

-- s. 1(3) expressly included uses, subject to the final exclusion.
def expresslyIncludedHomeCare (fireCodeHomeCare licensedOrApprovedNonHostResidentialCare
    licensedChildCareUnder17_99 similarFullTimePlacementByIndigenousProvider
    detention treatment : Bool) : Bool :=
  (fireCodeHomeCare || licensedOrApprovedNonHostResidentialCare || licensedChildCareUnder17_99 ||
    similarFullTimePlacementByIndigenousProvider) && !(detention || treatment)

def inspectionStart (useStart : Nat) (lastInspection : Option Nat) : Nat :=
  max useStart (lastInspection.getD useStart)

def tableDeadline (addCalendarMonths : Nat → Nat → Nat) (use : TableUse)
    (useStart : Nat) (lastInspection : Option Nat) : Nat :=
  addCalendarMonths (inspectionStart useStart lastInspection) (intervalMonths use)

-- s. 2 applies to Group F Division 1. Each pair supplies the statutory endpoints.
-- Earlier occupancies use fixed periods following July 1, 2017, regardless of inspection date.
-- Later occupancies switch to periods anchored to their first inspection under s. 2(2)(a).
def highHazardPeriod (addCalendarMonths : Nat → Nat → Nat)
    (sectionCommencement july1_2015 july1_2017 start : Nat) (periodIndex : Nat)
    (inspectionUnder2_2_a : Option Nat) : Option (Nat × Nat) :=
  if start < july1_2015 then
    match periodIndex with
    | 0 => some (sectionCommencement, july1_2017)
    | n+1 => some (addCalendarMonths july1_2017 (24*n), addCalendarMonths july1_2017 (24*(n+1)))
  else
    match periodIndex with
    | 0 => some (start, addCalendarMonths start 24)
    | n+1 => inspectionUnder2_2_a.map fun first =>
      (addCalendarMonths first (24*n), addCalendarMonths first (24*(n+1)))

-- s. 3. Call for each portion and each applicable use; unrelated portions have no duty under ss. 1–2.
def portionRequiresInspection (withinBoundaries portionHasTableUse portionIsHighHazard : Bool) : Bool :=
  withinBoundaries && (portionHasTableUse || portionIsHighHazard)

def commissionerRoute (manitobaCrownLand hydroLand : Prop) : Prop := manitobaCrownLand ∨ hydroLand
def commissionerInspector (commissioner commissionerAuthorizedInWriting : Prop) : Prop :=
  commissioner ∨ commissionerAuthorizedInWriting

-- s. 4.1 is a necessary qualification on delegation to a non-employee by a s. 23(1)(a)
-- local assistant. It does not purport to regulate delegation to employees.
def externalDelegationCriteria (localAssistant23_1_a nonEmployee completedCommissionerOfferedOrRecognizedInspectionProgram
    equivalentTrainingAndExperienceApproved : Prop) : Prop :=
  localAssistant23_1_a ∧ nonEmployee ∧ (completedCommissionerOfferedOrRecognizedInspectionProgram ∨ equivalentTrainingAndExperienceApproved)

-- s. 1(3) is inclusive. A legally established additional inclusion is subject
-- to the final exclusions just like each of the expressly listed categories.
def homeTypeUse (expresslyIncluded additionalLegalInclusion detention treatment : Bool) : Bool :=
  (expresslyIncluded || additionalLegalInclusion) && !(detention || treatment)

-- ss. 1(1), 2(1)–(3), 3. Apply each use's own statutory period to the portion.
-- Membership of each recorded inspection in that period is a calendar determination.
inductive InspectedUse where
  | table (use : TableUse)
  | industrialGroupFDivision1
  deriving DecidableEq
structure RequiredPeriod where
  use : InspectedUse
  portion : Nat
  inspectionInPeriod : Bool

def multiUseInspectionsMet (withinLocalBoundaries : Bool) (periods : List RequiredPeriod) : Bool :=
  !withinLocalBoundaries || periods.all (fun p => p.inspectionInPeriod)

-- Distinguish the first period (commencement through July 1, 2017 inclusive)
-- from subsequent periods after that date. For the later cohort the intervals
-- follow the start or the first inspection under s. 2(2)(a).
def inspectionInHighHazardPeriod (legacyFirst : Bool) (startBoundary endBoundary visit : Nat) : Bool :=
  (if legacyFirst then decide (startBoundary ≤ visit) else decide (startBoundary < visit)) &&
  decide (visit ≤ endBoundary)

-- s. 4. Land ownership selects a required inspector, not an exemption from inspection.
def commissionerInspectionMet (crownOwned hydroOwned inspectedByCommissioner
    inspectedByPersonAuthorizedInWriting : Prop) : Prop :=
  commissionerRoute crownOwned hydroOwned →
    commissionerInspector inspectedByCommissioner inspectedByPersonAuthorizedInWriting

-- s. 5 names the prior regulation repealed by this regulation.
def repeals (number year : Nat) : Bool := number == 73 && year == 2007

-- Boundary cases for the source predicates.
example : intervalMonths .hospital = 12 ∧ intervalMonths .hotelOrMotel = 36 := by decide
example : inspectionStart 10 (some 8) = 10 ∧ inspectionStart 8 (some 10) = 10 := by decide

end Manitoba.mb_208_2014
