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
; Sea pictures span the 2 KiB tails of three room banks. The third
; contains the last 704 bitmap bytes and both 600-byte ink planes.
.export _sea
_sea:
    sei
    tay
    lda #0
    sta $d011
    lda #$37
    sta $01
    ldx #0
    .repeat 2,i
    lda seaBanks+i,y
    sta $de00
:
    .repeat 8,j
    lda $9800+256*j,x
    sta $e000+2048*i+256*j,x
    .endrepeat
    inx
    bne :-
    .endrepeat
    lda seaBanks+2,y
    sta $de00
:
    .repeat 3,i
    lda $9800+256*i,x
    sta $f000+256*i,x
    .endrepeat
    .repeat 2,i
    lda $9ac0+256*i,x
    sta $c000+256*i,x
    lda $9d18+256*i,x
    sta $d800+256*i,x
    .endrepeat
    lda $9c18,x
    sta $c158,x
    lda $9e70,x
    sta $d958,x
    inx
    bne :-
    jmp roomReady
seaBanks: .byte 4,5,6,7,8,15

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
    ; The two single-color face sprites follow the 6000-byte picture.
    ldx #127
faces:
    lda $9770,x
    sta $c780,x
    dex
    bpl faces
roomReady:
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
    sta $dc03
    sta $dc00
    sta $d011
    sta $d020
    sta $d021
    sta $d015
    ldx #24
clear:
    sta $d400,x
    dex
    bpl clear
    ; Copy bank 0's masking tables under BASIC before switching out ROM.
    lda #$37
    sta $01
    lda #0
    sta $de00
    ldx #0
masks:
    .repeat 14,i
    lda $8100+i*256,x
    sta $a000+i*256,x
    .endrepeat
    inx
    bne masks
    ; Read through the cartridge and write to RAM at the same address.
    ldx #0
movements:
    .repeat 16,i
    lda $9000+i*256,x
    sta $9000+i*256,x
    .endrepeat
    inx
    bne movements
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
    ; Interaction poses follow the 14 walk and idle frames.
    ldx #0
actions:
    .repeat 18,i
    lda $8e00+i*256,x
    sta $ae00+i*256,x
    .endrepeat
    inx
    bne actions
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
    ; Continue the blue shirt across the sprite seam.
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
    ; Preload the text controls so the three stores fit in the border,
    ; even when the pointer sprites fetch data across the split.
    txa
    pha
    tya
    pha
    ldx #$08
    ldy #$1b
    lda #170
waitline:
    cmp $d012
    bne waitline
    ; The final bitmap fetch is at cycle 55. Allow for the polling
    ; loop's seven-cycle jitter before switching the bitmap address.
    .repeat 23
    nop
    .endrepeat
    lda #$02
    sta $d018
    sty $d011
    stx $d016
    pla
    tay
    pla
    tax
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
    jsr moveMouth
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
    cmp #8
    beq quiet
    dec delay
    bne quiet
    cmp #7
    bne beat
    lda left
    bne beat
    lda #8          ; let the last chord decay, then stay silent
    sta _song
change:
    cmp #8
    bne tune
    sta playing
    lda #0
    sta $d404
    sta $d40b
    sta $d412
quiet:
    rts
tune:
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

.export _syllables, _talking, _mouthOpen
.bss
_syllables: .res 32
_talking: .res 1
_mouthOpen: .res 1
phase: .res 1

.code
; Animate silently at 50 Hz. Each syllable lasts twelve ticks, with
; six closed ticks at the end. Punctuation holds the mouth closed.
moveMouth:
    ldx _talking
    beq doneMouth
    cpx #1
    beq nextSyllable
    dec phase
    beq nextSyllable
    lda phase
    cmp #6
    bne doneMouth
    lda #0
    sta _mouthOpen
doneMouth:
    rts
nextSyllable:
    lda _syllables-1,x
    cmp #$ff
    beq finishMouth
    sta _mouthOpen
    inc _talking
    lda #12
    sta phase
    rts
finishMouth:
    lda #0
    sta _talking
    sta _mouthOpen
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

; Clip the current four-sprite pose into unused slots 26-29 ($c680-$c77f).
; Each row index selects three keep bytes shared by the white and color planes.
.export _clipHero, _depthRows, _heroPage
.segment "RODATA"
_depthRows = $a000
keep = _depthRows + 38*74
.bss
_heroPage: .res 1
.code
_clipHero:
    sta maskRow+1
    stx maskRow+2
    lda _heroPage
    .repeat 3, col
    sta whites+2+col*18
    sta whites+11+col*18
    .endrepeat
    ldx #0
maskRow:
    ldy $ffff
whites:
    .repeat 3, col
    lda $ff00+col,x
    and keep+col*256,y
    sta $c680+col,x
    lda $ff80+col,x
    and keep+col*256,y
    sta $c700+col,x
    .endrepeat
    .assert *-whites = 54, error, "sprite read offsets changed"
    inc maskRow+1
    bne :+
    inc maskRow+2
:
    inx
    inx
    inx
    cpx #63
    bne :+
    inx
:
    cpx #127
    bne maskRow
    rts

; Reversible bitmap changes, stored as high address, low address, XOR mask.
.importzp ptr1
.export _shiftArt, _holdPose
_shiftArt:
    sta ptr1
    stx ptr1+1
    ldy #0
nextChange:
    lda (ptr1),y
    beq finished
    sta readArt+2
    sta writeArt+2
    iny
    lda (ptr1),y
    tax
    iny
readArt:
    lda $ff00,x
    eor (ptr1),y
writeArt:
    sta $ff00,x
    iny
    cpy #255
    bne nextChange
    dec ptr1
    lda ptr1
    cmp #255
    beq :+
    inc ptr1+1
:
    ldy #0
    beq nextChange
finished:
    rts

; Hold for A PAL frames, rounded to the nearest NTSC duration.
_holdPose:
    tax
    ldy $02a6
    bne waitStart
    clc
    adc #2
more:
    cmp #5
    bcc waitStart
    sbc #5
    inx
    bne more
waitStart:
    lda _frame
waitTick:
    cmp _frame
    beq waitTick
    dex
    bne waitStart
    rts
