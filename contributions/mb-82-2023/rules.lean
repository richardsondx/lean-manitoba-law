/- Manitoba Fire Code, M.R. 82/2023. Provincial amendments. See scope notes.
   https://web2.gov.mb.ca/laws/regs/current/082-2023.php
   Read README.md for scope, units, external inputs and unresolved questions. -/
namespace Manitoba.mb_82_2023

-- ss. 1–2 and 4. Edition selection under this regulation with its Schedule applied.
-- Includes amendments from time to time, distinct from a replacement edition.
def adopted (edition : Nat) (replacement : Prop) : Prop :=
  edition = 2020 ∧ ¬ replacement

-- Dates are valid YYYYMMDD values. This is a commencement check, not a version history.
abbrev commenced (date : Nat) : Prop := 20240101 ≤ date

inductive Language where
  | english | french
  deriving DecidableEq

-- s. 3. Repeal by this instrument alone, on commencement.
abbrev repealedByThisRegulation (date number year : Nat) : Prop :=
  commenced date ∧ number = 155 ∧ year = 2011


-- Sch. 1(2)(b), Div. A 1.4.1.2. Building or part in use. Caregiver space is optional.
abbrev homeTypeCareEn (singleHousekeepingUnit careForResidents : Prop) : Prop :=
  singleHousekeepingUnit ∧ careForResidents
abbrev homeTypeCareFr (maisonUnifamiliale soinsOffertsAuxResidents : Prop) : Prop :=
  maisonUnifamiliale ∧ soinsOffertsAuxResidents

-- Sch. 1(2)(a), 1(3), Div. A 1.5.3.1.–3. Include listed aliases in each input.
inductive Reference where
  | nbc | csaC22_1 | nfc | other
inductive LocalCode where
  | building | manitobaElectrical | winnipegElectricalBylawOrReplacement | fire
  deriving DecidableEq

def latestProvincialReference (winnipeg : Bool) : Reference → Option LocalCode
  | .nbc => some .building
  | .csaC22_1 => some (if winnipeg then .winnipegElectricalBylawOrReplacement
                       else .manitobaElectrical)
  | .nfc => some .fire
  | .other => none

-- Sch. 2(3), Div. B 2.1.3.3.(4)–(5). The permission concerns smoke alarms only.
abbrev batterySmokePermission (homeType : Prop) : Prop := ¬ homeType
abbrev interconnectionDuty (homeType : Prop) (requiredAlarmsInUnit : Nat) : Prop :=
  homeType ∧ 1 < requiredAlarmsInUnit

-- Sch. 2(5), Div. B 2.1.3.8.(1),(5). Same building or part.
abbrev coSentenceOne (inspectionUnderSectionOne exposureRisk equipmentPresent
    installedUnderCurrentCode installedBeforeCommencement : Prop) : Prop :=
  inspectionUnderSectionOne ∧ exposureRisk →
    equipmentPresent ∧ (installedUnderCurrentCode ∨ installedBeforeCommencement)

-- Sch. 2(9), Div. B 2.8.3.2.(1)(a)–(b). Counts are total evacuation drills
-- for a school attended by children. Supply the minimum over the relevant months.
abbrev monthlyDrillDuty (dayCareCentre groupBMajor homeType : Prop) : Prop :=
  dayCareCentre ∨ groupBMajor ∨ homeType
abbrev schoolDrills (annualTotal minimumMonthly : Nat) (principalFindsPracticable : Prop) : Prop :=
  10 ≤ annualTotal ∧ (principalFindsPracticable → 1 ≤ minimumMonthly)

-- Sch. 2(10), Div. B 2.16.1.1.(1)–(2). Eligibility inputs already incorporate
-- the specified licences, placements, approvals and code classifications.
structure Building where
  existingHomeTypeBuiltBeforeCommencement : Bool
  homeTypeExemptUnderMBC_9_10_2_2_4_1 : Bool
  existingClassifiableByCurrentUse : Bool
  licensedFosterHome : Bool
  indigenousProviderEquivalentFosterPlacement : Bool
  licensedOrApprovedHostFamilyHome : Bool

abbrev retrofitScope (b : Building) : Prop :=
  (b.existingHomeTypeBuiltBeforeCommencement ∨ b.homeTypeExemptUnderMBC_9_10_2_2_4_1 ∨
   b.existingClassifiableByCurrentUse) ∧
  ¬ b.licensedFosterHome ∧ ¬ b.indigenousProviderEquivalentFosterPlacement ∧
  ¬ b.licensedOrApprovedHostFamilyHome

