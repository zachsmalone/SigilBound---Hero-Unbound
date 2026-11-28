@ Route 1, Thistle Path. Beasts are the slice species.

ThistlePath_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, ThistlePath_OnTransition
	.byte 0

ThistlePath_OnTransition:
	setflag FLAG_ROUTE1_VISITED
	end

ThistlePath_EventScript_Pip::
	trainerbattle_single TRAINER_SIGIL_PIP, ThistlePath_Text_R01, ThistlePath_Text_R03
	msgbox ThistlePath_Text_R03, MSGBOX_AUTOCLOSE
	end

ThistlePath_EventScript_Tess::
	trainerbattle_single TRAINER_SIGIL_TESS, ThistlePath_Text_R04, ThistlePath_Text_R06
	msgbox ThistlePath_Text_R06, MSGBOX_AUTOCLOSE
	end

ThistlePath_EventScript_Lyra::
	lock
	faceplayer
	goto_if_set FLAG_LYRA_LOST_ONCE, ThistlePath_EventScript_LyraReturn
	goto_if_eq VAR_SIGIL_STARTER, 1, ThistlePath_EventScript_LyraSeed
	goto_if_eq VAR_SIGIL_STARTER, 2, ThistlePath_EventScript_LyraEmber
	trainerbattle_single TRAINER_SIGIL_LYRA_TIDE, ThistlePath_Text_R07, ThistlePath_Text_R09, ThistlePath_EventScript_LyraWon
	release
	end

ThistlePath_EventScript_LyraSeed::
	trainerbattle_single TRAINER_SIGIL_LYRA_SEED, ThistlePath_Text_R07, ThistlePath_Text_R09, ThistlePath_EventScript_LyraWon
	release
	end

ThistlePath_EventScript_LyraEmber::
	trainerbattle_single TRAINER_SIGIL_LYRA_EMBER, ThistlePath_Text_R07, ThistlePath_Text_R09, ThistlePath_EventScript_LyraWon
	release
	end

ThistlePath_EventScript_LyraReturn::
	setspeaker Thistlebrook_Name_Lyra
	msgbox ThistlePath_Text_R11, MSGBOX_DEFAULT
	msgbox ThistlePath_Text_R12, MSGBOX_DEFAULT
	goto_if_eq VAR_SIGIL_STARTER, 1, ThistlePath_EventScript_LyraSeed
	goto_if_eq VAR_SIGIL_STARTER, 2, ThistlePath_EventScript_LyraEmber
	trainerbattle_single TRAINER_SIGIL_LYRA_TIDE, ThistlePath_Text_R07, ThistlePath_Text_R09, ThistlePath_EventScript_LyraWon
	release
	end

ThistlePath_EventScript_LyraWon::
	setspeaker Thistlebrook_Name_Lyra
	msgbox ThistlePath_Text_R10, MSGBOX_DEFAULT
	setflag FLAG_LYRA_ROUTE1_DONE
	release
	end

ThistlePath_EventScript_North::
	lockall
	setspeaker 0
	msgbox ThistlePath_Text_North, MSGBOX_SIGN
	releaseall
	end

ThistlePath_EventScript_Sign::
	msgbox ThistlePath_Text_Sign, MSGBOX_SIGN
	end

ThistlePath_Text_R01::
	.string "My Burrowbun keeps running\n"
	.string "off the farm. Maybe a fight$"

ThistlePath_Text_R03::
	.string "Yeah, it still wants to\n"
	.string "dig. I should've known.$"

ThistlePath_Text_R04::
	.string "Hollis said walk the path.\n"
	.string "He did not say don't battle$"

ThistlePath_Text_R06::
	.string "Okay. Path-walking.\n"
	.string "Starting now.$"

ThistlePath_Text_R07::
	.string "You actually came. Good.\n"
	.string "Don't expect me to go easy$"

ThistlePath_Text_R09::
	.string "Lucky... No. Fine. You won.$"

ThistlePath_Text_R10::
	.string "Mossmere is next. Try to\n"
	.string "arrive on your feet.$"

ThistlePath_Text_R11::
	.string "Still standing. Good. I'm\n"
	.string "not moving until we finish$"

ThistlePath_Text_R12::
	.string "this.$"

ThistlePath_Text_North::
	.string "Mossmere is north of here.\n"
	.string "That town is not built yet.$"

ThistlePath_Text_Sign::
	.string "Thistle Path. Mossmere to\n"
	.string "the north. Watch the holes.$"
