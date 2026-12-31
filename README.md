# The Colosseum

A gladiator roguelike, made as a romhack of Fire Emblem: The Sacred Stones (GBA).

You are a lesser noble enslaved by an empire, and the only way out is through the arena. Build a small team of gladiators and fight nine short bouts in front of a crowd that decides who lives. Between bouts you choose your road, your gear and what your fighters become, and every third bout is against a boss who bends the rules. Win the last one and you go free. Lose, and start again with more unlocked.

| ![A captain kneels between two burning lanes, and a menu asks whether to finish or spare them](docs/pictures/captain-kneels.png) | ![A map of the road ahead, with three first fights to choose from and a boss at the end](docs/pictures/road.png) |
|:---:|:---:|
| *The captain is beaten. Finish them, or spare them?* | *Pick your road by its arena, its rivals and its reward.* |

> **Version 1 is out.** A whole run can be played from the first bout to freedom. It is being playtested now. The art is still stand-ins from the original game, and new art comes next.

## Installation

You need your own legally obtained copy of Fire Emblem: The Sacred Stones (US).

1. Download [the-colosseum-v1.0.ups](https://github.com/t3knapp/FE_RH/releases/tag/v1.0).
2. Apply it to an unmodified copy of the game with a UPS patcher, such as [Rom Patcher JS](https://www.marcrobledo.com/RomPatcher.js/).
3. Open the patched file in a GBA emulator.

## Features

- **The crowd is a third player.** Bold play makes it roar and waiting makes it go quiet. Spend the roar on an extra move or a sure critical, or save it, because it takes a loud crowd to spare your fallen.
- **Four noble houses.** Fight almost alone, lead from the middle, feed beasts the gear you win, or live off the roar itself.
- **Weak recruits grow into monsters.** You steer them through 28 classes, scarce weapons and the pasts they share.
- **Nine bouts to freedom.** Three or four fighters on an arena that fits one screen, and a new road every run.

![Top-down sketches of ten small arenas, with pits, fire lanes, bridges, flooding floors and moving walls](docs/arena/arenas.png)

*Early arena sketches*

## Directory

| | |
|---|---|
| [Design](docs/DESIGN.md) | The whole game, and where each part stands |
| [Arena pages](docs/arena/) | One page per system: the crowd, fights, houses, classes, items, bosses |
| [Progress](docs/PROGRESS.md) | What is done and what comes next |
| [Decisions](docs/DECISIONS.md) | What was decided, when and why |
| [Sacred Stones library](docs/library/) | Stats and rules of the original game, for reference |

## A fan project

This is an unofficial, free, personal fan project. It is not affiliated with or endorsed by Nintendo or Intelligent Systems, who own Fire Emblem and its art.

## Credits

- Fire Emblem: The Sacred Stones by Nintendo and Intelligent Systems, the original game
- [The Sacred Stones decompilation](https://github.com/FireEmblemUniverse/fireemblem8u) by the Fire Emblem Universe community, which the code is written against
- [agbcc](https://github.com/pret/agbcc) by pret, the compiler
- The portraits are from the [community's free collection](https://github.com/Klokinator/FE-Repo), by Alusq, amema003, AtelierLabs, BoneManSeth, CapibaraInSpace, Citrus, claire45, Crusticus, Cygnus, darkjaden, Dave, Eden, Epicer, Fatman, Garytop, Hatsuru, Its_Just_Jay, JiroPaiPai, Kanna, LaurentLacroix, Lenh, Levin, Lonkfromcalifornia, Lord-of-Admirals, MeatofJustice, Melia, Mexicancactus2911, monk-han, Nickt, Peerless, RandomWizard, SaintRubenio, Smokeyguy77, VelvetKitsune, Wasdye, Wasspix2, XVI, Zeldacrafter, ZessDynamite and ZoramineFae. [Who made which](docs/ART.md#from-the-community-so-far)
- The new figures on the map are from the same collection, by Alusq, ArcherBias, blood, Bowgun, darkjaden, DerTheVaporeon, FEGirls, flasuban, Hypergammaspaces, L95, Leo_Link, NYZgamer3, Nuramon, Pikmin, Pushwall, Rasdel, SkidMarc25, Stormblight, StreetHero, TAS20xx, Teraspark, The_Big_Dededester, UltraFenix, VelvetKitsune and Yellowtoad, and five whose artist the collection lists as Unknown. [Who made which](docs/ART.md#figures-on-the-map)
- The new figures in battle are from the same collection, by 7743, Aruka, Author_Pendragon, BatimatheBat, Black Mage, CasualElf, CrimsonFox, Cybaster, Dejais, DerTheVaporeon, Dr0zz, Dutch Introvert, eCut, Eldritch Abomination, Epicer, Feier, flasuban, GabrielKnight, helmfried, HGS, Isaac, Itranc, Jey the Count, jj09, Kanto Emblem, knabepicer, L95, Leo_Link, Levin64, MrNight48, Mycahel, Nuramon, Obsidian Daddy, Pikmin1211, Pushwall, Ririki, RJ_Exists, Sable Mage, SaintRubenio, SALVAGED, Seliost1, Shin19, SkidMarc25, Skitty, Solum, SteamingTofu, tatata, Temp, Teraspark, The_Big_Dededester, TheBlindArcher, TytheBub, UltraFenix, UltraxBlade, VelvetKitsune, Wan, WhatIsAnAubin and ZoramineFae. [Who made which](docs/ART.md#figures-in-battle)
- The title's letters are [Cinzel](https://github.com/NDISCOVER/Cinzel) by The Cinzel Project
- [mGBA](https://mgba.io), which plays the game in our automatic tests

Developed with assistance from Claude Opus 5.6 and Claude Fable 5.2.