-- Div. B 2.16.1.1.(3), 2.16.2.1.(2). Valid completion date for covered work.
abbrev timelyRetrofit (completionDate : Nat) : Prop := completionDate < 20281231

-- Div. B 2.16.1.3. and 2.16.1.5. In-scope buildings. Residents here and below receive care.
abbrev signageDuty (residents : Nat) : Prop := 4 < residents
abbrev flameSpreadRule (sprinklered : Prop) (maxEgressWallOrCeilingRating : Nat) : Prop :=
  ¬ sprinklered → maxEgressWallOrCeilingRating ≤ 150

-- Div. B 2.16.1.6.(3)–(4). The assessor must act for or under the direction
-- of the licensing authority, director or Indigenous service provider as applicable.
abbrev sprinklerException (residents : Nat) (deemedUnnecessary riskAssessmentDone
    assessorTrainingAccepted actingForCorrectBody : Prop) : Prop :=
  residents ≤ 4 ∧ deemedUnnecessary ∧ riskAssessmentDone ∧
  assessorTrainingAccepted ∧ actingForCorrectBody

-- Div. B 2.16.1.6.(1)–(2), 2.16.1.8.(1)–(2), 2.16.2.2. Apply to the relevant
-- required system separately. An existing system requires authority acceptance for deeming.
abbrev systemConforms (buildingCodeConformance existing accepted : Prop) : Prop :=
  buildingCodeConformance ∨ (existing ∧ accepted)

-- Div. B 2.16.1.7.–8.
abbrev monitoredWaterflowDuty (sprinklered fireAlarmInstalled : Prop) : Prop :=
  sprinklered ∧ ¬ fireAlarmInstalled
abbrev fireAlarmDuty (residents : Nat) : Prop := 10 < residents

-- Div. B 2.16.2.1. Distinct scope from home-type care, including designated parts.
abbrev hospitalOrCareHomeScope (designatedHospital47_93 designatedPersonalCare108_2000 : Prop) :
    Prop := designatedHospital47_93 ∨ designatedPersonalCare108_2000

-- Sch. 2(12), Div. B 6.3.1.5. Inspection, testing, alteration or maintenance of
-- fire alarms, voice communication systems or components. Supervision must be on site.
abbrev qualifiedPersonnel (completedCFAAProgram completedOtherAcceptedCourse
    supervisedOnSiteByPersonWhoCompletedClauseAOrB : Prop) : Prop :=
  completedCFAAProgram ∨ completedOtherAcceptedCourse ∨ supervisedOnSiteByPersonWhoCompletedClauseAOrB


-- ss. 1–2. Apply amendments to the same edition up to the date in question.
abbrev applicableFireText (date edition : Nat) (replacement incorporatesAmendmentsToDate : Prop) :
    Prop := commenced date ∧ adopted edition replacement ∧ incorporatesAmendmentsToDate

-- Sch. 1(2)(a).

-- Div. A 1.4.1.2. Professional status is determined under The Architects Act
-- and s. 1 of The Engineering and Geoscientific Professions Act respectively.
inductive Profession where | architect | professionalEngineer
abbrev recognized (p : Profession) (entitledUnderArchitectsAct engineerUnderSectionOne : Prop) : Prop :=
  match p with
  | .architect => entitledUnderArchitectsAct
  | .professionalEngineer => engineerUnderSectionOne

abbrev serviceAgency (personOrOrganization servicesPortableExtinguishers : Prop) : Prop :=
  personOrOrganization ∧ servicesPortableExtinguishers

-- Sch. 2(2), Div. B Table 1.3.1.2. Only the added references.
inductive ExtinguisherStandard where | agency | personnel
def newReference : ExtinguisherStandard → String × String
  | .agency => ("CAN/ULC-S532-07-R2019", "6.2.1.2.(1)")
  | .personnel => ("NFPA 10-2013", "6.2.1.2.(2)")

-- Sch. 2(3), Div. B 2.1.3.3.(5). One activation must sound every alarm in the unit.
abbrev interconnected (homeType : Prop) (count : Nat) (anyTriggersAll : Prop) : Prop :=
  interconnectionDuty homeType count → anyTriggersAll

