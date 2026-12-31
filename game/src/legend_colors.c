/* What turns gold on a legend in battle: legend_look.h. A look is a row, and the build with the community's figures has
   others than the build without. Pictures of each are the way to check a change here. */

#include "legend_look.h"

#define DARKEST RGB(9, 5, 2)
#define DARK RGB(14, 8, 1)
#define BRONZE RGB(22, 14, 1)
#define GOLD RGB(29, 21, 3)
#define BRIGHT RGB(31, 26, 8)
#define PALE RGB(31, 30, 19)
#define WHITE RGB(31, 31, 27)
#define WOUND RGB(17, 6, 3)

CONST_DATA struct GoldLook gGoldLooks[] = {
    /* The original figures, and the beasts */
    {
        JOB_SWORDMASTER,
        {
            { RGB(21, 31, 31), PALE }, { RGB(16, 23, 31), BRIGHT }, { RGB(7, 12, 29), GOLD },
            { RGB(0, 0, 17), BRONZE },
        },
    },
    {
        JOB_ASSASSIN,
        {
            { RGB(24, 25, 24), BRIGHT }, { RGB(18, 19, 18), GOLD }, { RGB(20, 20, 20), GOLD },
            { RGB(15, 15, 15), BRONZE }, { RGB(9, 9, 9), DARK },
        },
    },
    {
        JOB_HERO,
        {
            { RGB(16, 31, 31), BRIGHT }, { RGB(8, 23, 31), GOLD }, { RGB(5, 11, 27), BRONZE },
        },
    },
    {
        JOB_BERSERKER,
        {
            { RGB(13, 29, 31), BRIGHT }, { RGB(11, 17, 31), GOLD }, { RGB(7, 7, 26), BRONZE },
        },
    },
    {
        JOB_WARRIOR,
        {
            { RGB(13, 29, 31), BRIGHT }, { RGB(11, 17, 31), GOLD }, { RGB(6, 6, 24), BRONZE },
        },
    },
    {
        JOB_GENERAL,
        {
            { RGB(22, 28, 30), PALE }, { RGB(15, 25, 31), BRIGHT }, { RGB(12, 18, 28), GOLD },
            { RGB(8, 11, 20), BRONZE },
        },
    },
    {
        JOB_GREAT_KNIGHT,
        {
            { RGB(25, 24, 26), BRIGHT }, { RGB(18, 18, 21), GOLD }, { RGB(12, 12, 16), BRONZE },
            { RGB(7, 7, 12), DARK }, { RGB(20, 23, 26), BRIGHT }, { RGB(11, 17, 20), GOLD },
            { RGB(5, 9, 12), DARK },
        },
    },
    {
        JOB_PALADIN,
        {
            { RGB(18, 27, 31), BRIGHT }, { RGB(17, 22, 30), GOLD }, { RGB(9, 12, 30), BRONZE },
            { RGB(8, 7, 21), DARK },
        },
    },
    {
        JOB_WYVERN_LORD,
        {
            { RGB(15, 29, 26), BRIGHT }, { RGB(9, 23, 19), GOLD }, { RGB(8, 17, 13), BRONZE },
            { RGB(5, 12, 10), DARK }, { RGB(7, 13, 28), BRONZE }, { RGB(5, 23, 31), PALE },
        },
    },
    {
        JOB_SNIPER,
        {
            { RGB(22, 31, 31), PALE }, { RGB(11, 28, 31), BRIGHT }, { RGB(10, 16, 31), GOLD },
            { RGB(7, 7, 24), BRONZE },
        },
    },
    {
        JOB_RANGER,
        {
            { RGB(16, 31, 31), PALE }, { RGB(15, 24, 31), BRIGHT }, { RGB(16, 19, 31), BRIGHT },
            { RGB(8, 13, 30), GOLD }, { RGB(10, 13, 24), BRONZE }, { RGB(4, 4, 21), DARK },
        },
    },
    {
        JOB_ROGUE,
        {
            { RGB(11, 30, 31), BRIGHT }, { RGB(11, 19, 31), GOLD }, { RGB(7, 7, 24), BRONZE },
        },
    },
    {
        JOB_SAGE,
        {
            { RGB(21, 31, 31), PALE }, { RGB(12, 27, 29), BRIGHT }, { RGB(11, 17, 31), GOLD },
            { RGB(5, 5, 22), BRONZE },
        },
    },
    {
        JOB_DRUID,
        {
            { RGB(11, 30, 31), BRIGHT }, { RGB(11, 19, 31), GOLD }, { RGB(7, 7, 24), BRONZE },
            { RGB(14, 16, 19), GOLD }, { RGB(9, 10, 12), BRONZE }, { RGB(6, 8, 10), DARK },
        },
    },
    {
        JOB_MAGE_KNIGHT,
        {
            { RGB(20, 11, 25), GOLD }, { RGB(13, 6, 18), BRONZE }, { RGB(16, 26, 30), BRIGHT },
            { RGB(11, 18, 26), GOLD }, { RGB(7, 9, 17), BRONZE },
        },
    },
    {
        JOB_BISHOP,
        {
            { RGB(16, 29, 29), PALE }, { RGB(8, 19, 31), BRIGHT }, { RGB(6, 13, 27), GOLD },
            { RGB(5, 5, 21), BRONZE },
        },
    },
    {
        JOB_VALKYRIE,
        {
            { RGB(12, 30, 31), BRIGHT }, { RGB(8, 19, 31), GOLD }, { RGB(8, 8, 28), BRONZE },
            { RGB(3, 3, 19), DARK },
        },
    },
    {
        JOB_NECROMANCER,
        {
            /* the first stays, and tells the original from the community's woman, who has the others too */
            { RGB(31, 31, 26), RGB(31, 31, 26) }, { RGB(23, 20, 23), BRIGHT }, { RGB(16, 12, 15), GOLD },
            { RGB(11, 8, 10), BRONZE }, { RGB(21, 6, 22), GOLD }, { RGB(13, 3, 14), BRONZE },
            { RGB(9, 4, 7), DARK },
        },
    },
    {
        JOB_GREAT_HOUND,
        {
            { RGB(11, 28, 18), PALE }, { RGB(8, 19, 12), BRIGHT }, { RGB(7, 11, 9), BRONZE },
            { RGB(23, 19, 23), GOLD }, { RGB(17, 11, 18), BRONZE }, { RGB(13, 6, 12), DARK },
        },
    },
    {
        JOB_GREAT_SPIDER,
        {
            { RGB(30, 16, 10), BRIGHT }, { RGB(26, 1, 1), GOLD }, { RGB(16, 0, 1), BRONZE },
            { RGB(22, 13, 20), GOLD }, { RGB(17, 7, 12), BRONZE },
        },
    },
    {
        JOB_GREAT_DEAD,
        {
            { RGB(25, 30, 18), PALE }, { RGB(23, 29, 17), BRIGHT }, { RGB(21, 27, 14), BRIGHT },
            { RGB(17, 23, 11), GOLD }, { RGB(11, 14, 8), BRONZE }, { RGB(6, 8, 5), DARK },
            { RGB(28, 17, 19), WOUND }, { RGB(23, 11, 10), DARK },
        },
    },
    {
        JOB_GREAT_BONES,
        {
            { RGB(29, 23, 31), BRIGHT }, { RGB(24, 15, 28), GOLD }, { RGB(18, 10, 21), BRONZE },
            { RGB(11, 7, 10), DARK },
        },
    },
    {
        JOB_GREAT_EYE,
        {
            { RGB(12, 26, 24), BRIGHT }, { RGB(9, 18, 19), GOLD }, { RGB(5, 10, 11), BRONZE },
        },
    },
    {
        JOB_GREAT_WINGED,
        {
            { RGB(24, 14, 23), BRIGHT }, { RGB(17, 9, 16), GOLD }, { RGB(14, 6, 14), BRONZE },
            { RGB(9, 3, 8), DARK },
        },
    },
    {
        JOB_GREAT_HORNED,
        {
            { RGB(24, 14, 23), BRIGHT }, { RGB(17, 9, 16), GOLD }, { RGB(14, 6, 14), BRONZE },
            { RGB(9, 3, 8), DARK }, { RGB(24, 21, 23), GOLD }, { RGB(18, 17, 17), BRONZE },
            { RGB(12, 11, 12), DARK },
        },
    },

    /* The community's, a man's and a woman's where they differ */
    {
        JOB_SWORDMASTER,
        {
            { RGB(10, 10, 10), GOLD }, { RGB(3, 6, 6), BRONZE }, { RGB(10, 14, 18), DARK },
            { RGB(15, 19, 23), GOLD }, { RGB(22, 26, 30), PALE }, { RGB(29, 26, 6), WHITE },
            { RGB(30, 25, 13), PALE },
        },
    },
    {
        JOB_SWORDMASTER,
        {
            { RGB(4, 10, 15), DARK }, { RGB(9, 17, 22), BRONZE }, { RGB(13, 16, 19), BRONZE },
            { RGB(18, 22, 25), GOLD }, { RGB(28, 30, 31), BRIGHT },
        },
    },
    {
        JOB_ASSASSIN,
        {
            { RGB(4, 4, 15), DARK }, { RGB(7, 7, 24), BRONZE }, { RGB(10, 16, 31), BRIGHT },
        },
    },
    {
        JOB_ASSASSIN,
        {
            { RGB(4, 6, 15), BRONZE }, { RGB(3, 14, 21), GOLD }, { RGB(2, 12, 28), BRIGHT },
            { RGB(15, 4, 19), BRONZE }, { RGB(24, 14, 25), BRIGHT },
        },
    },
    {
        JOB_HERO,
        {
            { RGB(5, 9, 13), DARK }, { RGB(5, 14, 19), BRONZE }, { RGB(4, 24, 27), BRIGHT },
        },
    },
    {
        JOB_BERSERKER,
        {
            { RGB(7, 7, 26), BRONZE }, { RGB(11, 17, 31), GOLD }, { RGB(13, 29, 31), PALE },
        },
    },
    {
        JOB_BERSERKER,
        {
            { RGB(5, 11, 20), BRONZE }, { RGB(9, 20, 25), GOLD }, { RGB(11, 27, 22), BRIGHT },
        },
    },
    {
        JOB_WARRIOR,
        {
            { RGB(11, 9, 9), DARK }, { RGB(19, 15, 15), BRONZE }, { RGB(30, 22, 22), BRIGHT },
            { RGB(6, 6, 24), BRONZE }, { RGB(11, 17, 31), GOLD }, { RGB(13, 29, 31), PALE },
        },
    },
    {
        JOB_ROGUE,
        {
            { RGB(2, 11, 21), BRONZE }, { RGB(9, 20, 30), GOLD }, { RGB(19, 29, 31), PALE },
        },
    },
    {
        JOB_SNIPER,
        {
            { RGB(7, 7, 24), BRONZE }, { RGB(10, 16, 31), GOLD }, { RGB(11, 28, 31), PALE },
        },
    },
    {
        JOB_RANGER,
        {
            { RGB(16, 7, 16), BRONZE }, { RGB(21, 13, 22), GOLD }, { RGB(4, 4, 21), BRONZE },
            { RGB(8, 13, 30), GOLD }, { RGB(15, 24, 31), PALE },
        },
    },
    {
        JOB_GENERAL,
        {
            { RGB(8, 11, 20), BRONZE }, { RGB(12, 18, 28), GOLD }, { RGB(15, 25, 31), BRIGHT },
        },
    },
    {
        JOB_GREAT_KNIGHT,
        {
            { RGB(8, 9, 12), BRONZE }, { RGB(13, 13, 17), GOLD }, { RGB(5, 7, 14), DARK },
            { RGB(6, 13, 25), BRONZE }, { RGB(5, 24, 28), BRIGHT },
        },
    },
    {
        JOB_PALADIN,
        {
            { RGB(6, 6, 12), DARK }, { RGB(9, 6, 13), DARK }, { RGB(9, 12, 17), BRONZE },
            { RGB(8, 11, 17), BRONZE }, { RGB(13, 17, 22), GOLD }, { RGB(12, 22, 23), GOLD },
            { RGB(19, 29, 29), PALE },
        },
    },
    {
        JOB_PALADIN,
        {
            { RGB(7, 7, 13), DARK }, { RGB(7, 10, 21), BRONZE }, { RGB(11, 17, 27), BRIGHT },
            { RGB(13, 8, 17), BRONZE }, { RGB(19, 15, 22), GOLD }, { RGB(25, 23, 29), PALE },
        },
    },
    {
        JOB_WYVERN_LORD,
        {
            { RGB(2, 10, 17), GOLD }, { RGB(9, 15, 25), PALE }, { RGB(4, 6, 6), DARKEST },
            { RGB(6, 9, 9), DARK }, { RGB(8, 12, 12), BRONZE }, { RGB(11, 15, 15), GOLD },
        },
    },
    {
        JOB_SAGE,
        {
            { RGB(5, 4, 20), DARK }, { RGB(8, 11, 24), BRONZE }, { RGB(12, 19, 29), GOLD },
            { RGB(31, 31, 6), WHITE },
        },
    },
    {
        JOB_DRUID,
        {
            { RGB(7, 7, 24), BRONZE }, { RGB(11, 19, 31), GOLD }, { RGB(11, 30, 31), BRIGHT },
            { RGB(6, 8, 10), DARK }, { RGB(14, 16, 19), GOLD }, { RGB(9, 10, 12), BRONZE },
            { RGB(31, 31, 6), WHITE },
        },
    },
    {
        JOB_DRUID,
        {
            { RGB(8, 8, 8), DARK }, { RGB(14, 14, 14), BRONZE }, { RGB(21, 21, 21), GOLD },
            { RGB(27, 27, 13), WHITE }, { RGB(24, 19, 8), PALE },
        },
    },
    {
        JOB_MAGE_KNIGHT,
        {
            { RGB(9, 9, 20), DARK }, { RGB(12, 16, 27), GOLD }, { RGB(18, 27, 30), PALE },
        },
    },
    {
        JOB_BISHOP,
        {
            { RGB(4, 4, 17), DARK }, { RGB(6, 13, 19), DARK }, { RGB(13, 18, 22), BRONZE },
            { RGB(21, 25, 31), BRIGHT }, { RGB(31, 31, 6), WHITE },
        },
    },
    {
        JOB_BISHOP,
        {
            { RGB(12, 5, 13), DARK }, { RGB(17, 9, 19), BRONZE }, { RGB(25, 17, 26), GOLD },
            { RGB(28, 24, 28), PALE }, { RGB(31, 31, 6), WHITE },
        },
    },
    {
        JOB_VALKYRIE,
        {
            { RGB(3, 3, 19), BRONZE }, { RGB(13, 6, 18), DARK }, { RGB(8, 13, 30), GOLD },
            { RGB(20, 11, 25), BRONZE }, { RGB(13, 25, 30), BRIGHT },
        },
    },
    {
        JOB_NECROMANCER,
        {
            { RGB(6, 8, 10), DARK }, { RGB(6, 8, 13), DARK }, { RGB(9, 11, 18), BRONZE },
            { RGB(15, 18, 25), GOLD }, { RGB(31, 31, 6), WHITE },
        },
    },
    {
        JOB_NECROMANCER,
        {
            { RGB(13, 3, 14), DARK }, { RGB(21, 6, 22), GOLD }, { RGB(9, 4, 7), DARK },
            { RGB(31, 31, 6), WHITE },
        },
    },

    /* Worn until the second class: the original's women who have other colors than the men, and the picked man for a
       class that the original only draws as a woman */
    {
        JOB_SAGE,
        {
            { RGB(13, 29, 31), BRIGHT }, { RGB(11, 17, 31), GOLD }, { RGB(5, 5, 22), BRONZE },
        },
    },
    {
        JOB_BISHOP,
        {
            { RGB(17, 29, 30), PALE }, { RGB(11, 17, 31), BRIGHT }, { RGB(6, 11, 25), GOLD },
            { RGB(4, 4, 17), BRONZE },
        },
    },
    {
        JOB_VALKYRIE,
        {
            { RGB(11, 22, 30), BRIGHT }, { RGB(4, 12, 29), GOLD }, { RGB(4, 5, 21), BRONZE },
        },
    },

    { 0 },
};
