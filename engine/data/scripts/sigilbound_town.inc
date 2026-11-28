@ Thistlebrook vertical slice: Erin, starters, Mammoth, the gate.

GuildHall_MapScripts::
	map_script MAP_SCRIPT_ON_FRAME_TABLE, GuildHall_OnFrame
	.byte 0

GuildHall_OnFrame:
	map_script_2 VAR_SIGIL_PROLOGUE, 5, GuildHall_EventScript_FirstErin
	map_script_2 VAR_SIGIL_PROLOGUE, 7, GuildHall_EventScript_Reading
	.2byte 0

GuildHall_EventScript_FirstErin::
	lockall
	setvar VAR_SIGIL_PROLOGUE, 6
	turnobject LOCALID_SIGIL_ERIN, DIR_SOUTH
	setspeaker GuildHall_Name_Erin
	msgbox GuildHall_Text_E01, MSGBOX_DEFAULT
	msgbox GuildHall_Text_E02, MSGBOX_DEFAULT
	msgbox GuildHall_Text_E03, MSGBOX_DEFAULT
	msgbox GuildHall_Text_E04, MSGBOX_DEFAULT
	closemessage
	special HealPlayerParty
	msgbox GuildHall_Text_E05, MSGBOX_DEFAULT
	msgbox GuildHall_Text_E06, MSGBOX_DEFAULT
	msgbox GuildHall_Text_E07, MSGBOX_DEFAULT
	msgbox GuildHall_Text_E08, MSGBOX_DEFAULT
	setflag FLAG_GOT_COTTAGE_KEY
	releaseall
	end

GuildHall_EventScript_Erin::
	lock
	faceplayer
	setspeaker GuildHall_Name_Erin
	goto_if_unset FLAG_STARTER_CHOSEN, GuildHall_EventScript_ErinEarly
	goto_if_unset FLAG_FIRST_READING, GuildHall_EventScript_Reading
	msgbox GuildHall_Text_E09, MSGBOX_DEFAULT
	msgbox GuildHall_Text_E10, MSGBOX_DEFAULT
	msgbox GuildHall_Text_E11, MSGBOX_DEFAULT
	dynmultipush GuildHall_Text_Heal, 0
	dynmultipush GuildHall_Text_Save, 1
	dynmultistack 0, 0, TRUE, 2, FALSE, 0, 0
	goto_if_eq VAR_RESULT, 1, GuildHall_EventScript_Save
	special HealPlayerParty
	playfanfare MUS_LEVEL_UP
	waitfanfare
	msgbox GuildHall_Text_E12, MSGBOX_DEFAULT
	msgbox GuildHall_Text_E13, MSGBOX_DEFAULT
	msgbox GuildHall_Text_E14, MSGBOX_DEFAULT
	msgbox GuildHall_Text_E15, MSGBOX_DEFAULT
	release
	end

GuildHall_EventScript_ErinEarly::
	msgbox GuildHall_Text_E30, MSGBOX_DEFAULT
	msgbox GuildHall_Text_E31, MSGBOX_DEFAULT
	release
	end

GuildHall_EventScript_Save::
	msgbox GuildHall_Text_E16, MSGBOX_DEFAULT
	msgbox GuildHall_Text_E17, MSGBOX_DEFAULT
	call Common_EventScript_SaveGame
	release
	end

GuildHall_EventScript_Reading::
	lockall
	setvar VAR_SIGIL_PROLOGUE, 6
	setspeaker GuildHall_Name_Erin
	goto_if_unset FLAG_STARTER_CHOSEN, GuildHall_EventScript_ErinEarly
	msgbox GuildHall_Text_E32, MSGBOX_DEFAULT
	msgbox GuildHall_Text_E33, MSGBOX_DEFAULT
	msgbox GuildHall_Text_E34, MSGBOX_DEFAULT
	msgbox GuildHall_Text_E35, MSGBOX_DEFAULT
	msgbox GuildHall_Text_E36, MSGBOX_DEFAULT
	msgbox GuildHall_Text_E37, MSGBOX_DEFAULT
	setflag FLAG_FIRST_READING
	releaseall
	end

GuildHall_Name_Erin::
	.string "Lady Erin$"

GuildHall_Text_Heal::
	.string "Heal$"

GuildHall_Text_Save::
	.string "Save$"

