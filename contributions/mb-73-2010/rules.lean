/- mb-73-2010 · Manitoba Laws bilingual consolidation. See README.md for statutory scope, language differences and external inputs. -/
namespace Manitoba.mb_73_2010

def depositRateBasisPoints : Nat := 50

inductive OrderBasis where
  | s154_1_para5_a | s154_1_1_para1 | s154_1_2_para1 | other
  deriving DecidableEq
def compensationOrder (basis : OrderBasis) : Bool := basis != .other

inductive OtherInterestBasis where
  | s154_1_para5_c | s154_1_1_para2_b | s154_1_2_para2_b | unlisted
  deriving DecidableEq

-- Each entry identifies a basis on which interest is payable on this particular amount.
def interestEligible (basis : OrderBasis) (lateFeeUnder69_4 costsAwarded : Bool)
    (otherInterest : List OtherInterestBasis) : Prop :=
  compensationOrder basis = true ∧ lateFeeUnder69_4 = false ∧ costsAwarded = false ∧ .unlisted ∉ otherInterest

-- s. 3(2). The director chooses the available date most appropriate in the circumstances.
inductive StartEvent where
  | breachOrContravention | lossOrExpense | tenancyTermination | claimApplication
inductive Phase where | prejudgment | postjudgment

structure InterestTerms (Rate : Type) where
  principalCents : Nat
  rateBasisPoints : Rate
  startDay : Nat
  endDay : Option Nat
  deriving DecidableEq

def interestTerms {Rate : Type} (phase : Phase) (eventDate : StartEvent → Option Nat) (selected : StartEvent)
    (awardCents owingCents orderDay : Nat) (preRate postRate : Rate) : Option (InterestTerms Rate) :=
  match phase with
  | .prejudgment => do
    let startDay ← eventDate selected
    if startDay ≤ orderDay then return ⟨awardCents, preRate, startDay, some orderDay⟩ else none
  | .postjudgment => some ⟨owingCents, postRate, orderDay, none⟩

-- Separate the director's discretion from amount eligibility.
def interestAwarded (directorRequires : Prop) (eligible : Prop) : Prop :=
  directorRequires ∧ eligible

-- s. 2. A landlord owes the statutory deposit rate to the tenant on a deposit.
def annualDepositRate (landlordToTenantOnDeposit : Bool) : Option Nat :=
  if landlordToTenantOnDeposit then some depositRateBasisPoints else none

-- ss. 3–4. Terms are available only for a director-required payment on an eligible component.
def awardedTerms {Rate : Type} (basis : OrderBasis) (lateFee costs : Bool)
    (otherInterest : List OtherInterestBasis) (directorRequires : Bool) (phase : Phase)
    (eventDate : StartEvent → Option Nat) (directorSelected : StartEvent)
    (awardCents owingCents orderDay : Nat) (preRate postRate : Rate) : Option (InterestTerms Rate) :=
  if directorRequires && compensationOrder basis && !lateFee && !costs && !(otherInterest.contains .unlisted)
  then interestTerms phase eventDate directorSelected awardCents owingCents orderDay preRate postRate
  else none

-- ss. 5–6. Valid civil dates in YYYYMMDD order.
def inForce (date : Nat) : Bool := decide (20100630 ≤ date)
def priorRegulationRepealed (number year date : Nat) : Bool :=
  number == 148 && year == 1993 && inForce date

-- Boundary cases for the source predicates.
example : depositRateBasisPoints = 50 := rfl
example : ¬ interestEligible .s154_1_para5_a true false [] := by simp [interestEligible]

end Manitoba.mb_73_2010
