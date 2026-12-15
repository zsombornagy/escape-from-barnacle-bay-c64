barnacle.prg: game.c hardware.s data/rooms.bin data/music.bin data/freq.bin data/changes.bin
	cl65 -t c64 -Oirs -Wl -D,__HIMEM__=49152,-D,__STACKSIZE__=512 -m game.map -Ln game.lbl -o $@ game.c hardware.s

assets:
	python3 convert.py

.PHONY: assets
