barnacle.crt: boot.bin engine.prg data/ending.bin data/rooms.bin data/faces.bin data/island.bin data/hero.bin data/motion.bin data/shifts.bin data/story.bin pack.py
	python3 pack.py
	cartconv -q -t ocean -n "ESCAPE FROM BARNACLE BAY" -i ocean.bin -o $@

boot.bin: engine/boot.s
	cl65 -t none -o $@ engine/boot.s

engine.prg: $(wildcard engine/*.h engine/*.inc.c) data/motion.h data/mapchef.h data/faces.h data/depth.bin data/world.h data/poses.h engine/game.c data/story.h engine/hardware.s data/icons.bin data/music.bin data/freq.bin data/changes.bin
	cl65 -I . -t c64 -Oirs -Wl -D,__HIMEM__=32768,-D,__STACKSIZE__=1024 -m game.map -Ln game.lbl -o $@ engine/game.c engine/hardware.s

data/motion.h: motion.py cast.py jungle.py faces.py content/sprites/barnaby-booted.png data/hero.bin data/rooms.bin data/changes.bin data/fronds.bin
	python3 motion.py

data/motion.bin data/shifts.bin: data/motion.h
	@test -f $@ || python3 motion.py

data/depth.bin: depth.py
	python3 depth.py

data/poses.h: animate.py faces.py data/rooms.bin
	python3 animate.py

assets:
	python3 faces.py
	python3 convert.py
	python3 sprites.py
	python3 motion.py
	python3 world.py
	python3 story.py

.PHONY: assets

.PHONY: beaches check
beaches:
	python3 variants.py

check: barnacle.crt
	python3 explore.py