-- Sch. 2(4), Div. B 2.1.3.7.(2)–(3). Service personnel under 2.1.3.5.
abbrev suppressionTraining (manufacturerOrSupplier applicableStandard
    completedCommissionerAcceptedAlternative maintainsDocumentation
    authorityRequests suppliesToAuthority : Prop) : Prop :=
  ((manufacturerOrSupplier ∧ applicableStandard) ∨ completedCommissionerAcceptedAlternative) ∧
  maintainsDocumentation ∧ (authorityRequests → suppliesToAuthority)

-- Sch. 2(5), Div. B 2.1.3.8.(2)–(4). "Acceptable" means acceptable to the
-- authority having jurisdiction per Sch. 1(2)(a). Sentence (4) applies to all installations.
abbrev coInstallation (requiredBySentenceOne meetsBuildingCode acceptedByAuthority : Prop) : Prop :=
  (requiredBySentenceOne → meetsBuildingCode) ∧ acceptedByAuthority
abbrev coBatteryPermission (coAlarm requiredByArticle : Prop) : Prop :=
  coAlarm ∧ requiredByArticle

-- Sch. 2(6)–(7), Div. B 2.6.1.6.(4), 2.6.4.1. Apply per system and record.
abbrev heatingInspection (oneOrTwoFamily fuelFired annuallyInspected
    inspectorAccepted verifiesSentenceOne : Prop) : Prop :=
  ¬ oneOrTwoFamily ∧ fuelFired → annuallyInspected ∧ inspectorAccepted ∧ verifiesSentenceOne
abbrev recordRetention (oneOrTwoFamily requiredUnderSectionTwoSix
    written retainedUnderDivisionC_2_2_1_2 : Prop) : Prop :=
  ¬ oneOrTwoFamily ∧ requiredUnderSectionTwoSix → written ∧ retainedUnderDivisionC_2_2_1_2

-- Sch. 2(8)–(9), Div. B 2.8.2.14.(5), 2.8.3.2.(1)(a).
abbrev noticePerFloor (homeType permanent atStairway requestsImmediateFireDepartmentNotice
    includesDepartmentPhone : Prop) : Prop :=
  homeType → permanent ∧ atStairway ∧ requestsImmediateFireDepartmentNotice ∧ includesDepartmentPhone
abbrev drillsPerMonth (dayCare groupB homeType : Prop) (drills : Nat) : Prop :=
  monthlyDrillDuty dayCare groupB homeType → 1 ≤ drills

-- Sch. 2(10), Div. B 2.16.1.2 and Table 2.16.1.2.

-- Dimensions in mm, unobstructed opening areas in mm². One window must
-- satisfy all conditions. Do not combine features from different windows.
structure Sill where
  heightAboveFloor : Nat
  stairsAndLanding : Bool
  landingBelowSill : Nat

abbrev sillRule (s : Sill) : Prop :=
  900 < s.heightAboveFloor → s.stairsAndLanding ∧ s.landingBelowSill < 900

structure BedroomWindow where
  permanentlyMarkedEmergencyExit : Bool
  opensFromInsideWithoutKeysToolsSpecialKnowledgeOrRemoval : Bool
  staysOpenWithoutSupport : Bool
  openingArea : Nat
  smallestDimension : Nat
  sill : Sill

abbrev bedroomWindowRule (w : BedroomWindow) : Prop :=
  w.permanentlyMarkedEmergencyExit ∧ w.opensFromInsideWithoutKeysToolsSpecialKnowledgeOrRemoval ∧
  w.staysOpenWithoutSupport ∧ 350000 ≤ w.openingArea ∧ 380 ≤ w.smallestDimension ∧ sillRule w.sill

structure Bedroom where
  balconyViaFullLengthDoor : Bool
  windows : List BedroomWindow

def bedroomRoute (r : Bedroom) : Bool :=
  r.balconyViaFullLengthDoor || r.windows.any (fun w => decide (bedroomWindowRule w))

structure BasementWindow where
  readilyAccessibleAndVisible : Bool
  noPartBelowGrade : Bool
  onlySillBelowGrade : Bool
  depthBelowGrade : Nat
  windowWell : Bool
  clearance : Nat
  sashDoesNotRestrictEscape : Bool
  opensOnVerticalHinge : Bool
  openingArea : Nat
  smallestDimension : Nat
  sill : Sill

