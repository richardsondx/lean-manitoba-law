/- M.R. 121/2013, ss. 1–8 and Schedules A–C.
   Statutory classifications and legal findings are supplied as inputs.
   This model covers administrative consequences and prescribed forms. -/
namespace Manitoba.mb_121_2013

-- s. 1: Act denotes The Fortified Buildings Act.
-- s. 2: classification is determined under the statutory criteria.
def appliesToBuilding (statutoryClassification : Prop) : Prop := statutoryClassification

-- s. 3: each expense must be incurred in connection with the closure.
inductive Expense
  | documentedOutOfPocket | personnelAtGovernmentRates | paidTravel | closureProceedingLegalCosts
  | other
  deriving DecidableEq

-- Categories encode documented out-of-pocket expenses, government-rate staff
-- time leading to closure, government-paid travel, and legal costs of
-- necessary closure proceedings. The director may require payment by the owner.
def collectible (closureOrder ownerOfBuilding qualifyingExpense : Prop) : Prop :=
  closureOrder ∧ ownerOfBuilding ∧ qualifyingExpense

def paymentRequired (eligible directorRequiresPayment : Prop) : Prop :=
  eligible ∧ directorRequiresPayment

-- s. 4: the statutory exception requires a qualifying category and the applicable
-- conditions. Classification of the underlying item is an external legal input.
-- Category one denotes s. 4(1)(a), with condition one including the
-- s. 4(2) qualification. Category two denotes s. 4(1)(b), with its proviso.
def exceptionApplies (categoryOne categoryTwo conditionOne conditionTwo : Prop) : Prop :=
  (categoryOne ∧ conditionOne) ∨ (categoryTwo ∧ conditionTwo)

-- ss. 5–7 prescribe forms for three distinct documents.
inductive Form
  | removal | closure | notice
  deriving DecidableEq

def prescribedForm : Form → String
  | .removal => "A"
  | .closure => "B"
  | .notice => "C"

-- s. 8 ties commencement to the date on which the amending Act comes into force.
def inForce (amendingActInForce : Prop) : Prop := amendingActInForce

-- s. 3(a)–(d). Apply to expenses of the director for this closure. The
-- French attorney-fee limb speaks of fees paid, and its proceedings limb
-- speaks of proceedings brought for the order. English speaks of incurred
-- fees/costs and proceedings required to obtain it. Keep each assessment.
inductive Language where | english | french deriving DecidableEq
structure ClosureExpense where
  kind : Expense
  connectedToClosingThisBuilding : Bool
  documentedDirectorOutlay : Bool := false
  documentedExpenseIncurredByDirector : Bool := false
  staffTimeLeadingToClosureAtApplicableGovernmentRate : Bool := false
  remunerationPaidForClosureRelatedWorkAtApplicableRate : Bool := false
  governmentPaidStaffMileageOrTravelForWorkLeadingToClosure : Bool := false
  governmentPaidStaffMileageOrTravelForClosureRelatedWork : Bool := false
  directorIncurredFeeOrCostOfNecessaryProceeding : Bool := false
  directorPaidLegalFeeOrIncurredCostOfProceedingForOrder : Bool := false

def qualifiesExpense (lang : Language) (x : ClosureExpense) : Bool :=
  x.connectedToClosingThisBuilding &&
    match x.kind with
    | .documentedOutOfPocket => if lang = .english then x.documentedDirectorOutlay
        else x.documentedExpenseIncurredByDirector
    | .personnelAtGovernmentRates => if lang = .english then x.staffTimeLeadingToClosureAtApplicableGovernmentRate
        else x.remunerationPaidForClosureRelatedWorkAtApplicableRate
    | .paidTravel => if lang = .english then x.governmentPaidStaffMileageOrTravelForWorkLeadingToClosure
        else x.governmentPaidStaffMileageOrTravelForClosureRelatedWork
    | .closureProceedingLegalCosts => if lang = .english then x.directorIncurredFeeOrCostOfNecessaryProceeding
        else x.directorPaidLegalFeeOrIncurredCostOfProceedingForOrder
    | .other => false

-- Assess the eight s. 2 criteria individually under clause 1(2)(e) of the parent Act.
-- The tests defining the physical classifications are external legal findings.
def classifiedUnderRegulation (meetsCriterion : Fin 8 → Bool) : Prop :=
  ∃ index, meetsCriterion index = true

-- Model the legal notices printed on the forms separately from the enabling Act.
-- A reports an appeal window measured from service of A, not from its issuance.
def removalAppealNotice (daysAfterService : Nat) (filedWithRegistrar : Bool) : Bool :=
  filedWithRegistrar && decide (daysAfterService ≤ 14)
def maximumClosureStatedInA (days : Nat) : Bool := decide (days ≤ 90)
def removalNoticeComplete (addressee buildingAndLocation specifiedItems
    deadline publicSafetyDesignation requiredRecitalsAndSignature : Prop) : Prop :=
  addressee ∧ buildingAndLocation ∧ specifiedItems ∧ deadline ∧
    publicSafetyDesignation ∧ requiredRecitalsAndSignature

-- Form B distinguishes the persons ordered to vacate in the two columns.
-- Both versions prohibit entry during the order, with differing subject wording.
def closureVacateEn (personInBuilding : Prop) : Prop := personInBuilding
def closureVacateFr (occupant : Prop) : Prop := occupant

-- B identifies the earlier order, its deadline and outstanding noncompliance.
-- Early removal alone does not terminate the order. B states it cannot be appealed.
def closureEndedEarly (removedBeforeEnd orderTerminated : Bool) : Bool :=
  removedBeforeEnd && orderTerminated
def closureNoticeComplete (buildingAndLocation earlierOrderDate removalDeadline
    missedDeadline closureEndDate requiredRecitalsAndSignature : Prop) : Prop :=
  buildingAndLocation ∧ earlierOrderDate ∧ removalDeadline ∧ missedDeadline ∧
    closureEndDate ∧ requiredRecitalsAndSignature

-- The maximum fine and imprisonment printed on B relate to each of its two
-- offence notices. This is a cap, independent of a court's sentencing decision.
def printedPenaltyWithinCaps (fineDollars imprisonmentMonths : Nat) : Bool :=
  decide (fineDollars ≤ 5000 ∧ imprisonmentMonths ≤ 3)

inductive AttachedOrder where | removal | closure deriving DecidableEq
-- C requires the identified order to be attached; English and French use separate forms.
def matchingLandNotice (listed attached : AttachedOrder)
    (district address legalDescription registrationByDirector signedAndDated : Bool) : Bool :=
  listed == attached && district && address && legalDescription && registrationByDirector && signedAndDated
def noticeBindsOwner (owner orderInForce : Bool) : Bool := owner && orderInForce


-- Section 4. Inputs are findings under the two statutory clauses. The
-- qualification in subsection (2) applies to clause (1)(a) only.
def permittedUnder4 (clauseA clauseB subsection2Exclusion clauseBVisibility : Prop) : Prop :=
  (clauseA ∧ ¬ subsection2Exclusion) ∨ (clauseB ∧ clauseBVisibility)

def permittedCheck (a b excluded visible : Bool) : Bool :=
  (a && !excluded) || (b && visible)

-- Boundary cases for the source predicates.
example : permittedCheck false false false true = false := rfl
example : permittedCheck true false false false = true := rfl

end Manitoba.mb_121_2013
