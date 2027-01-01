---
surface: chart
mock: .snowproof/mocks/chart/airmail.html
elements:
  map: {component: sheet, draws: "Land rises out of the cloud in paper tones up to white peaks. The course is a {blue} line with a mark every five kilometres; the course being flown is dotted"}
  sack: {component: tag, draws: One tag for each town. The chosen one turns white and points at the chart}
  town: {component: card, draws: "Every town has its own stamp. The gas it needs is hatched over the gas there is; what is missing turns {red}"}
  weather: {component: slip, draws: A telegram, marked as a forecast in blue}
  choose: {component: hint}
  set-course: {component: order}
  close: {component: hint}
---
# The chart as post

A sheet pinned over the view, with a wide airmail edge. The world stays visible around it, because the ship flies on.

Left is what I owe, right is the town I am weighing, and between them lies the distance. The dashed circle shows how far the gas reaches, so a town that is too far can be seen before a single number is read.
