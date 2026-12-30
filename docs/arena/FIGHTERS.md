# The 24 fighters

Everyone who can join a human team. Each has a name, an origin, a starting class, two [pasts](PAST_LIVES.md) and one quirk that nobody else has. How a team is put together is in [TEAM.md](TEAM.md).

**All of it is a proposal.** The design had ten names. Claude named the other 14 while building version 1, and gave everyone pasts that fit [PROGRESSION.md](PROGRESSION.md). To change anyone: `game/tables/fighters.toml` for the name and class, `game/text/fighters.txt` for the words, `game/src/quirks.c` for the quirk, `game/src/pasts.c` for the pasts.

| Name | Origin | Starts as | Pasts | Quirk | Opens |
|---|---|---|---|---|---|
| **Orsa** | Dockworker, sold for a debt. | Crusher | Sailor, Soldier | Never knocked off balance. | First run |
| **Kesh** | Fought duels on stage, for real. | Blade | Duelist, Performer | +10 critical to the unhurt. | First run |
| **Wick** | Threw knives at a blindfolded friend. | Trapper | Performer, Duelist | Hits more surely, by 15. | First run |
| **Teval** | Deserter from the legion. | Shield | Soldier, Duelist | +3 damage with no friend beside. | First run |
| **Ystra** | Trick shot from the army's own show. | Archer | Soldier, Performer | Takes weapons from 2 tiles away. | First run |
| **Sen** | Tightrope walker from a harbor. | Trapper | Performer, Sailor | Walks right through rivals. | First run |
| **Vey** | Fenced on deck in a storm. | Blade | Duelist, Sailor | Strikes twice when 3 faster. | First run |
| **Moth** | Ate fire on a pleasure boat. | Mage | Performer, Sailor | +2 damage with 5 roar or more. | First run |
| **Bram** | Tent hand who held the crowd back. | Crusher | Performer, Soldier | Hits harder in a crowd of rivals. | First run |
| **Corin** | Ship's marine, sold with the ship. | Archer | Sailor, Soldier | 2 tiles further on the first turn. | First run |
| **Berrin** | Admiral's champion, until a loss. | Shield | Sailor, Duelist | 3 less damage while unhurt. | First run |
| **Mirel** | Field surgeon who fought duels. | Surgeon | Soldier, Duelist | Healing others heals Mirel by 5. | First run |
| **Idris** | Parade guard who struck an officer. | Spear | Soldier, Performer | +4 damage to captains and bosses. | With the Spear |
| **Nettle** | Army scout, caught poaching. | Spear | Soldier, Thief | +3 damage to anyone stuck. | With the Thief |
| **Sabra** | Told fortunes, and picked pockets. | Hexer | Performer, Thief | Never takes a critical hit. | With the Hexer |
| **Rook** | Fought in pits for stolen purses. | Blade | Brawler, Thief | +2 damage when hitting back. | With the Brawler |
| **Tully** | A smith who sold swords twice. | Enchanter | Thief, Brawler | Their weapon never wears out. | With the Enchanter |
| **Quill** | Expelled for a fight in the library. | Mage | Scholar, Brawler | +2 damage per trouble on a rival. | With the Scholar |
| **Cael** | Priest who asked too many questions. | Surgeon | Priest, Scholar | First heal of a bout: +1 roar. | With the Priest |
| **Vesper** | Preached from the wrong book. | Hexer | Priest, Scholar | Rivals beside them do 2 less. | With the Priest |
| **Dunmar** | Won their freedom once. Came back. | Crusher | Brawler, Priest | Starts every bout at full health. | Win a run |
| **Marrek** | A captain once, and a chaplain. | Spear | Scholar, Priest | Friends beside them hit better. | Spare five captains |
| **Ash** | The last of three teams. | Archer | Brawler, Scholar | +2 damage per friend who fell. | Win with one left standing |
| **Lark** | Sang in temples, stole the plate. | Enchanter | Priest, Thief | Their encore costs 2 roar. | Meet three demands in a run |

## How it is dealt

- **Twelve suit the first run:** both pasts and the class are open from the start. All seven of the first starting classes are among them.
- **Eight come with the bar.** A fighter can turn up once both pasts and the class are open. So there is no list to keep.
- **Four come with a challenge,** whatever their pasts are.
- **Each of the four later pasts has five people,** which is what PROGRESSION.md asks for.
- **Quirks are small on purpose.** Classes and pasts should decide what a team is, and a quirk only who fills a place in it. They count in a run and are never doubled or shared.

## Quirks in numbers

| Who | Exactly |
|---|---|
| Kesh | +10 critical chance against a rival with full health |
| Teval, Bram | They count who stands right beside them, not on a corner |
| Moth, Nettle, Idris, Ash, Quill | The bonus is on every attack, hitting back too |
| Nettle | Stuck is held, frozen or off balance |
| Berrin | Only while at full health |
| Marrek | 10 points likelier to hit |
| Vey | Everyone else needs to be 4 faster |
| Cael | Once a bout |
| Corin | Only on the first turn of a bout |

## Captains who were spared

A captain whom you spared can turn up when you recruit: about every second roll has one, if you have spared any. They join in the class they fought in and keep their name and epithet, so they are one deed closer to becoming a legend. Their quirk is that epithet. They have two pasts like everyone. Whoever leads a kind of team that has a class of its own, such as the Giant, joins as the nearest starting class.

One who doesn't join comes back as a captain once in each later circuit. They are a little stronger then, their name on the map is green, and they owe you one: the first of yours whom they bring down lives, whatever the roar. Finish them and they are gone. Nobody comes back within the circuit where you spared them, and none of them joins a Beastmaster.
