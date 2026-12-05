@ Sigilbound prologue. Spoken lines are the spec's wrapped text boxes.
@ VAR_SIGIL_PROLOGUE steps: 0 earth, 1 hall, 2 cart, 3 town, 4 done.

EarthStreet_MapScripts::
	map_script MAP_SCRIPT_ON_FRAME_TABLE, EarthStreet_OnFrame
	.byte 0

EarthStreet_OnFrame:
	map_script_2 VAR_SIGIL_PROLOGUE, 0, EarthStreet_EventScript_Prologue
	.2byte 0

EarthStreet_EventScript_Prologue::
	lockall
	fadescreen FADE_TO_BLACK
	setspeaker 0
	msgbox EarthStreet_Text_WhoAreYou, MSGBOX_DEFAULT
	dynmultipush EarthStreet_Text_Haru, 0
	dynmultipush EarthStreet_Text_Mina, 1
	dynmultistack 0, 0, TRUE, 2, FALSE, 0, 0
	callnative Sigilbound_ApplyLook
	callnative Sigilbound_StartNaming
	waitstate
	callnative Sigilbound_RefreshAvatar
	setweather WEATHER_RAIN
	doweather
	fadescreen FADE_FROM_BLACK
	applymovement LOCALID_PLAYER, EarthStreet_Movement_FaceUp
	waitmovement 0
	setspeaker 0
	msgbox EarthStreet_Text_P01, MSGBOX_DEFAULT
	msgbox EarthStreet_Text_P02, MSGBOX_DEFAULT
	applymovement LOCALID_PLAYER, EarthStreet_Movement_WalkToCircle
	waitmovement 0
	setmetatile 8, 6, 0x246, FALSE
	special DrawWholeMapView
	playse SE_M_TELEPORT
	waitse
	delay 30
	callnative Sigilbound_OrbFlash
	delay 20
	setvar VAR_SIGIL_PROLOGUE, 1
	warpsilent MAP_SUMMONING_HALL, 18, 6
	waitstate
	releaseall
	end

EarthStreet_Movement_FaceUp:
	face_up
	step_end

EarthStreet_Movement_WalkToCircle:
	walk_right
	walk_right
	walk_right
	walk_right
	walk_right
	walk_right
	walk_right
	walk_right
	walk_down
	step_end

EarthStreet_Text_P01::
	.string "The rain follows you home\n"
	.string "again.$"

EarthStreet_Text_P02::
	.string "Then the pavement lights up\n"
	.string "under your feet.$"

EarthStreet_Text_WhoAreYou::
	.string "Who are you?$"

EarthStreet_Text_Haru::
	.string "Haru$"

EarthStreet_Text_Mina::
	.string "Mina$"

SummoningHall_MapScripts::
	map_script MAP_SCRIPT_ON_FRAME_TABLE, SummoningHall_OnFrame
	.byte 0

SummoningHall_OnFrame:
	map_script_2 VAR_SIGIL_PROLOGUE, 1, SummoningHall_EventScript_Ceremony
	.2byte 0

