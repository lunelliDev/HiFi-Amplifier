/*
 * Custom glyphs (see glyphs_custom.h, SPEC.md F3 step 1).
 * Bluetooth symbol: 7 pixels wide, rows 2..12, same height as the Terminus capitals.
 * Not verified on hardware.
 */
#include <stdint.h>
#include <stddef.h>

#include "glyphs_custom.h"

static const uint8_t s_glyph_bt[16] = {
    0x00,  /* row  0  ........ */
    0x00,  /* row  1  ........ */
    0x10,  /* row  2  ...#.... */
    0x18,  /* row  3  ...##... */
    0x14,  /* row  4  ...#.#.. */
    0x92,  /* row  5  #..#..#. */
    0x54,  /* row  6  .#.#.#.. */
    0x38,  /* row  7  ..###... */
    0x54,  /* row  8  .#.#.#.. */
    0x92,  /* row  9  #..#..#. */
    0x14,  /* row 10  ...#.#.. */
    0x18,  /* row 11  ...##... */
    0x10,  /* row 12  ...#.... */
    0x00,  /* row 13  ........ */
    0x00,  /* row 14  ........ */
    0x00,  /* row 15  ........ */
};

const uint8_t *glyphs_custom_get(char c)
{
    if (c == GLYPH_BT_CHAR) {
        return s_glyph_bt;
    }
    return NULL;
}
