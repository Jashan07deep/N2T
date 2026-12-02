// Box.asm - draws a black box while any key is pressed.
//
// K = 46: the box starts at row 46, is 20 rows tall and
//         16 * ((46 mod 4) + 1) = 48 pixels (3 words) wide, from the left edge.
// Screen: one row = 32 words, so row r starts at SCREEN + 32*r.

(LOOP)
    // color = -1 (black) if a key is pressed, otherwise 0 (white)
    @color
    M=0
    @KBD
    D=M
    @DRAW
    D;JEQ
    @color
    M=-1

(DRAW)
    // addr = first word of row 46 = SCREEN + 32*46 = 16384 + 1472
    @SCREEN
    D=A
    @1472
    D=D+A
    @addr
    M=D
    // rows = 20
    @20
    D=A
    @rows
    M=D

(ROW)
    // cols = 3 words per row
    @3
    D=A
    @cols
    M=D

(COL)
    // RAM[addr] = color, then move to the next word
    @color
    D=M
    @addr
    A=M
    M=D
    @addr
    M=M+1
    // more words in this row?
    @cols
    MD=M-1
    @COL
    D;JGT

    // go to the start of the next row: skip the other 32 - 3 = 29 words
    @29
    D=A
    @addr
    M=D+M
    // more rows?
    @rows
    MD=M-1
    @ROW
    D;JGT

    @LOOP
    0;JMP
