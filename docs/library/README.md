# Sacred Stones library

What already exists in Fire Emblem: The Sacred Stones, as a lookup for designing the arena game. Facts only, no design opinions.

| Page | What is in it |
|---|---|
| [classes.md](classes.md) | All 127 class slots: stats, growths, caps, weapons, skills, promotions, battle art, unused slots, movement |
| [stats.md](stats.md) | What each stat does, fight formulas, skills, healing, leveling, supports, save limits |
| [items.md](items.md) | All 206 item numbers: stats, prices, effects, where found, unused items |
| [enemies.md](enemies.md) | Monsters, drops, story enemies, bosses, how the original arena picks opponents |
| `data/*.json` | The same facts, one record per class, item or boss, for scripts |

## Where it comes from

- Class, item, character and battle art numbers were read out of Tyler's clean US copy (CRC32 `a47246ae`). Class and item numbers were compared with the public decompilation, `FireEmblemUniverse/fireemblem8u`, and all 5,791 matched.
- Enemy placements come from the decompilation. 4,763 of 4,966 were compared with the game file, with no differences. The rest carry no address to compare by.
- Rules and formulas come from reading the decompilation's code. They have not been tested in play.
- "Never used" and "nowhere" mean that no map, shop, chest, story event, promotion or random monster table leads to it.

The game file itself is never stored here.