abbrev basementRule (w : BasementWindow) (occupantsCanExitSafelyUnaided : Prop) : Prop :=
  w.readilyAccessibleAndVisible ∧
  (w.noPartBelowGrade ∨ (w.onlySillBelowGrade ∧ w.depthBelowGrade ≤ 150 ∧
    w.windowWell ∧ 550 ≤ w.clearance ∧ w.sashDoesNotRestrictEscape)) ∧
  w.opensOnVerticalHinge ∧ 385000 ≤ w.openingArea ∧ 500 ≤ w.smallestDimension ∧
  sillRule w.sill ∧ occupantsCanExitSafelyUnaided

-- For every floor separately. A single exit is never enough on the first storey.
inductive Level where | first | second | higher | basement
  deriving DecidableEq
abbrev egress (remotelyPlacedMeans : Nat) (singleMeansAvailable tableException : Prop) : Prop :=
  2 ≤ remotelyPlacedMeans ∨ (singleMeansAvailable ∧ tableException)

abbrev fireEscapeRoute (servedByEscape fullDoor fullDoorImpractical casement : Prop)
    (height width : Nat) (sill : Sill) : Prop :=
  servedByEscape ∧ (fullDoor ∨ (fullDoorImpractical ∧ casement ∧
    1100 ≤ height ∧ 550 ≤ width ∧ sillRule sill))

abbrev fireSingleExit (level : Level) (serviceLaundryStorageOnly qualifyingFireEscape
    bedroomRowApplicable : Prop) (rooms : List Bedroom) (sprinklered : Prop) (residents : Nat)
    (qualifyingBasement : Prop) : Prop :=
  level ≠ .first ∧ (serviceLaundryStorageOnly ∨
    (level = .basement ∧ qualifyingBasement) ∨
    (level ≠ .basement ∧ (qualifyingFireEscape ∨
      (bedroomRowApplicable ∧
        ((level = .second ∧ rooms.all Bedroom.balconyViaFullLengthDoor) ∨
         ((sprinklered ∨ residents ≤ 4) ∧ rooms.all bedroomRoute))))))

-- Div. B 2.16.1.2–5. Timing for Articles 6–8 does not defer these requirements.
abbrev generalRetrofit (b : Building) (residents : Nat) (allFloorsMeetEgress
    signagePerBuildingCode emergencyLightingPerBuildingCode sprinklered : Prop)
    (spread : Nat) : Prop :=
  retrofitScope b → allFloorsMeetEgress ∧ (signageDuty residents → signagePerBuildingCode) ∧
    emergencyLightingPerBuildingCode ∧ flameSpreadRule sprinklered spread

-- Div. B 2.16.1.6.(4). The assessor must act for or under the applicable authority.
inductive Authorization where | socialServices | childAndFamily | indigenousProvider
inductive Principal where | licensingAuthority | director | indigenousProvider
  deriving DecidableEq
def assessmentPrincipal : Authorization → Principal
  | .socialServices => .licensingAuthority
  | .childAndFamily => .director
  | .indigenousProvider => .indigenousProvider

-- Div. B 2.16.1.8.(2). Preserve the difference on the existing-system qualification.
abbrev alarmRule (lang : Language) (meetsCode existing accepted : Prop) : Prop :=
  meetsCode ∨ (accepted ∧ (lang = .french ∨ existing))

-- Div. B 2.16.1.1.(3), 2.16.1.6–8. Supply the sprinkler exception and system
-- determinations from the respective rules for this building, as of completion.
abbrev timedRetrofit (b : Building) (residents day : Nat) (exceptionApplies sprinklered
    sprinklerSystemConforms alarmInstalled alarmConforms monitoredFlowPerBuildingCode : Prop) : Prop :=
  retrofitScope b → timelyRetrofit day ∧
    (exceptionApplies ∨ (sprinklered ∧ sprinklerSystemConforms)) ∧
    (monitoredWaterflowDuty sprinklered alarmInstalled → monitoredFlowPerBuildingCode) ∧
    (fireAlarmDuty residents → alarmInstalled ∧ alarmConforms)

-- Div. B 2.16.2.1–2. Hospitals and personal care homes have no four-resident exception.
abbrev institutionalRetrofit (hospital personalCareHome : Prop) (day : Nat)
    (installed meetsBuildingCode existing accepted : Prop) : Prop :=
  hospitalOrCareHomeScope hospital personalCareHome →
    timelyRetrofit day ∧ installed ∧ systemConforms meetsBuildingCode existing accepted

