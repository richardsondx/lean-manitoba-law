/- Manitoba Building Code, M.R. 78/2023. Provincial amendments. See scope notes.
   https://web2.gov.mb.ca/laws/regs/current/078-2023.php
   Units and external inputs are stated alongside predicates.
   National provisions and authority findings are supplied separately.
   English and French alternatives are retained where their wording differs. -/
namespace Manitoba.mb_78_2023

-- ss. 1–2 and 6. Edition selection under this regulation with its Schedule applied.
-- Subject to The Buildings Act. No superseding statutory authority is assumed.
def adopts2020 (edition : Nat) (replacement : Prop) : Prop :=
  edition = 2020 ∧ ¬ replacement

-- Dates are valid YYYYMMDD values. This is a commencement check, not a version history.
abbrev commenced (date : Nat) : Prop := 20240101 ≤ date

inductive Language where
  | english | french
  deriving DecidableEq

-- s. 5. Repeal by this instrument alone, on commencement.
abbrev repealedByThisRegulation (date number year : Nat) : Prop :=
  commenced date ∧ number = 31 ∧ year = 2011


-- s. 4. Consecutive day numbers, not YYYYMMDD. Applies only after commencement.
abbrev transitionalRepeal (today : Nat) (nextAdoption : Option Nat) : Prop :=
  match nextAdoption with
  | none => False
  | some day => day ≤ today + 1

-- Sch. 2(3)–(5), Div. B 2.2.1.13.(2), 2.2.5.1.(4), 2.2.7.5.(2).
abbrev horticultureException (today : Nat) (adoption : Option Nat)
    (unoccupied highHumidityHorticulture storesAgriculturalProducts : Prop) : Prop :=
  ¬ transitionalRepeal today adoption ∧
  unoccupied ∧ highHumidityHorticulture ∧ storesAgriculturalProducts

abbrev emergencyLightingException (today : Nat) (adoption : Option Nat)
    (farmUsedForPoultryOrEggProduction areaIntendedForThatProduction : Prop) : Prop :=
  ¬ transitionalRepeal today adoption ∧
  farmUsedForPoultryOrEggProduction ∧ areaIntendedForThatProduction

abbrev perimeterException (today : Nat) (adoption : Option Nat)
    (containsMajorG2OrG3 perimeterExits : Prop) (maxGapAlongPerimeterMm : Nat) : Prop :=
  ¬ transitionalRepeal today adoption ∧ containsMajorG2OrG3 ∧
  perimeterExits ∧ maxGapAlongPerimeterMm ≤ 60000

-- Sch. 1(5), Div. A 1.3.5.1. Existing buildings only.
abbrev existingPartCovered (altered repaired : Prop) : Prop := altered ∨ repaired
abbrev otherPartUpgrade (unalteredAndUnrepaired authorityFindsLifeSafetyAffectedByAlteration
    authorityRequiresUpgrade : Prop) : Prop :=
  unalteredAndUnrepaired ∧ authorityFindsLifeSafetyAffectedByAlteration ∧ authorityRequiresUpgrade
abbrev noDecrease (altered repaired safetyDecreased performanceDecreased : Prop) : Prop :=
  existingPartCovered altered repaired → ¬ safetyDecreased ∧ ¬ performanceDecreased

-- Sch. 1(5), Div. A 1.3.6.1.(1)(c). The English text joins
-- flood-control and hydro-electric dams with "and", while French uses "ou".
-- Preserve both readings until the scope of the coordinated nouns is resolved.
abbrev damExclusionEn (floodControl hydroElectric : Prop) : Prop :=
  floodControl ∧ hydroElectric
abbrev damExclusionFr (floodControl hydroElectric : Prop) : Prop :=
  floodControl ∨ hydroElectric

-- Sch. 1(5), Div. A 1.3.6.1.(1)(d)–(e). 1 m² = 10,000 cm².
abbrev excludedSmallBuilding (areaCm2 : Nat) (authorityFindsNoHazard : Prop) : Prop :=
  areaCm2 ≤ 100000 ∧ authorityFindsNoHazard
abbrev excludedFarmBuilding (areaCm2 : Nat) (farmBuilding : Prop) : Prop :=
  farmBuilding ∧ areaCm2 ≤ 6000000

-- Sch. 2(6),(19), Div. B 3.2.4.1.(5) and 9.10.18.2.(5).
abbrev dwellingAlarmException (dwellings : Nat) (otherOccupancy : Prop) : Prop :=
  dwellings ≤ 4 ∧ ¬ otherOccupancy

-- Sch. 2(10),(12), Div. B 3.4.6.5.(1) and 3.8.2.2.(5).
abbrev handrails (stairwayOrRamp leftRail rightRail : Prop) : Prop :=
  stairwayOrRamp → leftRail ∧ rightRail
abbrev entranceRule (existingAlteration authorityFindsFullComplianceImpractical : Prop)
    (barrierFreePedestrianEntrances : Nat) : Prop :=
  existingAlteration ∧ authorityFindsFullComplianceImpractical → 1 ≤ barrierFreePedestrianEntrances

-- Sch. 2(18), Div. B 9.10.9.18.(3). For a garage serving only the dwelling
-- to which it is attached or in which it is built. Durations are minima across assemblies.
abbrev garageSeparation (otherOccupancies occupancyAbove : Prop)
    (verticalMinutes aboveMinutes : Nat) : Prop :=
  (otherOccupancies → 45 ≤ verticalMinutes) ∧ (occupancyAbove → 60 ≤ aboveMinutes)

-- Sch. 2(20), Div. B 9.10.19.A.1. Per storage garage within, part of or attached
-- to a dwelling. Interconnection covers all required alarms under 9.10.19.1.–2.
abbrev garageSensor (fixedTemperature hasCeiling onCeiling onJoistBottom
    permanentCircuit switchBetweenOvercurrentDeviceAndSensor soundsAllRequiredSmokeAlarms : Prop) : Prop :=
  fixedTemperature ∧ ((hasCeiling ∧ onCeiling) ∨ (¬ hasCeiling ∧ onJoistBottom)) ∧
  permanentCircuit ∧ ¬ switchBetweenOvercurrentDeviceAndSensor ∧ soundsAllRequiredSmokeAlarms

-- Sch. 3(2), Div. C Table 2.2.2.3. Group A3 arenas are separated from other A.
inductive Occupancy where
  | arenaA3 | otherA | groupB | groupC | groupD | groupE | f1 | f2 | f3 | groupG
inductive Designers where
  | both | either
  deriving DecidableEq

def requiredDesigners (useClass : Occupancy) (occupantLoad areaCm2 storeys : Nat) :
    Option Designers :=
  let large := decide (6000000 < areaCm2 ∨ 3 < storeys)
  match useClass with
  | .arenaA3 => some (if occupantLoad ≤ 1000 then .either else .both)
  | .otherA | .groupB => some .both
  | .groupC | .groupD | .groupE => if large then some .both else none
  | .f1 => some .either
  | .f2 | .f3 | .groupG => if large then some .either else none

abbrev signedBySkilledDesigners (requirement : Designers)
    (skilledArchitectPreparedSignedSealed skilledEngineerPreparedSignedSealed : Prop) : Prop :=
  match requirement with
  | .both => skilledArchitectPreparedSignedSealed ∧ skilledEngineerPreparedSignedSealed
  | .either => skilledArchitectPreparedSignedSealed ∨ skilledEngineerPreparedSignedSealed


-- s. 3. The Smoking and Vapour Products Control Act ss. 3, 3.1, 4, 4.1.
-- Only the specified separate-ventilation requirements become construction standards.
inductive Place where
  | tobacconist | vapourShop | designatedSmokingRoom | designatedECigaretteRoom
  | designatedCombinedRoom | other
  deriving DecidableEq
abbrev ventilationStandard (site : Place) (separateSystemRequiredByListedSection : Prop) : Prop :=
  site ≠ .other ∧ separateSystemRequiredByListedSection

-- Sch. 1(2)–(4), Div. A. Sentence 1.1.1.1.(3) ceases to operate.
inductive ApplicationChange where | repealed | replaced | qualified
  deriving DecidableEq
inductive ApplicationTarget where | sentence1_1_1_1_3 | article1_3_3_1 | clause1_3_3_5_1_b
def applicationChange : ApplicationTarget → ApplicationChange
  | .sentence1_1_1_1_3 => .repealed
  | .article1_3_3_1 => .replaced
  | .clause1_3_3_5_1_b => .qualified

abbrev partsOneSevenEight (describedByArticle1_1_1_1 withinExistingBuildingLimits
    excludedUnder1_3_6 : Prop) : Prop :=
  describedByArticle1_1_1_1 ∧ withinExistingBuildingLimits ∧ ¬ excludedUnder1_3_6

abbrev amendedUseClause (areaCm2 storeys : Nat) (usedAsSpecified : Prop) : Prop :=
  (6000000 < areaCm2 ∨ 3 < storeys) ∧ usedAsSpecified

-- Sch. 1(5), Div. A 1.3.5.2–5. Classify the affected work or part, not the
-- entire property. A building-only result makes no determination under other fire rules.
inductive Work where
  | demolitionAllOrPart | correctDeficiencyInRemainder | reconstructDamagedBuilding
  | correctUnsafeConditionInOrNear | affectedByMajorOccupancyChange
inductive Scope where | building | buildingAndFire
  deriving DecidableEq
def applicableToWork : Work → Scope
  | .reconstructDamagedBuilding | .correctUnsafeConditionInOrNear => .buildingAndFire
  | _ => .building

-- Sch. 1(5), Div. A 1.3.6.1.(1)(a)–(c). Distinguish loads from the supporting object.
abbrev infrastructureExclusion (publicWorksOnPublicWay utilityTowerPoleOrCommunicationTowerAerial
    loadFromLocationOnOrAttachmentToBuilding qualifyingDam relatedStructureOrEquipment
    specificallyMentioned : Prop) : Prop :=
  publicWorksOnPublicWay ∨
    (utilityTowerPoleOrCommunicationTowerAerial ∧ ¬ loadFromLocationOnOrAttachmentToBuilding) ∨
    qualifyingDam ∨ (relatedStructureOrEquipment ∧ ¬ specificallyMentioned)

-- Sch. 1(6). Definitions.

-- Div. A 1.4.1.2. Professional status is determined under The Architects Act
-- and s. 1 of The Engineering and Geoscientific Professions Act respectively.
inductive Profession where | architect | professionalEngineer
abbrev recognized (p : Profession) (entitledUnderArchitectsAct engineerUnderSectionOne : Prop) : Prop :=
  match p with
  | .architect => entitledUnderArchitectsAct
  | .professionalEngineer => engineerUnderSectionOne

abbrev addition (spaceAddedToExistingBuilding increasesBuildingArea : Prop) : Prop :=
  spaceAddedToExistingBuilding ∧ increasesBuildingArea
abbrev envelope (separatesHeatedFromUnheated contactsExteriorAir contactsGround : Prop) : Prop :=
  separatesHeatedFromUnheated ∨ contactsExteriorAir ∨ contactsGround
abbrev pedestrianEntrance (usedToAccessFacilityOrServices publicOrEmployee
    serviceOrLoadingDock : Prop) : Prop :=
  (usedToAccessFacilityOrServices ∨ publicOrEmployee) ∧ ¬ serviceOrLoadingDock
abbrev deemedNew (placedForAuthorizedPeriod periodEnded removedByDeadline : Prop) : Prop :=
  placedForAuthorizedPeriod ∧ periodEnded ∧ ¬ removedByDeadline

-- Sch. 1(6)–(7), Div. A 1.5.3.1–5. Normalize each listed title and abbreviation.
inductive Reference where | nbc | csaC22_1 | necb | nfc | npc | other
inductive LocalCode where
  | building | manitobaElectrical | winnipegElectricalBylawOrReplacement | energy | fire | plumbing
  deriving DecidableEq
def latestProvincialReference (winnipeg : Bool) : Reference → Option LocalCode
  | .nbc => some .building
  | .csaC22_1 => some (if winnipeg then .winnipegElectricalBylawOrReplacement
                       else .manitobaElectrical)
  | .necb => some .energy
  | .nfc => some .fire
  | .npc => some .plumbing
  | .other => none

-- Sch. 2(2), Div. B Table 1.3.1.2, and 2(16), 6.9.3.2.(2)(c).
inductive COStandard where | ul | ulc
def standardAndClause : COStandard → String × String
  | .ul => ("UL 2034-2017", "6.9.3.2.(2)(c)(i)")
  | .ulc => ("CAN/ULC-S538:2020", "6.9.3.2.(2)(c)(ii)")

-- Sch. 2(4), Div. B 2.2.5.1.(4). Two literal readings for the farm-use condition.
abbrev production (language : Language) (poultry eggs : Prop) : Prop :=
  if language = .english then poultry ∨ eggs else poultry ∧ eggs

-- Sch. 2(7)–(8), Div. B 3.2.4.10.(2)(g) and 3.2.4.19.(1).
abbrev additionalLocation (groupCPortion suite roomOutsideSuite : Prop) : Prop :=
  groupCPortion ∧ (suite ∨ roomOutsideSuite)
abbrev visibleSignalRule (alarmSignals visibleDevicesInstalled : Prop) : Prop :=
  alarmSignals ∧ visibleDevicesInstalled

-- Sch. 2(9), Div. B 3.2.5.12.(2)(c) is an additional alternative.
-- Replacement (3)(b) is only one conjunct of the national sentence.
abbrev careAlternative (care newlyConstructed : Prop) (residingOccupants storeys : Nat) : Prop :=
  care ∧ ¬ newlyConstructed ∧ residingOccupants ≤ 25 ∧ storeys ≤ 3
abbrev careClause (care existingResidentialWithHomeType : Prop)
    (careOrHomeSuites careResidents homeTypeSleepingCapacity supplyMinutes : Nat) : Prop :=
  ((care ∧ careResidents ≤ 5) ∨ (existingResidentialWithHomeType ∧ homeTypeSleepingCapacity ≤ 4)) ∧
    careOrHomeSuites ≤ 2 ∧ 30 ≤ supplyMinutes

-- Sch. 2(11), Div. B 3.8.2.1.(1)(d). Append construction camps to existing list.
abbrev accessibilityList (listedUnderABC constructionCamp : Prop) : Prop :=
  listedUnderABC ∨ constructionCamp

-- Sch. 2(13)–(14), Div. B 4.2.2.3.(1), 4.2.5.4.(1). Replacement qualifications.
abbrev qualifiedPerson (qualified responsibleToDesigner : Prop) : Prop :=
  qualified ∧ responsibleToDesigner
abbrev preparationRule (preparationRequired preparedByProfessionalEngineer : Prop) : Prop :=
  preparationRequired → preparedByProfessionalEngineer

-- Sch. 2(15), Div. B 6.9.3.1. The changed terms in (1),(3),(4),(5) retain
-- their original syntactic position, especially the negative reference in (4).
inductive Use where | care | treatment | detention | other
  deriving DecidableEq
abbrev sleepingOccupancy (u : Use) (sleepingRoomsOutsideSuite : Prop) : Prop :=
  u ≠ .other ∧ sleepingRoomsOutsideSuite
abbrev expandedSuite (u : Use) (inSuite : Prop) : Prop := u ≠ .other ∧ inSuite

-- Sch. 2(15)(b) and 2(24). Both insert an interconnection condition in clause (e).
inductive SmokeTarget where | article6_9_3_1 | article9_32_3_9 | article3_2_4_10
  deriving DecidableEq
def targetOf2_24 : Language → SmokeTarget
  | .english => .article9_32_3_9
  | .french => .article3_2_4_10

abbrev interconnection (target : SmokeTarget) (requiredUnder3_2_4_20 requiredUnder9_10_19_1
    interconnectedToSmokeAlarms : Prop) : Prop :=
  (if target = .article6_9_3_1 then requiredUnder3_2_4_20 else requiredUnder9_10_19_1) →
    interconnectedToSmokeAlarms

-- Sch. 2(16), Div. B 6.9.3.2.(1). Per permanent appliance room and floor area.
abbrev coRequired (subjectToPartSix underArticle6_9_3_1 fuelAppliance storageGarage : Prop) : Prop :=
  subjectToPartSix ∧ ¬ underArticle6_9_3_1 ∧ (fuelAppliance ∨ storageGarage)
abbrev coDistance (language : Language) (pathMm : Nat) : Prop :=
  if language = .english then pathMm ≤ 5000 else pathMm < 5000
abbrev coLocations (language : Language) (permanentAppliance sameRoom adjacentFloorArea : Prop)
    (corridorAndDoorwayDistanceMm : Nat) (centralOnEveryStorey everyGarageAdjacentFloor : Prop) :
    Prop :=
  (permanentAppliance → sameRoom ∧ adjacentFloorArea ∧
    coDistance language corridorAndDoorwayDistanceMm) ∧
  centralOnEveryStorey ∧ everyGarageAdjacentFloor

-- Sentence (2). The English threshold and French "seuil sonore" need not
-- denote the same physical quantity. Supply below/at findings for the
-- selected language and standard independently. Clause (b) also differs
-- between the language versions as to the device being excluded.
abbrev coAlarm (language : Language) (mechanicallyFixed heightSpecified recommendedHeight
    onOrNearCeiling suitePowered forbiddenDeviceBetweenOvercurrentAndAlarm
    belowUL atUL belowULC atULC : Prop) : Prop :=
  mechanicallyFixed ∧ ((heightSpecified ∧ recommendedHeight) ∨ (¬ heightSpecified ∧ onOrNearCeiling)) ∧
  (suitePowered → ¬ forbiddenDeviceBetweenOvercurrentAndAlarm) ∧
  (belowUL ∨ belowULC ∨ (language = .english ∧ (atUL ∨ atULC)))

-- Sentences (3)–(4). An eligible substitute detector can signal locally within
-- a suite. Building-wide sounding is not a condition of this permission.
abbrev detectorSubstitution (independentlyAudible partOfFireAlarmSystem : Prop) : Prop :=
  independentlyAudible ∧ partOfFireAlarmSystem

-- Sch. 2(17), Div. B 9.10.2.2.(2)(b) now references (3) through (4.1).
-- Table 9.10.2.2. Exceptions for single means of egress.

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

abbrev buildingSingleExit (level : Level) (serviceLaundryStorageOnly bedroomRowApplicable : Prop)
    (rooms : List Bedroom) (qualifyingBasement : Prop) : Prop :=
  level ≠ .first ∧ (serviceLaundryStorageOnly ∨
    (level = .basement ∧ qualifyingBasement) ∨
    (level ≠ .basement ∧ bedroomRowApplicable ∧ rooms.all bedroomRoute))

-- Div. B 9.10.2.2.(4.1). Apply egress to every floor, including first and basement.
-- The lock condition concerns electromagnetic locks without latches, pins or similar devices.
abbrev homeTypeException (newConstruction changedToHomeType : Prop) (sleepingCapacity : Nat)
    (lighting9_9_12_3 extinguishersPerFireCode allFloorsMeetEgress
    unlatchedMagneticLocksInstalled locksMeet3_4_6_16_5 : Prop) : Prop :=
  ¬ newConstruction ∧ changedToHomeType ∧ sleepingCapacity ≤ 4 ∧
    lighting9_9_12_3 ∧ extinguishersPerFireCode ∧ allFloorsMeetEgress ∧
    (unlatchedMagneticLocksInstalled → locksMeet3_4_6_16_5)

-- Sentence (4.2) also disapplies 9.10.18.2.(1). No converse duty inferred.
abbrev remainingRequirements (conformsTo4_1 sprinklerOtherwiseRequiredBySentenceTwo
    alarmOtherwiseRequiredBy9_10_18_2_1 : Prop) : Prop × Prop :=
  (sprinklerOtherwiseRequiredBySentenceTwo ∧ ¬ conformsTo4_1,
   alarmOtherwiseRequiredBy9_10_18_2_1 ∧ ¬ conformsTo4_1)

-- Sch. 2(18), Div. B 9.10.9.18.(3). Deemed part of dwelling. Distinguish
-- any occupancy above (English) from one with another use (French).
abbrev garagePartOfDwelling (attachedOrBuiltIn servesOnlyThatDwelling : Prop) : Prop :=
  attachedOrBuiltIn ∧ servesOnlyThatDwelling
abbrev aboveGarage (lang : Language) (occupancyAbove differentUse : Prop) : Prop :=
  occupancyAbove ∧ (lang = .english ∨ differentUse)

-- Sch. 2(21), Div. B 9.12.2.2.(7)(c).
abbrev joistClause (finishedGradeToUndersideMm : Nat) (supportsResistLateralLoads : Prop) : Prop :=
  finishedGradeToUndersideMm ≤ 1300 ∧ supportsResistLateralLoads

-- Sch. 2(22). Div. B 9.14.7.1–4. Houses in fine-grain soil.
abbrev insideDrain (toInterior nonPerforated throughFootingAtExterior continuousToSump : Prop) :
    Prop := toInterior → nonPerforated ∧ throughFootingAtExterior ∧ continuousToSump
inductive Outfall where | sewer | approvedDitch | dryWell | other
  deriving DecidableEq
abbrev perimeterDrain (destination : Outfall) (maxSpacingMm : Nat) : Prop :=
  destination ≠ .other ∧ maxSpacingMm ≤ 15000
abbrev drainConnection (straight nonPorous continuousFromFootingExteriorToCatchBasinOrSump : Prop)
    (dropMm runMm : Nat) : Prop :=
  straight ∧ nonPorous ∧ continuousFromFootingExteriorToCatchBasinOrSump ∧
    0 < runMm ∧ runMm ≤ 50 * dropMm
-- Couplings are expressly permitted. Orientation remains mandatory.
abbrev perforatedPipe (perforated perforationsDown : Prop) : Prop := perforated → perforationsDown

-- Sch. 2(23). Div. B 9.28.7.1–5 prevails over 9.28.6 for the named housing.
inductive Housing where | singleFamily | twoFamily | row | other
  deriving DecidableEq
abbrev stuccoTemperatures (baseMinCentiC applicationMinCentiC finishMinCentiC : Int)
    (hoursAtLeast4AfterApplication hoursAtLeast4AfterCompletion : Nat) : Prop :=
  0 < baseMinCentiC ∧ 400 ≤ applicationMinCentiC ∧ 400 ≤ finishMinCentiC ∧
  48 ≤ hoursAtLeast4AfterApplication ∧ 48 ≤ hoursAtLeast4AfterCompletion

-- Thicknesses measured in μm from the prescribed sheathing paper or masonry face.
abbrev stuccoCoats (baseCoats finishCoats total first finish : Nat)
    (hasLath fullyEmbedded scored : Prop) : Prop :=
  1 ≤ baseCoats ∧ 1 ≤ finishCoats ∧ 15000 ≤ total ∧ 9000 ≤ first ∧ 6000 ≤ finish ∧
  (hasLath → fullyEmbedded) ∧ scored
abbrev stuccoRule (housing : Housing) (temperaturesMet coatsMet : Prop) : Prop :=
  housing ≠ .other → temperaturesMet ∧ coatsMet

-- Sch. 2(25). Div. B 9.36.1.3.(1) now includes (7). Temporary buildings,
-- including camps, are exempt from Section 9.36, subject to the deeming rule.
abbrev energyExemption (placedForAuthorizedPeriod periodEnded removedByDeadline : Prop) : Prop :=
  placedForAuthorizedPeriod ∧ ¬ deemedNew placedForAuthorizedPeriod periodEnded removedByDeadline

-- Sch. 2(26), Div. B 9.36.3.8.1. Principal exhaust of self-contained mechanical systems.
abbrev heatRecovery (sectionApplies selfContained oneDwelling dwellingAndSecondarySuite
    principalExhaustHasRecovery : Prop) : Prop :=
  sectionApplies ∧ selfContained ∧ (oneDwelling ∨ dwellingAndSecondarySuite) →
    principalExhaustHasRecovery

-- Sch. 3(2), Div. C 2.2.2.3.(2). Each item represents an authority finding
-- of actual or likely significant impact on integrity, for the covered alteration.
inductive Impact where
  | fireSafety | lifeSafety | fireCompartments | structure | environmentalSeparation
  | heatingVentilationAirConditioning | usableFloorAreaFromMezzanineInfillOrSimilar
  deriving DecidableEq
inductive Selection where | architect | engineer | both
abbrev alterationDesign (coveredBy1_3_3_2Or1_3_3_5 : Prop) (findings : List Impact)
    (authoritySelects : Selection) (architectSealed engineerSealed : Prop) : Prop :=
  coveredBy1_3_3_2Or1_3_3_5 ∧ findings ≠ [] →
    match authoritySelects with
    | .architect => architectSealed
    | .engineer => engineerSealed
    | .both => architectSealed ∧ engineerSealed

-- Sentence (3). Per designer under (1) or (2), within that designer's skill.
abbrev multipleDesigners (requiredCount : Nat) (preparedSignedSealedOwnWork : Prop) : Prop :=
  2 ≤ requiredCount → preparedSignedSealedOwnWork

-- Sch. 3(3), Div. C 2.2.4.2. Structural submission for an application to build.
abbrev structuralDocuments (dated authorizedSeal skilledEngineerSignature : Prop) : Prop :=
  dated ∧ authorizedSeal ∧ skilledEngineerSignature

-- Sch. 3(4)–(6), Div. C 2.2.7.2–4. Assess reviewer separately for each duty.
inductive Review where | construction | shopDrawings | workmanshipAndMaterials
-- Schedule 3(6) uses all test reports in English and results of tests at
-- different stages in French. Keep the supplied findings distinct.
abbrev materialsReviewEn (workMaterials allTestReportsDuringConstruction : Prop) : Prop :=
  workMaterials ∧ allTestReportsDuringConstruction
abbrev materialsReviewFr (workMaterials testResultsAtDifferentStages : Prop) : Prop :=
  workMaterials ∧ testResultsAtDifferentStages
abbrev review (task : Review) (designer qualified responsibleToDesigner
    checkedConstructionAgainstDesign checkedAllRelevantDrawingsAndDocumentsAgainstDesign
    reviewedWorkMaterialsAndAllTestReportsDuringConstruction : Prop) : Prop :=
  (designer ∨ qualifiedPerson qualified responsibleToDesigner) ∧
    match task with
    | .construction => checkedConstructionAgainstDesign
    | .shopDrawings => checkedAllRelevantDrawingsAndDocumentsAgainstDesign
    | .workmanshipAndMaterials => reviewedWorkMaterialsAndAllTestReportsDuringConstruction


-- NBC 2020 Division A 1.3.3., as amended by Sch. 1(3)–(4).
-- Classifications are supplied for each major occupancy. Area and height
-- are the code-defined building measures after any applicable size rules.
inductive MajorOccupancyClass where
  | a | b | c | d | e | f1 | f2 | f3 | g1 | g2 | g3 | g4
  deriving DecidableEq

def largeBuilding (areaM2 storeys : Nat) : Prop := 600 < areaM2 ∨ 3 < storeys

def partsThreeToSix (covered postDisaster : Prop) (use : MajorOccupancyClass)
    (areaM2 storeys : Nat) : Prop :=
  covered ∧ (postDisaster ∨ use = .a ∨ use = .b ∨ use = .f1 ∨
    ((use = .c ∨ use = .d ∨ use = .e ∨ use = .f2 ∨ use = .f3) ∧
      largeBuilding areaM2 storeys))

def partNineCandidate (covered : Prop) (use : MajorOccupancyClass) (areaM2 storeys : Nat) : Prop :=
  covered ∧ areaM2 ≤ 600 ∧ storeys ≤ 3 ∧
    (use = .b ∨ use = .c ∨ use = .d ∨ use = .e ∨ use = .f2 ∨ use = .f3)

-- Group B is eligible for Part 9 only for Division 4.
def partNineForDivision (covered : Prop) (use : MajorOccupancyClass) (b4 : Prop)
    (areaM2 storeys : Nat) : Prop :=
  partNineCandidate covered use areaM2 storeys ∧ (use = .b → b4)

def agriculturalPartTwo (use : MajorOccupancyClass) (areaM2 storeys : Nat) : Prop :=
  ((use = .g1 ∨ use = .g2 ∨ use = .g3 ∨ use = .g4) ∧
    largeBuilding areaM2 storeys)

-- Boundary cases for the source predicates.
example : adopts2020 2020 False := by simp [adopts2020]
example : ¬ adopts2020 2020 True := by simp [adopts2020]

end Manitoba.mb_78_2023
