# Baby Sea Turtle Protection Party

A browser game. You are a park ranger with a broom. Get the baby sea turtles from the nest to the sea.

Play: https://zachjustice.github.io/BabySeaTurtleProtectionParty/

## Controls

- WASD: move
- Mouse: aim
- Click: swat
- Hold click, then release: heavy hit
- Esc: pause

## Run it locally

Serve the folder and open http://localhost:8000. There is no build step.

    python3 -m http.server

## Files

- `js/sim.js`: game rules and balance settings
- `js/view.js`: drawing and animation
- `js/pose.js`: character rigs
- `js/people.js`: how the ranger and teenagers move
- `js/main.js`: input and screens
- `js/sound.js`: sounds
- `models/`: 3D models (glTF, stored as JSON)
- `lib/`: Three.js 0.180
- `fonts/`: Bagel Fat One and Grandstander
- `tools/`: simulated players for checking difficulty. Run `node tools/tune.mjs 100`.
