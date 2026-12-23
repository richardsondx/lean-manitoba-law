/- The Age of Majority Act, C.C.S.M. c. A7, s. 1.
   Age is supplied as completed years. Section 2 separately limits application
   to rules within the Manitoba legislature's jurisdiction. -/
namespace Manitoba.PairA7

def majority (completedYears : Nat) : Prop := 18 ≤ completedYears
def minor (completedYears : Nat) : Prop := completedYears < 18

example : ¬ majority 17 := by simp [majority]
example : majority 18 := by simp [majority]
example : minor 17 ∧ ¬ minor 18 := by simp [minor]

end Manitoba.PairA7
