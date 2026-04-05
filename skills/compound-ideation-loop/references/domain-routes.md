# Domain Routes

The core loop is general-purpose.
Use these specialized routes only when the user intent is clearly domain-shaped after the problem is already framed.

- `startup-opportunity-framer`
  - for venture ideas, business opportunities, wedge discovery, GTM hypotheses
- `content-angle-forger`
  - for blog posts, newsletters, social threads, essays, editorial framing
- `product-concept-evolver`
  - for product concepts, AI features, workflows, experience design

Recommended chaining:

- general: `ideation-intake` -> `problem-axis-decomposer` -> `assumption-inverter` -> `anomaly-seed-hunter` -> `divergence-lens-explorer` -> `idea-clusterer` -> `triz-tradeoff-finder` -> `compound-synthesis`
- startup: `ideation-intake` -> `startup-opportunity-framer` -> `problem-axis-decomposer` -> `triz-tradeoff-finder` -> `compound-synthesis`
- content: `ideation-intake` -> `content-angle-forger` -> `idea-clusterer` -> `specificity-distiller` -> `compound-synthesis`
- product: `ideation-intake` -> `product-concept-evolver` -> `problem-axis-decomposer` -> `triz-tradeoff-finder` -> `compound-synthesis`

Selection rule:

- if the user brings a phenomenon or problem, stay on the general route first
- if the user already knows the domain lens, branch into the specialized route after framing
