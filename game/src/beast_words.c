/* What the pages say about beasts. The words are in text/beasts.txt. */

#include "beasts.h"
#include "page.h"
#include "fontgrp.h"

static CONST_DATA struct
{
    u16 name;
    u16 power[2];
    u16 legend[2];
    u16 brief; /* its name and what it does, on one line */
} sForms[FORM_END] = {
    [FORM_BRUTE] = { MSG_FORM_BRUTE, { MSG_FORM_BRUTE_A, 0 }, { MSG_FORM_BRUTE_LEGEND_A, 0 }, MSG_FORM_BRUTE_SHORT },
    [FORM_SHELLCRACKER] = { MSG_FORM_SHELLCRACKER, { MSG_FORM_SHELLCRACKER_A, MSG_FORM_SHELLCRACKER_B }, { MSG_FORM_SHELLCRACKER_LEGEND_A, MSG_FORM_SHELLCRACKER_LEGEND_B }, MSG_FORM_SHELLCRACKER_SHORT },
    [FORM_PINNER] = { MSG_FORM_PINNER, { MSG_FORM_PINNER_A, MSG_FORM_PINNER_B }, { MSG_FORM_PINNER_LEGEND_A, MSG_FORM_PINNER_LEGEND_B }, MSG_FORM_PINNER_SHORT },
    [FORM_FRENZIED] = { MSG_FORM_FRENZIED, { MSG_FORM_FRENZIED_A, MSG_FORM_FRENZIED_B }, { MSG_FORM_FRENZIED_LEGEND_A, MSG_FORM_FRENZIED_LEGEND_B }, MSG_FORM_FRENZIED_SHORT },
    [FORM_SPITTER] = { MSG_FORM_SPITTER, { MSG_FORM_SPITTER_A, MSG_FORM_SPITTER_B }, { MSG_FORM_SPITTER_LEGEND_A, MSG_FORM_SPITTER_LEGEND_B }, MSG_FORM_SPITTER_SHORT },
    [FORM_TURNCOAT] = { MSG_FORM_TURNCOAT, { MSG_FORM_TURNCOAT_A, MSG_FORM_TURNCOAT_B }, { MSG_FORM_TURNCOAT_LEGEND_A, MSG_FORM_TURNCOAT_LEGEND_B }, MSG_FORM_TURNCOAT_SHORT },
    [FORM_NASTY] = { MSG_FORM_NASTY, { MSG_FORM_NASTY_A, MSG_FORM_NASTY_B }, { MSG_FORM_NASTY_LEGEND_A, MSG_FORM_NASTY_LEGEND_B }, MSG_FORM_NASTY_SHORT },
    [FORM_RUNED] = { MSG_FORM_RUNED, { MSG_FORM_RUNED_A, MSG_FORM_RUNED_B }, { MSG_FORM_RUNED_LEGEND_A, 0 }, MSG_FORM_RUNED_SHORT },
    [FORM_LEECH] = { MSG_FORM_LEECH, { MSG_FORM_LEECH_A, MSG_FORM_LEECH_B }, { MSG_FORM_LEECH_LEGEND_A, MSG_FORM_LEECH_LEGEND_B }, MSG_FORM_LEECH_SHORT },
};

int Form_Message(int form)
{
    return sForms[form].name;
}

void Form_Name(int form)
{
    Say(sForms[form].name);
}

void Form_SayShort(int form)
{
    Say(sForms[form].brief);
}

void Form_Say(int form, bool asLegend)
{
    const u16 * lines = asLegend ? sForms[form].legend : sForms[form].power;
    int i;

    for (i = 0; i < 2; i++)
        if (lines[i] != 0)
        {
            SayLine(i);
            Say(lines[i]);
        }
}

void Beast_SayBelly(const struct Mate * mate)
{
    int i;

    Say(MSG_BELLY);

    if (Beast_Ate(mate, 0) == FORM_NONE)
        Say(MSG_BELLY_EMPTY);

    for (i = 0; i < BELLY; i++)
        if (Beast_Ate(mate, i) != FORM_NONE)
        {
            if (i != 0)
                Say(MSG_BELLY_AND);
            if (Beast_Ate(mate, i) == Beast_Form(mate, 0) || Beast_Ate(mate, i) == Beast_Form(mate, 1))
                SayColor(TEXT_COLOR_SYSTEM_GREEN);
            Form_Name(Beast_Ate(mate, i));
            SayColor(TEXT_COLOR_SYSTEM_WHITE);
        }
}