-- Sch. 2(11), Div. B 6.2.1.2. Applies to service, recharge, repair and overhaul.
abbrev agencyCertification (forFee commercialGain certifiedS532BySCCAccreditedTestingAgency
    highPressureHydrostaticTesting certifiedByTransportCanadaDGDirectorate : Prop) : Prop :=
  forFee ∨ commercialGain → certifiedS532BySCCAccreditedTestingAgency ∧
    (highPressureHydrostaticTesting → certifiedByTransportCanadaDGDirectorate)

abbrev extinguisherPersonnel (trainedNFPA10 certifiedNFPA10 byAgencyOrManufacturer
    completedCommissionerAcceptedAlternative : Prop) : Prop :=
  trainedNFPA10 ∧ certifiedNFPA10 ∧ (byAgencyOrManufacturer ∨ completedCommissionerAcceptedAlternative)

-- Sch. 2(12), Div. B 6.3.1.5.(1)(c). The supervisor must meet (a) or (b).
abbrev supervisionRoute (lang : Language) (onSite immediate supervisorA supervisorB : Prop) : Prop :=
  (supervisorA ∨ supervisorB) ∧ (if lang = .english then onSite else immediate)

-- Sch. 3(2), Div. C 2.2.1.3–4. Regulated activity, process, product, device,
-- structure or part. The submission duty is conditional on the authority's demand.
abbrev plansRule (regulated authorityRequires ownerOrAgentSubmits
    skilledArchitectPreparedSignedSealed skilledEngineerPreparedSignedSealed : Prop) : Prop :=
  regulated ∧ authorityRequires → ownerOrAgentSubmits ∧
    (skilledArchitectPreparedSignedSealed ∨ skilledEngineerPreparedSignedSealed)

abbrev designerAssurance (preparedPlansUnderArticle inspectedCompletedWork
    writtenConformityAssuranceToAuthority : Prop) : Prop :=
  preparedPlansUnderArticle → inspectedCompletedWork ∧ writtenConformityAssuranceToAuthority

-- Sch. 2(7)–(8). The written-record requirement is explicit in English.
-- French refers to retained dossiers. External article 2.2.1.2 can impose
-- additional format requirements in either language.
abbrev recordsReading (lang : Language) (oneOrTwoFamily required written
    dossier retainedPerDivisionC : Prop) : Prop :=
  recordRetention oneOrTwoFamily required
    (if lang = .english then written else dossier) retainedPerDivisionC

abbrev noticeReading (lang : Language) (homeType permanentlyMounted displayedPermanently
    atStairway nearStairway immediateNotification departmentPhone : Prop) : Prop :=
  noticePerFloor homeType (if lang = .english then permanentlyMounted else displayedPermanently)
    (if lang = .english then atStairway else nearStairway) immediateNotification departmentPhone

-- Sch. 2(10), Div. B 2.16.1.6.(3)–(4). Require the assessed building's own
-- authorization route, not merely an actor belonging to any of the three categories.
abbrev assessedException (residents : Nat) (authorityDeemedUnnecessary assessmentDone
    completedApprovedTraining : Prop) (authorization : Authorization) (actsFor : Principal) : Prop :=
  sprinklerException residents authorityDeemedUnnecessary assessmentDone
    completedApprovedTraining (actsFor = assessmentPrincipal authorization)


-- NFC 2020 Division B 2.8.3.2., with Sch. 2(9).
-- Interval findings concern the same drill series. Month counts are calendar
-- months, and the school counts concern each school year and month.
def drillFrequencyDuty (laboratory dayCare groupB homeType school children
    nbcHighBuildingScope withinThreeMonths withinTwelveMonths withinTwoMonths
    eachMonth principalFindsPracticable eachSchoolMonth : Prop)
    (schoolYearTotal : Nat) : Prop :=
  (laboratory → withinThreeMonths) ∧
  (¬ laboratory →
    ((dayCare ∨ groupB ∨ homeType → eachMonth) ∧
     (school ∧ children → 10 ≤ schoolYearTotal ∧
       (principalFindsPracticable → eachSchoolMonth)) ∧
     (nbcHighBuildingScope → withinTwoMonths) ∧
     (¬ (dayCare ∨ groupB ∨ homeType ∨ (school ∧ children) ∨ nbcHighBuildingScope) →
        withinTwelveMonths)))

-- Boundary cases for the source predicates.
example : adopted 2020 False := by simp [adopted]
example : ¬ adopted 2020 True := by simp [adopted]

end Manitoba.mb_82_2023