GuildHall_Text_E01::
	.string "Zero on the orb, huh?\n"
	.string "Cute.$"

GuildHall_Text_E02::
	.string "Around here we judge folks\n"
	.string "by how they treat their$"

GuildHall_Text_E03::
	.string "beasts, not by a number\n"
	.string "some king made up.$"

GuildHall_Text_E04::
	.string "You're doing just fine.\n"
	.string "Sit. Those are scrapes.$"

GuildHall_Text_E05::
	.string "If you visit any other\n"
	.string "Guild Hall, you'll get me$"

GuildHall_Text_E06::
	.string "again. Try to look\n"
	.string "surprised.$"

GuildHall_Text_E07::
	.string "Spare cottage is west of\n"
	.string "the plaza. Key's on me.$"

GuildHall_Text_E08::
	.string "Go find Hollis at the\n"
	.string "Circle when you're ready.$"

GuildHall_Text_E09::
	.string "Well, look who dragged\n"
	.string "themselves in.$"

GuildHall_Text_E10::
	.string "Sit. You look like you\n"
	.string "lost a fight with a$"

GuildHall_Text_E11::
	.string "Burrowbun.$"

GuildHall_Text_E12::
	.string "Hand them over. And don't\n"
	.string "apologize - I've seen$"

GuildHall_Text_E13::
	.string "worse. ...Okay, maybe not\n"
	.string "much worse.$"

GuildHall_Text_E14::
	.string "There. Try not to undo my\n"
	.string "work in the next ten$"

GuildHall_Text_E15::
	.string "minutes.$"

GuildHall_Text_E16::
	.string "Written down. If you mess\n"
	.string "this up, that's on you,$"

GuildHall_Text_E17::
	.string "not my handwriting.$"

GuildHall_Text_E30::
	.string "Nice try. Hollis first.\n"
	.string "I'm not reading an empty$"

GuildHall_Text_E31::
	.string "hand.$"

GuildHall_Text_E32::
	.string "Hand on the shard. Don't\n"
	.string "flinch.$"

GuildHall_Text_E33::
	.string "...Huh. Look at that.\n"
	.string "Not zero.$"

GuildHall_Text_E34::
	.string "Never was, was it? Tell\n"
	.string "the court I said so.$"

GuildHall_Text_E35::
	.string "While you're here, take\n"
	.string "Sigil Sight.$"

GuildHall_Text_E36::
	.string "In battle you'll see a\n"
	.string "beast's bond rate and its$"

GuildHall_Text_E37::
	.string "Potential stars. Try not\n"
	.string "to waste it on staring.$"

Thistlebrook_EventScript_Starter::
	lock
	faceplayer
	setspeaker Thistlebrook_Name_Hollis
	msgbox Thistlebrook_Text_H01, MSGBOX_DEFAULT
	msgbox Thistlebrook_Text_H02, MSGBOX_DEFAULT
	setspeaker 0
	msgbox Thistlebrook_Text_H03, MSGBOX_DEFAULT
	dynmultipush Thistlebrook_Text_Ember, 0
	dynmultipush Thistlebrook_Text_Tide, 1
	dynmultipush Thistlebrook_Text_Seed, 2
	dynmultistack 0, 0, FALSE, 3, FALSE, 0, 0
	callnative Sigilbound_GiveStarter
	playfanfare MUS_OBTAIN_ITEM
	waitfanfare
	msgbox Thistlebrook_Text_Partner, MSGBOX_DEFAULT
	setflag FLAG_STARTER_CHOSEN
	setspeaker Thistlebrook_Name_Lyra
	msgbox Thistlebrook_Text_H07, MSGBOX_DEFAULT
	msgbox Thistlebrook_Text_H08, MSGBOX_DEFAULT
	msgbox Thistlebrook_Text_H09, MSGBOX_DEFAULT
	setspeaker Thistlebrook_Name_Hollis
	msgbox Thistlebrook_Text_H10, MSGBOX_DEFAULT
	msgbox Thistlebrook_Text_H11, MSGBOX_DEFAULT
	msgbox Thistlebrook_Text_H12, MSGBOX_DEFAULT
	closemessage
	setwildbattle SPECIES_GULPIN, 3, ITEM_NONE
	dowildbattle
	setspeaker 0
	msgbox Thistlebrook_Text_H13, MSGBOX_DEFAULT
	msgbox Thistlebrook_Text_H14, MSGBOX_DEFAULT
	msgbox Thistlebrook_Text_H15, MSGBOX_DEFAULT
	setspeaker Thistlebrook_Name_Hollis
	msgbox Thistlebrook_Text_H16, MSGBOX_DEFAULT
	msgbox Thistlebrook_Text_H17, MSGBOX_DEFAULT
	msgbox Thistlebrook_Text_H18, MSGBOX_DEFAULT
	setflag FLAG_TUTORIAL_DONE
	additem ITEM_POKE_BALL, 5
	release
	end

