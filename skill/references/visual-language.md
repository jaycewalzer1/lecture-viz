# Visual language: deciding what each slide shows

## What makes it read as 3Blue1Brown

- **Concrete before abstract.** Show a specific example first and let the general formula arrive as a description of what the viewer just saw.
- **One idea per slide.** If you need "and" to state the idea, it's probably two slides.
- **Color is meaning.** A concept has one color across the whole deck: the symbol in the equation, the arrow in the diagram and the word in the label all match. This is the strongest single cue, and it does real teaching work.
- **Things transform, they don't get replaced.** Equations morph term by term, and shapes become the next shape. Continuity lets the viewer track what stayed the same.
- **Geometry carries the argument.** Text is a label on the picture. Aim for under a dozen words on screen; the lecturer says the rest.
- **Calm pacing.** Black background, generous space, and a beat after each change. Introduce one thing at a time and fade out what is no longer needed.

## Video or static?

Use **video** when change over time is the content: a process, an iteration, a derivation, a build-up, a transformation, a before and after.

Use **static** when the content has no time in it: a title, a definition to read, a final result, a summary, a reference table, a figure to discuss. Keep the original slide with `image:` for photos, dense citations, and experimental figures you could not redraw faithfully. Redraw plain text such as logistics or reading lists as a dark static scene, word for word, because a white slide in a black deck is a harsh flash on a projector.

A deck where everything moves is exhausting, and a still gives the lecturer room to talk. Expect a mix.

Keep videos to about 5-25 seconds. A lecturer has to talk over these, so when an animation has a natural moment to stop and discuss, end the slide there and begin the next from that same picture. Pressing next then acts as the pause.

## From lecture content to picture

| Content in the lecture | Visual idea |
|---|---|
| Function, optimization, calculus | Graph or contour plot with a moving point, tangent or area |
| Linear algebra | `NumberPlane` under `ApplyMatrix`, with basis vectors tracked |
| Derivation or proof | Equation transforming line by line, color-tracked terms, and a picture of why the key step holds |
| Algorithm | Its state, traced from a real run: array cells, graph nodes, pointers |
| Probability, statistics | Actual samples accumulating into a histogram; distributions morphing as a parameter changes |
| Neural network, pipeline, system | Block or node diagram with data visibly flowing and changing shape |
| Physics, dynamics | Simulated system beside its equation, with a value tracker shared by both |
| Comparison of cases | Small multiples, same axes, same data, one thing varied |
| Definition | Example and non-example side by side; static is often right |
| Biology, chemistry, history, other non-math | Structure and process diagrams, timelines, and scale comparisons, with shapes moving as the real things do |

Topics without equations still qualify: the goal is showing the mechanism. If a slide truly has nothing to animate, make it static instead of inventing motion.

## Schematic or simulation?

Compute what you show when the lecture's own math defines it. When it doesn't, a clearly schematic drawing is often more honest than a simulation tuned until it matches the slide's numbers, because a realistic-looking curve implies fidelity it doesn't have and invites questions about every wiggle. Reach for a real model only when its behavior is the point, and then disclose its parameters in `added:`. Label invented values as illustrative.

## Faithfulness

The lecture is the source of truth. Keep its notation, its symbols and its order unless you have a reason and say so. Worked examples are fine and often necessary, but a claim that isn't in the source needs to be correct on its merits and flagged in your final summary.
