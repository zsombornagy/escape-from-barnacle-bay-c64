# GNU Make 4.3 grouped targets run each multi-output generator once under -j.
.DELETE_ON_ERROR:
.DEFAULT_GOAL := barnacle.crt
BEACH ?= twilight
CONTRACTS := pipeline/contracts.py
WORLD := pipeline/world.py content/world.json content/paths.json $(CONTRACTS)
PICTURES := data/rooms.bin data/ending.bin data/fronds.bin data/island.bin \
            data/music.bin data/freq.bin data/changes.bin
SPRITES := data/hero.bin data/icons.bin data/mapchef.h
MOTION := data/motion.bin data/motion.h data/shifts.bin
ASSETS := $(PICTURES) $(SPRITES) $(MOTION) data/world.h data/story.h data/story.bin \
          data/depth.bin data/poses.h data/faces.h data/faces.bin

barnacle.crt: boot.bin engine.prg game.map $(ASSETS) pipeline/pack.py $(CONTRACTS)
	python3 -m pipeline.pack
	cartconv -q -t ocean -n "ESCAPE FROM BARNACLE BAY" -i ocean.bin -o $@

boot.bin: engine/boot.s
	cl65 -t none -o $@ $<

engine.prg game.map game.lbl &: $(wildcard engine/*.h engine/*.inc.c) engine/game.c engine/hardware.s \
        data/motion.h data/mapchef.h data/depth.bin data/world.h data/poses.h data/faces.h \
        data/story.h data/icons.bin data/music.bin data/freq.bin data/changes.bin
	cl65 -I . -t c64 -Oirs -Wl -D,__HIMEM__=32768,-D,__STACKSIZE__=1024 -m game.map -Ln game.lbl -o engine.prg engine/game.c engine/hardware.s

$(ASSETS): | data
data:
	mkdir -p $@

data/world.h: $(WORLD)
	python3 -m pipeline.world

data/story.bin data/story.h &: pipeline/story.py $(WORLD) content/game.json content/items.json content/scripts.json content/actions.json
	python3 -m pipeline.story

data/faces.h data/faces.bin &: pipeline/faces.py $(CONTRACTS)
	python3 -m pipeline.faces

$(PICTURES) &: pipeline/convert.py pipeline/ending.py pipeline/beach.py pipeline/depth.py \
        pipeline/cast.py pipeline/faces.py pipeline/jungle.py pipeline/lighting.py $(WORLD) \
        content/music.json $(wildcard content/art/*.png content/sprites/*.png)
	python3 -m pipeline.convert --beach $(BEACH)

$(SPRITES) &: pipeline/sprites.py $(CONTRACTS) content/items.json content/game.json $(wildcard content/sprites/fennimore*.png)
	python3 -m pipeline.sprites

$(MOTION) &: pipeline/motion.py $(CONTRACTS) pipeline/cast.py pipeline/jungle.py pipeline/faces.py \
        $(wildcard content/sprites/*.png) data/hero.bin data/rooms.bin data/changes.bin data/fronds.bin
	python3 -m pipeline.motion

data/depth.bin: pipeline/depth.py $(CONTRACTS)
	python3 -m pipeline.depth

data/poses.h: pipeline/animate.py $(CONTRACTS) pipeline/faces.py data/rooms.bin
	python3 -m pipeline.animate

.PHONY: assets
assets: $(ASSETS)

.PHONY: beaches check
beaches:
	python3 -m pipeline.variants

check: barnacle.crt
	python3 -O -m unittest tests.test_contracts
	python3 -m unittest tests.test_engine
	python3 -m tests.explore

.PHONY: verify
verify:
	sh tools/verify.sh

.PHONY: playtest
playtest: barnacle.crt game.lbl
	@if [ -z "$$DISPLAY" ] && command -v xvfb-run >/dev/null; then \
		GDK_GL=disable LP_NUM_THREADS=1 xvfb-run -a python3 -m tests.playtest; \
	else python3 -m tests.playtest; fi
