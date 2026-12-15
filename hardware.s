.export _setup, _loadRoom, _changes, _frame, _song
.segment "RODATA"
_icons: .incbin "data/icons.bin"
.export _icons
_changes: .incbin "data/changes.bin"
score:  .incbin "data/music.bin"
freq:   .incbin "data/freq.bin"
cursor:
    .repeat 2, shadow
        .repeat 21, row
            .if (row>=2 && row<=6) || (row>=10 && row<=14)
                .byte $00,$80,$00
            .elseif row=8
                .byte $7e,$3f,$00
            .else
                .byte 0,0,0
            .endif
        .endrepeat
        .byte 0
    .endrepeat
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
; Transfer the selected bank straight to VIC memory. Writes to $e000
; reach RAM beneath the KERNAL. The final 64 bytes of bitmap padding
; stop immediately before the first sprite. Overlap the last screen
; and color pages so the text rows and sprite pointers stay intact.
_loadRoom:
    sei
    clc
    adc #4
    sta $de00
    lda #0
    sta $d011
    lda #$37
    sta $01
    ldx #0
fetch:
    .repeat 19,i
    lda $8000+256*i,x
    sta $e000+256*i,x
    .endrepeat
    .repeat 2,i
    lda $92c0+256*i,x
    sta $c000+256*i,x
    lda $9518+256*i,x
    sta $d800+256*i,x
    .endrepeat
    lda $9418,x
    sta $c158,x
    lda $9670,x
    sta $d958,x
    inx
    beq :+
    jmp fetch
:
    lda #$35
    sta $01
    lda #252
    sta $d012
    lda #1
    sta $d019
    cli
    rts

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
    ; Bank 9 holds the walk cycle. Write under the KERNAL before enabling IRQs.
    lda #9
    sta $de00
    lda #$37
    sta $01
    ldx #0
poses:
    .repeat 12,i
    lda $8000+i*256,x
    sta $f300+i*256,x
    .endrepeat
    lda $8c00,x
    sta $c400,x
    lda $8d00,x
    sta $c500,x
    inx
    bne poses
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
    ldx #127
sprite:
    lda cursor,x
    sta $c600,x
    dex
    bpl sprite
    lda #24
    sta $c3f8
    lda #25
    sta $c3f9
    lda #0
    sta $d028
    sta $d017
    sta $d01d
    sta $d01b
    lda #1
    sta $d029
    sta $d02a
    lda #6
    sta $d02b
    lda #9
    sta $d02c
    lda #0
    sta $d025
    lda #10
    sta $d026
    lda #%00110000
    sta $d01c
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

; Raster 171 fetches the first text row. Switch before the bad line.
irq:
    pha
    lda #1
    sta $d019
    lda $d011
    and #$20
    beq top
    ; Let the last bitmap row finish before selecting the font.
    lda #170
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
    lda #167
    sta $d012
    txa
    pha
    tya
    pha
    inc _frame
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
    jsr chatter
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
    ; Keep track of the melody while the speaker borrows voice three.
    cpx #14
    bne playNote
    sta melody
    lda borrowed
    bne hold
playNote:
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

; Present all ten rows after the frame interrupt. Even with sprite DMA
; the 800 bytes finish copying before the VIC fetches the next text row.
.export _showPanel
_showPanel:
    lda _frame
:
    cmp _frame
    beq :-
    ldx #99
:
    .repeat 4,i
    lda $7000+600+100*i,x
    sta $c000+600+100*i,x
    lda $7400+600+100*i,x
    sta $d800+600+100*i,x
    .endrepeat
    dex
    bpl :-
    rts

.export _syllables, _talking, _chirping
.bss
_syllables: .res 32
_talking: .res 1
_chirping: .res 1
borrowed: .res 1
melody: .res 1
phase: .res 1

.code
; The main loop publishes a one-based cursor only after filling the phrase.
; Zero pitch is a punctuation pause. $ff ends the line.
chatter:
    ldx _talking
    beq quiet
    cpx #1
    bne advanceSpeech
    stx borrowed
    lda #$10
    sta $d412
    lda #$02
    sta $d413
    lda #$53
    sta $d414
    lda #$06
    sta $d411
    lda #0
    sta $d40e
    sta phase
    inc _talking
    rts
advanceSpeech:
    lda phase
    beq chirp
    dec phase
    lda phase
    cmp #1
    bne doneSpeech
    lda #0
    sta _chirping
    lda #$40
    sta $d412
doneSpeech:
    rts
chirp:
    lda _syllables-2,x
    cmp #$ff
    beq finish
    tax
    beq pause
    stx _chirping
    stx $d40f
    lda #$41
    sta $d412
pause:
    inc _talking
    lda #4
    sta phase
    rts
finish:
    lda #0
    sta _talking
quiet:
    lda borrowed
    beq doneSpeech
    lda #0
    sta borrowed
    lda #$10
    sta $d412
    lda #$29
    sta $d413
    lda #$97
    sta $d414
    lda melody
    beq doneSpeech
    asl
    tay
    lda freq-4,y
    sta $d40e
    lda freq-3,y
    sta $d40f
    lda #$11
    sta $d412
    rts

; Read one byte from the virtual story address in AX. Mask interrupts only
; while the KERNAL is mapped in place of our RAM vectors.
.export _storyByte
_storyByte:
    sta fetchByte+1
    txa
    and #31
    ora #$80
    sta fetchByte+2
    txa
    lsr
    lsr
    lsr
    lsr
    lsr
    clc
    adc #10
    sta $de00
    sei
    lda #$37
    sta $01
fetchByte:
    lda $8000
    ldx #$35
    stx $01
    cli
    ldx #0
    rts
