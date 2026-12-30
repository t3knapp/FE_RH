/* What can be read in a fight, behind one command of the map's menu: the rules, the classes ahead, and the team. The
   rules are short on purpose. Their words are in text/guide.txt, and docs/DESIGN.md has the whole of them. */

#include "classes.h"
#include "builds.h"
#include "page.h"
#include "patrons.h"
#include "power_words.h"
#include "bm.h"
#include "bmudisp.h"
#include "hardware.h"
#include "uimenu.h"

struct Topic
{
    u16 name;
    u16 about; /* two lines */
};

struct Rule
{
    u16 name;
    u16 about;
    u8 count;
    const struct Topic * topics; /* NULL for the list of the classes */
};

static CONST_DATA struct Topic sRoar[] = {
    { MSG_RULE_ROAR_1, MSG_RULE_ROAR_1_ABOUT },
    { MSG_RULE_ROAR_2, MSG_RULE_ROAR_2_ABOUT },
    { MSG_RULE_ROAR_3, MSG_RULE_ROAR_3_ABOUT },
    { MSG_RULE_ROAR_4, MSG_RULE_ROAR_4_ABOUT },
    { MSG_RULE_ROAR_5, MSG_RULE_ROAR_5_ABOUT },
    { MSG_RULE_ROAR_6, MSG_RULE_ROAR_6_ABOUT },
    { MSG_RULE_ROAR_7, MSG_RULE_ROAR_7_ABOUT },
};

static CONST_DATA struct Topic sSpend[] = {
    { MSG_RULE_SPEND_1, MSG_RULE_SPEND_1_ABOUT },
    { MSG_RULE_SPEND_2, MSG_RULE_SPEND_2_ABOUT },
    { MSG_RULE_SPEND_3, MSG_RULE_SPEND_3_ABOUT },
};

static CONST_DATA struct Topic sFall[] = {
    { MSG_RULE_FALL_1, MSG_RULE_FALL_1_ABOUT },
    { MSG_RULE_FALL_2, MSG_RULE_FALL_2_ABOUT },
    { MSG_RULE_FALL_3, MSG_RULE_FALL_3_ABOUT },
};

static CONST_DATA struct Topic sHits[] = {
    { MSG_RULE_HITS_1, MSG_RULE_HITS_1_ABOUT },
    { MSG_RULE_HITS_2, MSG_RULE_HITS_2_ABOUT },
    { MSG_RULE_HITS_3, MSG_RULE_HITS_3_ABOUT },
    { MSG_RULE_HITS_4, MSG_RULE_HITS_4_ABOUT },
};

static CONST_DATA struct Topic sBalance[] = {
    { MSG_RULE_BALANCE_1, MSG_RULE_BALANCE_1_ABOUT },
    { MSG_RULE_BALANCE_2, MSG_RULE_BALANCE_2_ABOUT },
    { MSG_RULE_BALANCE_3, MSG_RULE_BALANCE_3_ABOUT },
};

static CONST_DATA struct Topic sBrace[] = {
    { MSG_RULE_BRACE_1, MSG_RULE_BRACE_1_ABOUT },
};

static CONST_DATA struct Topic sTroubles[] = {
    { MSG_RULE_TROUBLES_1, MSG_RULE_TROUBLES_1_ABOUT },
    { MSG_RULE_TROUBLES_2, MSG_RULE_TROUBLES_2_ABOUT },
    { MSG_RULE_TROUBLES_3, MSG_RULE_TROUBLES_3_ABOUT },
    { MSG_RULE_TROUBLES_4, MSG_RULE_TROUBLES_4_ABOUT },
    { MSG_RULE_TROUBLES_5, MSG_RULE_TROUBLES_5_ABOUT },
    { MSG_RULE_TROUBLES_6, MSG_RULE_TROUBLES_6_ABOUT },
    { MSG_RULE_TROUBLES_7, MSG_RULE_TROUBLES_7_ABOUT },
    { MSG_RULE_TROUBLES_8, MSG_RULE_TROUBLES_8_ABOUT },
    { MSG_RULE_TROUBLES_9, MSG_RULE_TROUBLES_9_ABOUT },
    { MSG_RULE_TROUBLES_10, MSG_RULE_TROUBLES_10_ABOUT },
};