Thistlebrook_EventScript_Mammoth::
	lock
	faceplayer
	setspeaker Thistlebrook_Name_Mammoth
	goto_if_eq VAR_MAMMOTH_ITEMS, 0, Thistlebrook_EventScript_MammothFirst
	goto_if_unset FLAG_FIRST_READING, Thistlebrook_EventScript_MammothHold
	goto_if_eq VAR_MAMMOTH_ITEMS, 1, Thistlebrook_EventScript_MammothSecond
	goto_if_set FLAG_ONE_PEACE, Thistlebrook_EventScript_MammothDone
	addvar VAR_PESTER, 1
	goto_if_eq VAR_PESTER, 1, Thistlebrook_EventScript_Pester1
	goto_if_eq VAR_PESTER, 2, Thistlebrook_EventScript_Pester2
	goto_if_eq VAR_PESTER, 3, Thistlebrook_EventScript_Pester3
	goto_if_eq VAR_PESTER, 4, Thistlebrook_EventScript_Pester4
	goto_if_eq VAR_PESTER, 5, Thistlebrook_EventScript_Pester5
	goto_if_eq VAR_PESTER, 6, Thistlebrook_EventScript_Pester6
	msgbox Thistlebrook_Text_M26, MSGBOX_DEFAULT
	msgbox Thistlebrook_Text_M27, MSGBOX_DEFAULT
	setspeaker 0
	msgbox Thistlebrook_Text_M28, MSGBOX_DEFAULT
	msgbox Thistlebrook_Text_M29, MSGBOX_DEFAULT
	additem ITEM_SILK_SCARF, 1
	setflag FLAG_ONE_PEACE
	release
	end

Thistlebrook_EventScript_MammothFirst::
	msgbox Thistlebrook_Text_M01, MSGBOX_DEFAULT
	msgbox Thistlebrook_Text_M02, MSGBOX_DEFAULT
	msgbox Thistlebrook_Text_M03, MSGBOX_DEFAULT
	msgbox Thistlebrook_Text_M04, MSGBOX_DEFAULT
	msgbox Thistlebrook_Text_M05, MSGBOX_DEFAULT
	msgbox Thistlebrook_Text_M06, MSGBOX_DEFAULT
	msgbox Thistlebrook_Text_M07, MSGBOX_DEFAULT
	msgbox Thistlebrook_Text_M08, MSGBOX_DEFAULT
	additem ITEM_POTION, 1
	setvar VAR_MAMMOTH_ITEMS, 1
	release
	end

Thistlebrook_EventScript_MammothHold::
	msgbox Thistlebrook_Text_M09, MSGBOX_DEFAULT
	release
	end

Thistlebrook_EventScript_MammothSecond::
	msgbox Thistlebrook_Text_M08, MSGBOX_DEFAULT
	additem ITEM_POTION, 1
	setvar VAR_MAMMOTH_ITEMS, 2
	setvar VAR_PESTER, 0
	release
	end

Thistlebrook_EventScript_MammothDone::
	msgbox Thistlebrook_Text_M09, MSGBOX_DEFAULT
	release
	end

Thistlebrook_EventScript_Pester1::
	msgbox Thistlebrook_Text_M12, MSGBOX_DEFAULT
	msgbox Thistlebrook_Text_M13, MSGBOX_DEFAULT
	setspeaker Thistlebrook_Name_Nugget
	msgbox Thistlebrook_Text_M14, MSGBOX_DEFAULT
	release
	end

Thistlebrook_EventScript_Pester2::
	msgbox Thistlebrook_Text_M15, MSGBOX_DEFAULT
	msgbox Thistlebrook_Text_M16, MSGBOX_DEFAULT
	release
	end