SummoningHall_EventScript_Ceremony::
	lockall
	turnobject LOCALID_PLAYER, DIR_NORTH
	turnobject LOCALID_SIGIL_KAITO, DIR_EAST
	turnobject LOCALID_SIGIL_DARIUS, DIR_EAST
	turnobject LOCALID_SIGIL_YUNA, DIR_EAST
	turnobject LOCALID_SIGIL_MIRA, DIR_EAST
	setspeaker SummoningHall_Name_Kaito
	msgbox SummoningHall_Text_P03, MSGBOX_DEFAULT
	setspeaker SummoningHall_Name_Mira
	msgbox SummoningHall_Text_P04, MSGBOX_DEFAULT
	setspeaker SummoningHall_Name_Darius
	msgbox SummoningHall_Text_P05, MSGBOX_DEFAULT
	setspeaker SummoningHall_Name_Yuna
	msgbox SummoningHall_Text_P06, MSGBOX_DEFAULT
	turnobject LOCALID_SIGIL_AURINE, DIR_SOUTH
	setspeaker SummoningHall_Name_Aurine
	msgbox SummoningHall_Text_P07, MSGBOX_DEFAULT
	msgbox SummoningHall_Text_P08, MSGBOX_DEFAULT
	msgbox SummoningHall_Text_P09, MSGBOX_DEFAULT
	setspeaker SummoningHall_Name_Aldric
	msgbox SummoningHall_Text_P10, MSGBOX_DEFAULT
	msgbox SummoningHall_Text_P11, MSGBOX_DEFAULT
	setspeaker 0
	msgbox SummoningHall_Text_P12, MSGBOX_DEFAULT
	setspeaker SummoningHall_Name_Aurine
	msgbox SummoningHall_Text_P13, MSGBOX_DEFAULT
	msgbox SummoningHall_Text_P14, MSGBOX_DEFAULT
	msgbox SummoningHall_Text_P15, MSGBOX_DEFAULT
	msgbox SummoningHall_Text_P16, MSGBOX_DEFAULT
	setspeaker SummoningHall_Name_Aldric
	msgbox SummoningHall_Text_P17, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_PLAYER, SummoningHall_Movement_ToOrb
	waitmovement 0
	setspeaker 0
	callnative Sigilbound_OrbSpin
	playse SE_SIGIL_ORB
	msgbox SummoningHall_Text_P18, MSGBOX_DEFAULT
	playse SE_SIGIL_ZERO
	msgbox SummoningHall_Text_P19, MSGBOX_DEFAULT
	turnobject LOCALID_SIGIL_ORB, DIR_NORTH
	playse SE_SIGIL_ORB
	delay 20
	callnative Sigilbound_OrbFlash
	playse SE_SIGIL_ZERO
	waitse
	callnative Sigilbound_BeginSage
	setspeaker SummoningHall_Name_Morvane
	msgbox SummoningHall_Text_P20, MSGBOX_DEFAULT
	msgbox SummoningHall_Text_P21, MSGBOX_DEFAULT
	setspeaker SummoningHall_Name_Kaito
	msgbox SummoningHall_Text_P22, MSGBOX_DEFAULT
	setspeaker 0
	msgbox SummoningHall_Text_P23, MSGBOX_DEFAULT
	msgbox SummoningHall_Text_P24, MSGBOX_DEFAULT
	msgbox SummoningHall_Text_P25, MSGBOX_DEFAULT
	dynmultipush SummoningHall_Text_P26, 0
	dynmultipush SummoningHall_Text_P27, 1
	dynmultistack 0, 0, TRUE, 2, FALSE, 0, 0
	setspeaker 0
	msgbox SummoningHall_Text_P28, MSGBOX_DEFAULT
	msgbox SummoningHall_Text_P29, MSGBOX_DEFAULT
	callnative Sigilbound_EndSage
	setspeaker SummoningHall_Name_Aldric
	msgbox SummoningHall_Text_P30, MSGBOX_DEFAULT
	msgbox SummoningHall_Text_P31, MSGBOX_DEFAULT
	msgbox SummoningHall_Text_P32, MSGBOX_DEFAULT
	msgbox SummoningHall_Text_P33, MSGBOX_DEFAULT
	msgbox SummoningHall_Text_P34, MSGBOX_DEFAULT
	turnobject LOCALID_SIGIL_MIRA, DIR_SOUTH
	setspeaker SummoningHall_Name_Mira
	msgbox SummoningHall_Text_P36, MSGBOX_DEFAULT
	msgbox SummoningHall_Text_P37, MSGBOX_DEFAULT
	setspeaker 0
	msgbox SummoningHall_Text_P38, MSGBOX_DEFAULT
	msgbox SummoningHall_Text_P39, MSGBOX_DEFAULT
	setspeaker SummoningHall_Name_Mira
	msgbox SummoningHall_Text_P40, MSGBOX_DEFAULT
	msgbox SummoningHall_Text_P41, MSGBOX_DEFAULT
	closemessage
	setvar VAR_SIGIL_PROLOGUE, 2
	warpsilent MAP_EXILE_ROAD, 6, 4
	waitstate
	releaseall
	end

SummoningHall_Movement_ToOrb:
	walk_up
	walk_left
	walk_left
	walk_left
	walk_left
	walk_left
	walk_left
	walk_left
	walk_left
	walk_up
	walk_up
	step_end

SummoningHall_EventScript_King::
	msgbox SummoningHall_Text_P10, MSGBOX_NPC
	end

SummoningHall_EventScript_Orb::
	msgbox SummoningHall_Text_P19, MSGBOX_SIGN
	end

SummoningHall_EventScript_Aurine::
	msgbox SummoningHall_Text_P07, MSGBOX_NPC
	end

SummoningHall_EventScript_Morvane::
	msgbox SummoningHall_Text_P20, MSGBOX_NPC
	end

SummoningHall_EventScript_Kaito::
	msgbox SummoningHall_Text_P03, MSGBOX_NPC
	end

SummoningHall_EventScript_Darius::
	msgbox SummoningHall_Text_P05, MSGBOX_NPC
	end

SummoningHall_EventScript_Yuna::
	msgbox SummoningHall_Text_P06, MSGBOX_NPC
	end

SummoningHall_EventScript_Mira::
	msgbox SummoningHall_Text_P36, MSGBOX_NPC
	end

SummoningHall_EventScript_Guard::
	msgbox SummoningHall_Text_P35, MSGBOX_NPC
	end

SummoningHall_EventScript_Court::
	msgbox SummoningHall_Text_P12, MSGBOX_NPC
	end

SummoningHall_Name_Kaito::
	.string "Kaito Ren$"

SummoningHall_Name_Mira::
	.string "Mira Solberg$"

SummoningHall_Name_Darius::
	.string "Darius Cole$"

SummoningHall_Name_Yuna::
	.string "Yuna Hoshizaki$"

SummoningHall_Name_Aurine::
	.string "High Priestess Aurine$"

SummoningHall_Name_Aldric::
	.string "King Aldric$"

SummoningHall_Name_Morvane::
	.string "Chancellor Morvane$"

SummoningHall_Text_P03::
	.string "Watch it! You almost\n"
	.string "landed on my boots.$"

SummoningHall_Text_P04::
	.string "Hey, you okay? That was\n"
	.string "some entrance.$"

SummoningHall_Text_P05::
	.string "Find your feet. The king\n"
	.string "is already waiting.$"

SummoningHall_Text_P06::
	.string "Five of us. The old texts\n"
	.string "said five. So this is real.$"

SummoningHall_Text_P07::
	.string "Five heroes from the Other\n"
	.string "Sky! The Great Goddess's$"

SummoningHall_Text_P08::
	.string "Worldroot has answered!\n"
	.string "Glory to the Goddess, and$"

SummoningHall_Text_P09::
	.string "to King Aldric!$"

SummoningHall_Text_P10::
	.string "The Demon King's shadow is\n"
	.string "spreading across Valdoria.$"

SummoningHall_Text_P11::
	.string "The Worldroot called five\n"
	.string "heroes. Stand forth.$"

SummoningHall_Text_P12::
	.string "Kaito steps to the orb.\n"
	.string "The hall holds its breath.$"

SummoningHall_Text_P13::
	.string "Kaito Ren... 8,740!$"

SummoningHall_Text_P14::
	.string "Darius Cole... 7,310!$"

SummoningHall_Text_P15::
	.string "Yuna Hoshizaki... 7,880!$"

SummoningHall_Text_P16::
	.string "Mira Solberg... 6,120!$"

SummoningHall_Text_P17::
	.string "And the last.\n"
	.string "Step forward.$"