static CONST_DATA struct Topic sTricks[] = {
    { MSG_RULE_TRICKS_1, MSG_RULE_TRICKS_1_ABOUT },
    { MSG_RULE_TRICKS_2, MSG_RULE_TRICKS_2_ABOUT },
    { MSG_RULE_TRICKS_3, MSG_RULE_TRICKS_3_ABOUT },
    { MSG_RULE_TRICKS_4, MSG_RULE_TRICKS_4_ABOUT },
};

static CONST_DATA struct Topic sSand[] = {
    { MSG_RULE_SAND_1, MSG_RULE_SAND_1_ABOUT },
    { MSG_RULE_SAND_2, MSG_RULE_SAND_2_ABOUT },
    { MSG_RULE_SAND_3, MSG_RULE_SAND_3_ABOUT },
};

static CONST_DATA struct Topic sGround[] = {
    { MSG_RULE_GROUND_1, MSG_RULE_GROUND_1_ABOUT },
    { MSG_RULE_GROUND_2, MSG_RULE_GROUND_2_ABOUT },
    { MSG_RULE_GROUND_3, MSG_RULE_GROUND_3_ABOUT },
};

static CONST_DATA struct Topic sCaptains[] = {
    { MSG_RULE_CAPTAINS_1, MSG_RULE_CAPTAINS_1_ABOUT },
    { MSG_RULE_CAPTAINS_2, MSG_RULE_CAPTAINS_2_ABOUT },
    { MSG_RULE_CAPTAINS_3, MSG_RULE_CAPTAINS_3_ABOUT },
};

static CONST_DATA struct Topic sBouts[] = {
    { MSG_RULE_BOUTS_1, MSG_RULE_BOUTS_1_ABOUT },
    { MSG_RULE_BOUTS_2, MSG_RULE_BOUTS_2_ABOUT },
    { MSG_RULE_BOUTS_3, MSG_RULE_BOUTS_3_ABOUT },
    { MSG_RULE_BOUTS_4, MSG_RULE_BOUTS_4_ABOUT },
};

static CONST_DATA struct Topic sNames[] = {
    { MSG_RULE_NAMES_1, MSG_RULE_NAMES_1_ABOUT },
    { MSG_RULE_NAMES_2, MSG_RULE_NAMES_2_ABOUT },
    { MSG_RULE_NAMES_3, MSG_RULE_NAMES_3_ABOUT },
};

static CONST_DATA struct Topic sGrowth[] = {
    { MSG_RULE_GROWTH_1, MSG_RULE_GROWTH_1_ABOUT },
    { MSG_RULE_GROWTH_2, MSG_RULE_GROWTH_2_ABOUT },
    { MSG_RULE_GROWTH_3, MSG_RULE_GROWTH_3_ABOUT },
};

static CONST_DATA struct Topic sPatrons[] = {
    { MSG_RULE_PATRONS_1, MSG_RULE_PATRONS_1_ABOUT },
    { MSG_RULE_PATRONS_2, MSG_RULE_PATRONS_2_ABOUT },
    { MSG_RULE_PATRONS_3, MSG_RULE_PATRONS_3_ABOUT },
};

static CONST_DATA struct Topic sHands[] = {
    { MSG_RULE_HANDS_1, MSG_RULE_HANDS_1_ABOUT },
    { MSG_RULE_HANDS_2, MSG_RULE_HANDS_2_ABOUT },
    { MSG_RULE_HANDS_3, MSG_RULE_HANDS_3_ABOUT },
};

static CONST_DATA struct Topic sArenas[] = {
    { MSG_RULE_ARENAS_1, MSG_RULE_ARENAS_1_ABOUT },
    { MSG_RULE_ARENAS_2, MSG_RULE_ARENAS_2_ABOUT },
    { MSG_RULE_ARENAS_3, MSG_RULE_ARENAS_3_ABOUT },
    { MSG_RULE_ARENAS_4, MSG_RULE_ARENAS_4_ABOUT },
    { MSG_RULE_ARENAS_5, MSG_RULE_ARENAS_5_ABOUT },
};

static CONST_DATA struct Topic sHouses[] = {
    { MSG_RULE_HOUSES_1, MSG_RULE_HOUSES_1_ABOUT },
    { MSG_RULE_HOUSES_2, MSG_RULE_HOUSES_2_ABOUT },
    { MSG_RULE_HOUSES_3, MSG_RULE_HOUSES_3_ABOUT },
    { MSG_RULE_HOUSES_4, MSG_RULE_HOUSES_4_ABOUT },
};

