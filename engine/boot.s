; Ocean bank 0. Start like a normal CBM80 cartridge, then execute the
; copy loop from the cassette buffer so it can switch out its own ROM.
.segment "CODE"
.org $8000
.word cold,cold
.byte $c3,$c2,$cd,$38,$30
cold:
    sei
    cld
    ldx #$ff
    txs
    jsr $fda3
    jsr $fd50
    jsr $fd15
    jsr $ff5b
    sei
    lda #0
    sta $d011
    ldx #endcopy-loader-1
copy:
    lda loader,x
    sta $033c,x
    dex
    bpl copy
    jmp $033c
loader:
    lda #1
    sta $fb
    lda #8
    sta $fc
    ldx #1
bank:
    stx $de00
    lda #0
    sta $fd
    lda #$80
    sta $fe
    ldy #0
page:
    lda ($fd),y
    sta ($fb),y
    iny
    bne page
    inc $fc
    inc $fe
    lda $fe
    cmp #$a0
    bne page
    inx
    cpx #4
    bne bank
    jmp $080d
endcopy:
