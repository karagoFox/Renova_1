; BP_QuestPart.EventGraph — вращение детали + подбор по E вблизи
; FIX: GetPlayerPawn вместо GetPlayerCharacter (игрок — Pawn, не Character → дистанция была 0)
(event EventTick (DeltaSeconds)
  (Transformation|AddActorLocalRotation
    :DeltaRotation (Math|Rotator|MakeRotator :Pitch 0.0 :Yaw (* 90.0 DeltaSeconds) :Roll 0.0))
  (bind pc (Game|GetPlayerController 0))
  (bind pawn (Game|GetPlayerPawn 0))
  (bind dist (Transformation|GetDistanceTo :OtherActor pawn))
  (if (and (< dist 220.0) (Game|Player|WasInputKeyJustPressed :self pc :Key "E"))
    (Development|PrintString "Деталь собрана")
    (Actor|DestroyActor)))