static CONST_DATA struct Topic sBeasts[] = {
    { MSG_RULE_BEASTS_1, MSG_RULE_BEASTS_1_ABOUT },
    { MSG_RULE_BEASTS_2, MSG_RULE_BEASTS_2_ABOUT },
    { MSG_RULE_BEASTS_3, MSG_RULE_BEASTS_3_ABOUT },
    { MSG_RULE_BEASTS_4, MSG_RULE_BEASTS_4_ABOUT },
    { MSG_RULE_BEASTS_5, MSG_RULE_BEASTS_5_ABOUT },
};

static CONST_DATA struct Topic sBosses[] = {
    { MSG_RULE_BOSSES_1, MSG_RULE_BOSSES_1_ABOUT },
    { MSG_RULE_BOSSES_2, MSG_RULE_BOSSES_2_ABOUT },
    { MSG_RULE_BOSSES_3, MSG_RULE_BOSSES_3_ABOUT },
    { MSG_RULE_BOSSES_4, MSG_RULE_BOSSES_4_ABOUT },
    { MSG_RULE_BOSSES_5, MSG_RULE_BOSSES_5_ABOUT },
    { MSG_RULE_BOSSES_6, MSG_RULE_BOSSES_6_ABOUT },
};

static CONST_DATA struct Rule sRules[] = {
    { MSG_RULE_ROAR, MSG_RULE_ROAR_ABOUT, ARRAY_COUNT(sRoar), sRoar },
    { MSG_RULE_SPEND, MSG_RULE_SPEND_ABOUT, ARRAY_COUNT(sSpend), sSpend },
    { MSG_RULE_FALL, MSG_RULE_FALL_ABOUT, ARRAY_COUNT(sFall), sFall },
    { MSG_RULE_HITS, MSG_RULE_HITS_ABOUT, ARRAY_COUNT(sHits), sHits },
    { MSG_RULE_BALANCE, MSG_RULE_BALANCE_ABOUT, ARRAY_COUNT(sBalance), sBalance },
    { MSG_RULE_BRACE, MSG_RULE_BRACE_ABOUT, ARRAY_COUNT(sBrace), sBrace },
    { MSG_RULE_TROUBLES, MSG_RULE_TROUBLES_ABOUT, ARRAY_COUNT(sTroubles), sTroubles },
    { MSG_RULE_TRICKS, MSG_RULE_TRICKS_ABOUT, ARRAY_COUNT(sTricks), sTricks },
    { MSG_RULE_SAND, MSG_RULE_SAND_ABOUT, ARRAY_COUNT(sSand), sSand },
    { MSG_RULE_HANDS, MSG_RULE_HANDS_ABOUT, ARRAY_COUNT(sHands), sHands },
    { MSG_RULE_GROUND, MSG_RULE_GROUND_ABOUT, ARRAY_COUNT(sGround), sGround },
    { MSG_RULE_ARENAS, MSG_RULE_ARENAS_ABOUT, ARRAY_COUNT(sArenas), sArenas },
    { MSG_RULE_CAPTAINS, MSG_RULE_CAPTAINS_ABOUT, ARRAY_COUNT(sCaptains), sCaptains },
    { MSG_RULE_BOUTS, MSG_RULE_BOUTS_ABOUT, ARRAY_COUNT(sBouts), sBouts },
    { MSG_RULE_BOSSES, MSG_RULE_BOSSES_ABOUT, ARRAY_COUNT(sBosses), sBosses },
    { MSG_RULE_HOUSES, MSG_RULE_HOUSES_ABOUT, ARRAY_COUNT(sHouses), sHouses },
    { MSG_RULE_BEASTS, MSG_RULE_BEASTS_ABOUT, ARRAY_COUNT(sBeasts), sBeasts },
    { MSG_RULE_NAMES, MSG_RULE_NAMES_ABOUT, ARRAY_COUNT(sNames), sNames },
    { MSG_RULE_GROWTH, MSG_RULE_GROWTH_ABOUT, ARRAY_COUNT(sGrowth), sGrowth },
    { MSG_RULE_PATRONS, MSG_RULE_PATRONS_ABOUT, ARRAY_COUNT(sPatrons), sPatrons },
    { MSG_RULE_POWERS, MSG_RULE_POWERS_ABOUT, 28, NULL },
};

