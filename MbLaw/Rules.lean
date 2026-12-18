namespace MbLaw.Rules

structure Source where
  instrument : String
  context : String
  sectionId : String
  evidenceHash : String

structure Rule (Facts : Type) where
  source : Source
  applies : Facts → Prop
  exception : Facts → Prop
  outcome : Facts → Prop

def Rule.holds {Facts : Type} (r : Rule Facts) (x : Facts) : Prop :=
  r.applies x ∧ ¬ r.exception x → r.outcome x

def pilot : Source := ⟨"A7", "body", "1", "95f94b00335b115ce82b59a8c3dcfa373a8f35e26d64de9b0d0692c2c86fee0d"⟩
example : pilot.sectionId = "1" := rfl
end MbLaw.Rules
