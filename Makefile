barnacle.crt: boot.bin engine.prg data/ending.bin data/rooms.bin data/faces.bin data/island.bin data/hero.bin data/motion.bin data/shifts.bin data/story.bin pipeline/pack.py
	python3 -m pipeline.pack
	cartconv -q -t ocean -n "ESCAPE FROM BARNACLE BAY" -i ocean.bin -o $@

boot.bin: engine/boot.s
	cl65 -t none -o $@ engine/boot.s

engine.prg: $(wildcard engine/*.h engine/*.inc.c) data/motion.h data/mapchef.h data/faces.h data/depth.bin data/world.h data/poses.h engine/game.c data/story.h engine/hardware.s data/icons.bin data/music.bin data/freq.bin data/changes.bin
	cl65 -I . -t c64 -Oirs -Wl -D,__HIMEM__=32768,-D,__STACKSIZE__=1024 -m game.map -Ln game.lbl -o $@ engine/game.c engine/hardware.s

data/motion.h: pipeline/motion.py pipeline/cast.py pipeline/jungle.py pipeline/faces.py content/sprites/barnaby-booted.png data/hero.bin data/rooms.bin data/changes.bin data/fronds.bin
	python3 -m pipeline.motion

data/motion.bin data/shifts.bin: data/motion.h
	@test -f $@ || python3 -m pipeline.motion

data/depth.bin: pipeline/depth.py
	python3 -m pipeline.depth

data/poses.h: pipeline/animate.py pipeline/faces.py data/rooms.bin
	python3 -m pipeline.animate

assets:
	python3 -m pipeline.faces
	python3 -m pipeline.convert
	python3 -m pipeline.sprites
	python3 -m pipeline.motion
	python3 -m pipeline.world
	python3 -m pipeline.story

.PHONY: assets

.PHONY: beaches check
beaches:
	python3 -m pipeline.variants

check: barnacle.crt
	python3 -m tests.explore

.PHONY: verify
verify:
	sh tools/verify.sh

.PHONY: playtest
playtest:
	@if [ -z "$$DISPLAY" ] && command -v xvfb-run >/dev/null; then \
		GDK_GL=disable LP_NUM_THREADS=1 xvfb-run -a python3 -m tests.playtest; \
	else python3 -m tests.playtest; fi
