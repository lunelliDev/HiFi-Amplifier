/*
 * Built-in 8 x 16 font (Terminus Font, bold), printable ASCII 0x20..0x7E.
 * Source, copyright and licence: see the header of font8x16.c and licenses/.
 * SPEC.md, F2 rev. 1.
 * Not verified on hardware.
 */
#ifndef FONT8X16_H
#define FONT8X16_H

#include <stdint.h>

#define FONT8X16_GLYPH_W   8
#define FONT8X16_GLYPH_H   16

/* Returns the 16 row bytes of character c (bit 7 = leftmost pixel, byte 0 = top row).
 * Characters outside 0x20..0x7E return the glyph of '?'. */
const uint8_t *font8x16_glyph(char c);

#endif /* FONT8X16_H */
