/*
 * Custom glyphs, kept apart from the generated Terminus table (SPEC.md, F3 step 1).
 * Same format as font8x16: 16 row bytes, bit 7 = leftmost pixel.
 * Not verified on hardware.
 */
#ifndef GLYPHS_CUSTOM_H
#define GLYPHS_CUSTOM_H

#include <stdint.h>

#define GLYPH_BT_CHAR   '\x01'   /* Bluetooth symbol */
#define GLYPH_BT_STR    "\x01"

#define GLYPH_BAR_FULL_CHAR  '\x02'   /* volume bar cell, filled (F4) */
#define GLYPH_BAR_FULL_STR   "\x02"
#define GLYPH_BAR_EMPTY_CHAR '\x03'   /* volume bar cell, empty (F4) */
#define GLYPH_BAR_EMPTY_STR  "\x03"

/* Returns the 16 row bytes of custom glyph c, or NULL if c has no custom glyph. The text
 * renderer looks here first, then in font8x16_glyph(). */
const uint8_t *glyphs_custom_get(char c);

#endif /* GLYPHS_CUSTOM_H */