static void SayBoth(int message)
{
    Say(message);
    SayLine(1);
    SaySecond(message);
}

static int Nothing_Picked(ProcPtr proc, int row)
{
    return PAGE_REFUSES;
}

/* ---------------------------------------------------------------- one rule */

SCRATCH_DATA static u8 sRule = 0;

static void Topic_Title(void)
{
    Say(sRules[sRule].name);
}

static int Topic_Count(void)
{
    return sRules[sRule].count;
}

/* Those one starts as, and behind them the others */
static int JobAt(int row)
{
    return row < STARTING_JOBS ? gPaths[row].from : gGains[row - STARTING_JOBS].job;
}

static void Topic_Row(int row)
{
    const struct Topic * topics = sRules[sRule].topics;

    Say(topics != NULL ? topics[row].name : GetClassData(JobAt(row))->nameTextId);
}

static void Topic_About(int row)
{
    const struct Topic * topics = sRules[sRule].topics;

    if (topics != NULL)
        SayBoth(topics[row].about);
    else
        Power_Say(JobAt(row), FALSE);
}

static CONST_DATA struct Page sPageTopic = {
    .sayTitle = Topic_Title,
    .count = Topic_Count,
    .row = Topic_Row,
    .about = Topic_About,
    .pick = Nothing_Picked,
    .back = Page_CloseAlways,
};

/* ---------------------------------------------------------------- all of them */

static int Rules_Count(void)
{
    return ARRAY_COUNT(sRules);
}

static void Rules_Row(int row)
{
    Say(sRules[row].name);
}

static void Rules_About(int row)
{
    SayBoth(sRules[row].about);
}

static int Rules_Pick(ProcPtr proc, int row)
{
    sRule = row;
    Page_Open(&sPageTopic, proc);
    return PAGE_STAYS;
}

static CONST_DATA struct Page sPageRules = {
    .title = MSG_RULES_TITLE,
    .count = Rules_Count,
    .row = Rules_Row,
    .about = Rules_About,
    .pick = Rules_Pick,
    .back = Page_CloseAlways,
};

static void Rules_Open(ProcPtr proc)
{
    Page_Open(&sPageRules, proc);
}

static u8 Rules_Chosen(struct MenuProc * menu, struct MenuItemProc * item)
{
    return Page_FromMap(Rules_Open);
}

/* ---------------------------------------------------------------- the menu */

static CONST_DATA struct MenuItemDef sGuideRows[] = {
    { .name = " Rules", .helpMsgId = MSG_RULES_HELP, .isAvailable = MenuAlwaysEnabled, .onSelected = Rules_Chosen },
    { .name = " Classes", .helpMsgId = MSG_AHEAD_HELP, .isAvailable = Ahead_IsAvailable, .onSelected = Ahead_Chosen },
    { .name = " Team", .helpMsgId = MSG_TEAM_HELP, .isAvailable = MenuAlwaysEnabled, .onSelected = Team_Chosen },
    { .name = " Deal", .helpMsgId = MSG_DEAL_HELP, .isAvailable = Deal_IsAvailable, .onSelected = Deal_Chosen },
    { 0 },
};

static CONST_DATA struct MenuDef sGuideMenu = {
    .rect = { 1, 3, 8, 0 },
    .menuItems = sGuideRows,
    .onBPress = MenuCancelSelect,
    .onRPress = MenuAutoHelpBoxSelect,
    .onHelpBox = MenuStdHelpBox,
};

void ClearBg0Bg1(void);

static u8 Guide_Chosen(struct MenuProc * menu, struct MenuItemProc * item)
{
    ClearBg0Bg1();
    StartOrphanMenuAdjusted(&sGuideMenu, gBmSt.cursorTarget.x - gBmSt.camera.x, 1, 21);
    return MENU_ACT_SKIPCURSOR | MENU_ACT_END | MENU_ACT_SND6A;
}

CONST_DATA struct MenuItemDef gGuideCommand = {
    .name = " Guide",
    .helpMsgId = MSG_GUIDE_HELP,
    .isAvailable = MenuAlwaysEnabled,
    .onSelected = Guide_Chosen,
};
