.export _setup, _rooms, _changes, _frame, _song
.segment "RODATA"
_rooms: .incbin "data/rooms.bin"
_changes: .incbin "data/changes.bin"
score:  .incbin "data/music.bin"
freq:   .incbin "data/freq.bin"
arrow:
.byte $ff,$80,$00,$ff,$80,$00,$7f,$00,$00,$3e,$00,$00,$1c,$00,$00,$08,$00,$00
waves: .byte $10,$40,$10

.bss
_frame: .res 1
_song:  .res 1
playing: .res 1
delay: .res 1
speed: .res 1
length: .res 1
left: .res 1
start: .res 2
pos: .res 2
voice: .res 1
note: .res 1
ntsc: .res 1

.code
_setup:
    sei
    lda #$7f
    sta $dc0d
    sta $dd0d
    bit $dc0d
    bit $dd0d
    lda #0
    sta $dc02
    sta $d011
    sta $d020
    sta $d021
    sta $d015
    ldx #24
clear:
    sta $d400,x
    dex
    bpl clear
    lda #$33
    sta $01
    ldx #0
copy:
    .repeat 8,i
    lda $d000+i*256,x
    sta $c800+i*256,x
    .endrepeat
    inx
    bne copy
    lda #$35
    sta $01
    lda $dd00
    and #$fc
    sta $dd00
    ldx #63
sprite:
    lda #0
    cpx #18
    bcs blank
    lda arrow,x
blank:
    sta $c400,x
    dex
    bpl sprite
    lda #16
    sta $c3f8
    lda #7
    sta $d027
    lda #$08
    sta $d403+7
    lda #$29
    sta $d405
    sta $d40c
    sta $d413
    lda #$97
    sta $d406
    sta $d414
    lda #$36
    sta $d40d
    lda #12
    sta $d418
    lda #255
    sta playing
    lda #<irq
    sta $fffe
    lda #>irq
    sta $ffff
    lda #<ignore
    sta $fffa
    lda #>ignore
    sta $fffb
    lda #252
    sta $d012
    lda #1
    sta $d019
    sta $d01a
    cli
    rts
ignore:
    rti

; Raster 163 fetches the first text row. Switch before the bad line.
irq:
    pha
    lda #1
    sta $d019
    lda $d011
    and #$20
    beq top
    ; Let the last bitmap row finish before selecting the font.
    lda #162
waitline:
    cmp $d012
    bne waitline
    .repeat 13
    nop
    .endrepeat
    lda #$02
    sta $d018
    lda #$08
    sta $d016
    lda #$1b
    sta $d011
    lda #252
    sta $d012
    pla
    rti
top:
    lda #$08
    sta $d018
    lda #$18
    sta $d016
    lda #$3b
    sta $d011
    lda #160
    sta $d012
    txa
    pha
    tya
    pha
    inc _frame
    lda _frame
    and #16
    beq :+
    lda #7
    bne setcolor
:
    lda #1
setcolor:
    sta $d027
    ; The score uses 50 ticks/sec. Skip one frame in six on NTSC.
    lda $02a6
    bne play
    inc ntsc
    lda ntsc
    cmp #6
    bne play
    lda #0
    sta ntsc
    beq restore
play:
    jsr tick
restore:
    pla
    tay
    pla
    tax
    pla
    rti

; Each tune has a frame interval, beat count, then three note IDs per beat.
tick:
    lda _song
    cmp playing
    bne change
    dec delay
    beq beat
    rts
change:
    sta playing
    tax
    lda #<score
    sta header+1
    lda #>score
    sta header+2
find:
    ldy #0
header:
    lda score,y
    cpy #0
    bne got_length
    sta speed
    iny
    bne header
got_length:
    sta length
    clc
    lda header+1
    adc #2
    sta header+1
    bcc :+
    inc header+2
:
    cpx #0
    beq found
    dex
    ldy #3
advance:
    clc
    lda header+1
    adc length
    sta header+1
    bcc :+
    inc header+2
:
    dey
    bne advance
    jmp find
found:
    lda header+1
    sta start
    lda header+2
    sta start+1
    lda #0
    sta left
beat:
    lda speed
    sta delay
    lda left
    bne next
    lda length
    sta left
    lda start
    sta pos
    lda start+1
    sta pos+1
next:
    dec left
    lda pos
    sta read+1
    lda pos+1
    sta read+2
    ldx #0
    stx voice
loop:
    ldy voice
read:
    lda score,y
    cmp #1
    beq hold
    sta note
    lda waves,y
    sta $d404,x
    lda note
    beq hold
    asl
    tay
    lda freq-4,y
    sta $d400,x
    lda freq-3,y
    sta $d401,x
    ldy voice
    lda waves,y
    ora #1
    sta $d404,x
hold:
    txa
    clc
    adc #7
    tax
    inc voice
    cpx #21
    bne loop
    clc
    lda pos
    adc #3
    sta pos
    bcc :+
    inc pos+1
:
    rts
