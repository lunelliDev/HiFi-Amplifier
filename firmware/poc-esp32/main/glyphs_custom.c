/*
 * Custom glyphs (see glyphs_custom.h, SPEC.md F3 step 1).
 * Bluetooth symbol: 7 pixels wide, rows 2..12, same height as the Terminus capitals.
 * Volume bar cells (F4): 8 pixels wide, rows 3..12, full and empty.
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

static const uint8_t s_glyph_bar_full[16] = {
    0x00,  /* row  0  ........ */
    0x00,  /* row  1  ........ */
    0x00,  /* row  2  ........ */
    0xFE,  /* row  3  #######. */
    0xFE,  /* row  4  #######. */
    0xFE,  /* row  5  #######. */
    0xFE,  /* row  6  #######. */
    0xFE,  /* row  7  #######. */
    0xFE,  /* row  8  #######. */
    0xFE,  /* row  9  #######. */
    0xFE,  /* row 10  #######. */
    0xFE,  /* row 11  #######. */
    0xFE,  /* row 12  #######. */
    0x00,  /* row 13  ........ */
    0x00,  /* row 14  ........ */
    0x00,  /* row 15  ........ */
};

static const uint8_t s_glyph_bar_empty[16] = {
    0x00,  /* row  0  ........ */
    0x00,  /* row  1  ........ */
    0x00,  /* row  2  ........ */
    0xFE,  /* row  3  #######. */
    0x82,  /* row  4  #.....#. */
    0x82,  /* row  5  #.....#. */
    0x82,  /* row  6  #.....#. */
    0x82,  /* row  7  #.....#. */
    0x82,  /* row  8  #.....#. */
    0x82,  /* row  9  #.....#. */
    0x82,  /* row 10  #.....#. */
    0x82,  /* row 11  #.....#. */
    0xFE,  /* row 12  #######. */
    0x00,  /* row 13  ........ */
    0x00,  /* row 14  ........ */
    0x00,  /* row 15  ........ */
};

const uint8_t *glyphs_custom_get(char c)
{
    if (c == GLYPH_BT_CHAR) {
        return s_glyph_bt;
    }
    if (c == GLYPH_BAR_FULL_CHAR) {
        return s_glyph_bar_full;
    }
    if (c == GLYPH_BAR_EMPTY_CHAR) {
        return s_glyph_bar_empty;
    }
    return NULL;
}
