// Box.asm  (K = 23)
// While any key is pressed, draw a black box: starts at row 23,
// 20 rows tall, 16*((23 mod 4)+1) = 64 px wide (4 words) from the left edge.
// Row 23 starts at SCREEN + 32*23 = 16384 + 736 = 17120.
// When no key is pressed the same area is painted white.

(LOOP)
    @KBD
    D=M
    @BLACK
    D;JNE           // key pressed -> black
    @color
    M=0             // no key -> white
    @DRAW
    0;JMP
(BLACK)
    @color
    M=-1            // -1 = 1111111111111111
(DRAW)
    @17120          // first word of the box
    D=A
    @addr
    M=D
    @20             // 20 rows
    D=A
    @rows
    M=D
(ROW)
    @color
    D=M
    @addr
    A=M
    M=D             // word 0
    A=A+1
    M=D             // word 1
    A=A+1
    M=D             // word 2
    A=A+1
    M=D             // word 3 (4 words = 64 px)
    @32
    D=A
    @addr
    M=M+D           // next row
    @rows
    MD=M-1
    @ROW
    D;JGT
    @LOOP
    0;JMP