Thistlebrook_EventScript_Pester3::
	msgbox Thistlebrook_Text_M17, MSGBOX_DEFAULT
	msgbox Thistlebrook_Text_M18, MSGBOX_DEFAULT
	msgbox Thistlebrook_Text_M19, MSGBOX_DEFAULT
	release
	end

Thistlebrook_EventScript_Pester4::
	msgbox Thistlebrook_Text_M20, MSGBOX_DEFAULT
	msgbox Thistlebrook_Text_M21, MSGBOX_DEFAULT
	release
	end

Thistlebrook_EventScript_Pester5::
	msgbox Thistlebrook_Text_M22, MSGBOX_DEFAULT
	msgbox Thistlebrook_Text_M23, MSGBOX_DEFAULT
	release
	end

Thistlebrook_EventScript_Pester6::
	msgbox Thistlebrook_Text_M24, MSGBOX_DEFAULT
	msgbox Thistlebrook_Text_M25, MSGBOX_DEFAULT
	release
	end

Thistlebrook_EventScript_Nugget::
	lock
	faceplayer
	setspeaker Thistlebrook_Name_Nugget
	msgbox Thistlebrook_Text_M10, MSGBOX_DEFAULT
	release
	end

Thistlebrook_EventScript_NorthGate::
	lockall
	goto_if_set FLAG_FIRST_READING, Thistlebrook_EventScript_GateOpen
	goto_if_eq VAR_PESTER, 0, Thistlebrook_EventScript_GateNoPester
	setspeaker Thistlebrook_Name_Nugget
	msgbox Thistlebrook_Text_M11, MSGBOX_DEFAULT
Thistlebrook_EventScript_GateNoPester::
	goto_if_unset FLAG_STARTER_CHOSEN, Thistlebrook_EventScript_GateEmpty
	setvar VAR_SIGIL_PROLOGUE, 7
	warpsilent MAP_GUILD_HALL, 10, 8
	waitstate
	releaseall
	end

Thistlebrook_EventScript_GateEmpty::
	setspeaker GuildHall_Name_Erin
	msgbox GuildHall_Text_E30, MSGBOX_DEFAULT
	msgbox GuildHall_Text_E31, MSGBOX_DEFAULT
	releaseall
	end

Thistlebrook_EventScript_GateOpen::
	setvar VAR_SIGIL_PROLOGUE, 6
	warpsilent MAP_THISTLE_PATH, 10, 28
	waitstate
	releaseall
	end

Thistlebrook_EventScript_Warren::
	lockall
	setspeaker 0
	msgbox Thistlebrook_Text_W01, MSGBOX_SIGN
	msgbox Thistlebrook_Text_W02, MSGBOX_SIGN
	releaseall
	end

Thistlebrook_Name_Lyra::
	.string "Lyra Thorne$"

Thistlebrook_Name_Mammoth::
	.string "Mammoth$"

Thistlebrook_Name_Nugget::
	.string "Nugget$"

Thistlebrook_Text_HollisErin::
	.string "The road is north. Erin\n"
	.string "first, though. She'll know$"

Thistlebrook_Text_HollisRoad::
	.string "if you try to sneak past.\n"
	.string "She always knows.$"

Thistlebrook_Text_H01::
	.string "Three young ones agreed to\n"
	.string "wait here. You pick. They$"

Thistlebrook_Text_H02::
	.string "pick you back. That's a\n"
	.string "bond. Not a cage.$"

Thistlebrook_Text_H03::
	.string "Emberkit, Tidepup, Seedrake\n"
	.string "shift from foot to foot.$"

Thistlebrook_Text_Ember::
	.string "Emberkit$"

Thistlebrook_Text_Tide::
	.string "Tidepup$"

Thistlebrook_Text_Seed::
	.string "Seedrake$"

Thistlebrook_Text_Partner::
	.string "The young beast steps\n"
	.string "to your side.$"

Thistlebrook_Text_H07::
	.string "Zero, huh? Then every win\n"
	.string "I take off you counts$"

Thistlebrook_Text_H08::
	.string "double.$"

Thistlebrook_Text_H09::
	.string "Fine. I'll take this one.\n"
	.string "Try to keep up on the road.$"

Thistlebrook_Text_H10::
	.string "A wild Slimeling wandered\n"
	.string "into the yard. Good.$"

