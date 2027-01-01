---
surface: hud
mock: .snowproof/mocks/hud/airmail.html
elements:
  height: {component: rule, draws: The pointer rides on the scale. The cloud is printed in three rows of scallops}
  gas: {component: ticket, draws: The ship's envelope seen from the side, hatched as far as it is full}
  ballast: {component: ticket, draws: Eight sacks. A dropped one leaves a dashed outline}
  speed: {component: ticket, draws: Nothing. It is read as a figure}
  wind: {component: ticket, draws: "The ship from above, and an arrow in {blue} from the side the wind comes from"}
  post: {component: letter}
  tear: {component: alarm}
  sinking: {component: alarm}
  patch: {component: order}
  drop-ballast: {component: order}
  throw-line: {component: order}
  mast: {component: tag}
  news: {component: slip, draws: A round postmark with a tick}
---
# The HUD as post

The address hangs at the top like a letter held up to read. The four tickets lie at the foot, in the order the pilot's eye goes: what pushes me, how fast am I, how long can I stay up, what can I throw away.

In calm weather nothing on the screen is red but the airmail edge and the needle of the compass. When the envelope tears, two alarms drop in under the address and the gas ticket turns red with them, so the cause and the number are found together.

## Hard cases
- **Snow at noon:** paper is nearly as bright as the snow. The blue shadow and the dark type keep its edge.
- **Storm at night:** the strip is the brightest thing on screen. That is wanted: it is what the pilot has to read.
- **Long names:** "Saint Brae" sets the width of the letter. A name that is longer pushes the letter wider, up to its region.
