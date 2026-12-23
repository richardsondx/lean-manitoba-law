/- mb-4-2021 · Manitoba Laws bilingual consolidation. See README.md for statutory scope, language differences and external inputs. -/
namespace Manitoba.mb_4_2021

-- Fractional square metres, numerator / (denominatorMinusOne + 1).
structure FloorArea where
  numerator : Nat
  denominatorMinusOne : Nat

def exceeds600 (area : FloorArea) : Prop := 600 * (area.denominatorMinusOne + 1) < area.numerator
instance (a : FloorArea) : Decidable (exceeds600 a) := inferInstanceAs (Decidable (_ < _))

def designated (postDisaster : Bool) (floorAreaM2 : FloorArea) (storeys : Nat)
    (groupA groupBExceptB4 groupF1 : Bool) : Prop :=
  postDisaster ∨ exceeds600 floorAreaM2 ∨ 3 < storeys ∨ groupA ∨ groupBExceptB4 ∨ groupF1

structure Assignment where
  assignedInspectionAndPermits : Bool
  completedDirectorOfferedOrRecognizedProgram : Bool
  directorConsidersTrainingAndExperienceAppropriate : Bool

-- Qualifications and assignment must coincide for a person. Eligibility is discretionary.
def qualifyingAssignment (a : Assignment) : Bool :=
  a.assignedInspectionAndPermits &&
    (a.completedDirectorOfferedOrRecognizedProgram || a.directorConsidersTrainingAndExperienceAppropriate)

def municipalExemptionCriteria (designatedBuilding : Prop) (assignments : List Assignment) : Prop :=
  designatedBuilding ∧ ∃ a ∈ assignments, qualifyingAssignment a = true

inductive MajorOccupancy where | groupA | groupB4 | otherGroupB | groupF1 | other
  deriving DecidableEq

-- ss. 1–2. Code findings relate to the most recent Manitoba Building Code under B93.
def designatedOccupancy : MajorOccupancy → Bool
  | .groupA | .otherGroupB | .groupF1 => true
  | _ => false

def designatedBuilding (postDisaster : Bool) (area : FloorArea) (storeys : Nat)
    (occupancies : List MajorOccupancy) : Bool :=
  postDisaster || decide (exceeds600 area) || decide (3 < storeys) || occupancies.any designatedOccupancy

-- s. 3. A grant under s. 5(2) of the Act is a separate fact from meeting eligibility criteria.
def exemptUnderGrant (eligible : Prop) (municipalGrantUnder5_2 : Prop) : Prop :=
  eligible ∧ municipalGrantUnder5_2

-- s. 4. Identity of the regulation expressly repealed.
def repeals (number year : Nat) : Bool := number == 48 && year == 2010

-- Boundary cases for the source predicates.
example : designatedBuilding false ⟨600,0⟩ 3 [.groupB4] = false := rfl
example : designatedBuilding false ⟨6001,9⟩ 3 [.other] = true := rfl

end Manitoba.mb_4_2021