SummoningHall_Text_P18::
	.string "Your hand meets the orb.\n"
	.string "The digits spin, then sputter.$"

SummoningHall_Text_P19::
	.string "They land on 000.$"

SummoningHall_Text_P20::
	.string "Zero. Not low, Majesty.\n"
	.string "Zero.$"

SummoningHall_Text_P21::
	.string "The ritual must have\n"
	.string "dragged in a commoner.$"

SummoningHall_Text_P22::
	.string "Ha! Guess the summoning\n"
	.string "had a plus-one.$"

SummoningHall_Text_P23::
	.string "...Can you hear me? Don't\n"
	.string "answer aloud.$"

SummoningHall_Text_P24::
	.string "Let them shun you. They\n"
	.string "don't understand what you$"

SummoningHall_Text_P25::
	.string "are.$"

SummoningHall_Text_P26::
	.string "Who's there?$"

SummoningHall_Text_P27::
	.string "Am I losing it?$"

SummoningHall_Text_P28::
	.string "Someone who has waited a\n"
	.string "very long time.$"

SummoningHall_Text_P29::
	.string "Leave this city. Live.\n"
	.string "I will find you again.$"

SummoningHall_Text_P30::
	.string "Even the Worldroot errs,\n"
	.string "it seems.$"

SummoningHall_Text_P31::
	.string "A hero of nothing poses\n"
	.string "no threat to anyone.$"

SummoningHall_Text_P32::
	.string "Give him a traveler's\n"
	.string "purse and take him to$"

SummoningHall_Text_P33::
	.string "Thistlebrook.$"

SummoningHall_Text_P34::
	.string "Let it never be said I\n"
	.string "was cruel.$"

SummoningHall_Text_P35::
	.string "Funny thing, the king\n"
	.string "never eats at banquets.$"

SummoningHall_Text_P36::
	.string "Hey, zero or not, you're\n"
	.string "still one of us.$"

SummoningHall_Text_P37::
	.string "Here. For the road.$"

SummoningHall_Text_P38::
	.string "Mira slips you a sweet\n"
	.string "roll. You will not see her$"

SummoningHall_Text_P39::
	.string "alive again.$"

SummoningHall_Text_P40::
	.string "...Don't tell the king I\n"
	.string "was nice. He'd make it a$"

SummoningHall_Text_P41::
	.string "whole thing.$"

ExileRoad_MapScripts::
	map_script MAP_SCRIPT_ON_FRAME_TABLE, ExileRoad_OnFrame
	.byte 0

ExileRoad_OnFrame:
	map_script_2 VAR_SIGIL_PROLOGUE, 2, ExileRoad_EventScript_Ride
	.2byte 0

ExileRoad_EventScript_Ride::
	lockall
	turnobject LOCALID_PLAYER, DIR_EAST
	setspeaker 0
	msgbox ExileRoad_Text_Cart, MSGBOX_DEFAULT
	setspeaker ExileRoad_Name_Hask
	msgbox ExileRoad_Text_P42, MSGBOX_DEFAULT
	msgbox ExileRoad_Text_P43, MSGBOX_DEFAULT
	closemessage
	setvar VAR_SIGIL_PROLOGUE, 3
	warpsilent MAP_THISTLEBROOK, 12, 13
	waitstate
	releaseall
	end

ExileRoad_EventScript_Hask::
	msgbox ExileRoad_Text_P42, MSGBOX_NPC
	end

ExileRoad_Name_Hask::
	.string "Corporal Hask$"

ExileRoad_Text_Cart::
	.string "The cart rattles south\n"
	.string "toward Thistlebrook.$"

ExileRoad_Text_P42::
	.string "Nothing personal, kid.\n"
	.string "Zero's still more than I$"

ExileRoad_Text_P43::
	.string "got on my knight exam.$"