Thistlebrook_Text_H11::
	.string "I'll walk you through it.\n"
	.string "Fight, switch, or throw a$"

Thistlebrook_Text_H12::
	.string "Sigil Stone. Bonding is a\n"
	.string "request, not a grab.$"

Thistlebrook_Text_H13::
	.string "There. That is what the\n"
	.string "orb could not see.$"

Thistlebrook_Text_H14::
	.string "Your strength was never\n"
	.string "yours alone.$"

Thistlebrook_Text_H15::
	.string "Every bond you make makes\n"
	.string "you stronger. Every one.$"

Thistlebrook_Text_H16::
	.string "Not bad. If it ran, that's\n"
	.string "a Slimeling for you.$"

Thistlebrook_Text_H17::
	.string "Take these stones. And see\n"
	.string "Erin before you leave town.$"

Thistlebrook_Text_H18::
	.string "She reads brands better\n"
	.string "than kings do.$"

Thistlebrook_Text_M01::
	.string "Whoa, whoa. Another one?\n"
	.string "Did the glowing sidewalk$"

Thistlebrook_Text_M02::
	.string "get you too?$"

Thistlebrook_Text_M03::
	.string "Name's Mammoth. Like the\n"
	.string "animal. Because I'm big.$"

Thistlebrook_Text_M04::
	.string "Keep up.$"

Thistlebrook_Text_M05::
	.string "This is Nugget. He's the\n"
	.string "brains. I'm the looks.$"

Thistlebrook_Text_M06::
	.string "My skill is Hidden Item.\n"
	.string "I find stuff. That's it.$"

Thistlebrook_Text_M07::
	.string "That's the whole power.$"

Thistlebrook_Text_M08::
	.string "Here. Welcome gift. Don't\n"
	.string "make it a habit.$"

Thistlebrook_Text_M09::
	.string "That's your one, kid.\n"
	.string "I'm not a vending machine.$"

Thistlebrook_Text_M10::
	.string "Snrk. Snrk.\n"
	.string "(sneeze)$"

Thistlebrook_Text_M11::
	.string "Snrk.$"

Thistlebrook_Text_M12::
	.string "Kid. I already gave you\n"
	.string "something. Nugget, tell$"

Thistlebrook_Text_M13::
	.string "him.$"

Thistlebrook_Text_M14::
	.string "Snrk.$"

Thistlebrook_Text_M15::
	.string "In my world we have a word\n"
	.string "for people like you.$"

Thistlebrook_Text_M16::
	.string "It's 'customer service\n"
	.string "complaint.'$"

Thistlebrook_Text_M17::
	.string "I was walking my dog.\n"
	.string "Five a.m. Wearing crocs.$"

Thistlebrook_Text_M18::
	.string "Glowing circle. Crocs gone.\n"
	.string "Dog here. Me here.$"

Thistlebrook_Text_M19::
	.string "And now YOU.$"

Thistlebrook_Text_M20::
	.string "If you're waiting for a\n"
	.string "cutscene, buddy, this is$"

Thistlebrook_Text_M21::
	.string "it. This is the cutscene.$"

Thistlebrook_Text_M22::
	.string "Nugget, bite him.\n"
	.string "...Nugget. NUGGET.$"

Thistlebrook_Text_M23::
	.string "He's licking you.\n"
	.string "Traitor.$"

Thistlebrook_Text_M24::
	.string "My skill is Hidden Item.\n"
	.string "Right now the item I'm$"

Thistlebrook_Text_M25::
	.string "trying to hide is ME.\n"
	.string "From YOU.$"

Thistlebrook_Text_M26::
	.string "Okay kid, you're annoying\n"
	.string "the piss out of me.$"

Thistlebrook_Text_M27::
	.string "Here you go.$"

Thistlebrook_Text_M28::
	.string "Mammoth hands you this -\n"
	.string "the One Peace.$"

Thistlebrook_Text_M29::
	.string "It's a... straw hat?\n"
	.string "Okay.$"

Thistlebrook_Text_GateOpen::
	.string "The north gate is open.\n"
	.string "Route 1 is not in this ROM.$"

Thistlebrook_Text_W01::
	.string "Optional. Harder than the\n"
	.string "road. Come back with a Crest.$"

Thistlebrook_Text_W02::
	.string "The hole is boarded over.\n"
	.string "A Crest-shaped latch sits shut.$"