Thistlebrook_MapScripts::
	map_script MAP_SCRIPT_ON_FRAME_TABLE, Thistlebrook_OnFrame
	.byte 0

Thistlebrook_OnFrame:
	map_script_2 VAR_SIGIL_PROLOGUE, 3, Thistlebrook_EventScript_Arrive
	.2byte 0

Thistlebrook_EventScript_Arrive::
	lockall
	setvar VAR_SIGIL_PROLOGUE, 4
	setspeaker 0
	msgbox Thistlebrook_Text_Arrive, MSGBOX_DEFAULT
	msgbox Thistlebrook_Text_Grant, MSGBOX_DEFAULT
	additem ITEM_SS_TICKET, 1
	additem ITEM_EON_TICKET, 1
	additem ITEM_MYSTIC_TICKET, 1
	additem ITEM_AURORA_TICKET, 1
	addmoney 500
	setflag FLAG_PROLOGUE_DONE
	setflag FLAG_GOT_EXILES_WRIT
	setflag FLAG_ARRIVED_TOWN
	setflag FLAG_MET_HOLLIS
	setspeaker Thistlebrook_Name_Hollis
	msgbox Thistlebrook_Text_T01, MSGBOX_DEFAULT
	msgbox Thistlebrook_Text_T02, MSGBOX_DEFAULT
	msgbox Thistlebrook_Text_T03, MSGBOX_DEFAULT
	msgbox Thistlebrook_Text_T04, MSGBOX_DEFAULT
	closemessage
	setvar VAR_SIGIL_PROLOGUE, 5
	warpsilent MAP_GUILD_HALL, 10, 8
	waitstate
	releaseall
	end

Thistlebrook_EventScript_Sign::
	lockall
	setspeaker 0
	msgbox Thistlebrook_Text_Sign, MSGBOX_SIGN
	releaseall
	end

Thistlebrook_EventScript_Hollis::
	lock
	faceplayer
	setspeaker Thistlebrook_Name_Hollis
	goto_if_unset FLAG_GOT_COTTAGE_KEY, Thistlebrook_EventScript_HollisWait
	goto_if_unset FLAG_STARTER_CHOSEN, Thistlebrook_EventScript_Starter
	goto_if_unset FLAG_FIRST_READING, Thistlebrook_EventScript_SeeErin
	msgbox Thistlebrook_Text_HollisRoad, MSGBOX_DEFAULT
	release
	end

Thistlebrook_EventScript_HollisWait::
	msgbox Thistlebrook_Text_T04, MSGBOX_DEFAULT
	release
	end

Thistlebrook_EventScript_SeeErin::
	msgbox Thistlebrook_Text_HollisErin, MSGBOX_DEFAULT
	release
	end

Thistlebrook_Name_Hollis::
	.string "Warden Hollis$"

Thistlebrook_Text_Arrive::
	.string "The cart stops in the plaza.\n"
	.string "You step down into Thistlebrook.$"

Thistlebrook_Text_Grant::
	.string "Exile's Writ. 500 gold.\n"
	.string "A hood and a cloak.$"

Thistlebrook_Text_Sign::
	.string "Thistlebrook. Population:\n"
	.string "enough.\p"
	.string "Tiles by surt, DragonDePlatino,\n"
	.string "and DawnBringer. People by the\n"
	.string "Liberated Pixel Cup.$"

Thistlebrook_Text_T01::
	.string "Easy, exile. Let me see\n"
	.string "that hand.$"

Thistlebrook_Text_T02::
	.string "A summoning brand on an\n"
	.string "exile's hand.$"

Thistlebrook_Text_T03::
	.string "That's no hero's crest,\n"
	.string "son. That's a sigil-brand.$"

Thistlebrook_Text_T04::
	.string "Storybook stuff. Come on.\n"
	.string "Erin will want a look at you.$"

Thistlebrook_Text_HollisAgain::
	.string "Erin is not in yet.\n"
	.string "Walk the plaza. Find your feet.$"
