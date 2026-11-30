# Scene patterns

Manim Community, 16:9, frame about 14.2 wide by 8 tall (x in ±7.1, y in ±4).

## scenes/common.py

Bind each concept to a color once, so slides agree.

```python
from lecviz.style import *

ITERATE, GRADIENT, STEP, LOSS = YELLOW_C, RED_C, TEAL_C, BLUE_C
TEX_COLORS = {r"x_k": ITERATE, r"\nabla f": GRADIENT, r"\eta": STEP}
```

Style provides `SlideScene`, `self.slide_title(text)`, `self.beat(seconds)`, and `BG, INK, MUTED, PRIMARY, SECONDARY, ACCENT, ALERT, GOOD`. Subclass `SlideScene`, not `Scene`, or the layout lint won't run.

## Text and equations

`Tex` for words, `MathTex` for math. Both give the Computer Modern look; prefer them over `Text`. Minimum `font_size` is 22 so it reads from the back of a room; the linter flags smaller text and ignores invisible text.

```python
eq = MathTex(r"x_{k+1}", "=", "x_k", "-", r"\eta", r"\nabla f(x_k)", font_size=56)
eq.set_color_by_tex_to_color_map({"x_k": ITERATE, r"\eta": STEP, r"\nabla f": GRADIENT})
```

Split math into separate strings at the parts you will color or transform. Each string must be valid LaTeX by itself, so keep braces balanced within a part. Note that `set_color_by_tex` matches substrings: check the colors on the frame sheet.

## Equation transforms

```python
self.play(TransformMatchingTex(step1, step2, path_arc=PI / 3))
```

Parts with identical strings glide to their new position and the rest fade, so reuse the same strings across steps.

## Graphs: compute, then draw

```python
axes = Axes(x_range=[-3, 3, 1], y_range=[0, 9, 3], x_length=7, y_length=4.5, tips=False)
f = lambda x: x ** 2
curve = axes.plot(f, color=LOSS)
x = 2.5
dot = Dot(axes.c2p(x, f(x)), color=ITERATE)
for _ in range(5):
    x = x - 0.3 * 2 * x          # the real update, so the picture cannot lie
    self.play(dot.animate.move_to(axes.c2p(x, f(x))), run_time=0.7)
```

Numbers on axes: `axes.add_coordinates()` draws tick labels too small for a room, so label only the few values that matter with `MathTex` at `font_size=26` or more.

When a y-range spans 0, as with a voltage from -80 to 40, `Axes` draws the x-axis at y=0 inside the plot. If you want it along the bottom, hide it and draw a `Line` at the lower edge.

## Linked values

```python
t = ValueTracker(0)
dot = always_redraw(lambda: Dot(axes.c2p(t.get_value(), f(t.get_value())), color=ITERATE))
self.add(dot)
self.play(t.animate.set_value(2), run_time=3, rate_func=smooth)
```

Use `always_redraw` when a tangent, arrow or label must follow a value. The redrawn mobject must keep the same structure on every frame: if parts come and go, `become` realigns the submobjects and shapes garble. Toggle opacity instead of adding a part.

## Time-driven motion

For continuous motion such as a particle stream, use a `dt` updater, then let time pass with `wait` or `play`:

```python
particles = VGroup(*[Dot(radius=0.05, color=ACCENT).move_to([0, y, 0]) for y in np.linspace(-2, 2, 12)])

def flow(group, dt):
    for dot in group:
        y = dot.get_y() + 1.5 * dt
        dot.set_y(y - 4 if y > 2 else y)

particles.add_updater(flow)
self.add(particles)
self.wait(3)
particles.remove_updater(flow)
```

## Using a figure from the source

```python
image = ImageMobject("source/figures/slide-004-1.png").set_height(5)
self.play(FadeIn(image))
```

Paths are relative to the working folder. Redraw a figure when you can animate its meaning; use the original when its data matters. `ImageMobject` can't use `Write` or `Create`.

## Static slides

A static slide renders the scene's final state as a PNG, so build it with `self.add(...)` and no timing:

```python
class Summary(SlideScene):
    def construct(self):
        self.add(self.slide_title("Summary"), ...)
```

## Pitfalls

- A video scene needs at least one `play` or `wait`, or there's no video.
- End a video on the frame you want on screen while the lecturer talks, because the player holds the last frame.
- Labels: `next_to(mob, direction, buff=0.2)` beats absolute coordinates. Place them after their target has moved.
- Keep 3D for what is truly 3D. `ThreeDScene` doesn't inherit `SlideScene`'s lint; mix in with `class X(SlideScene, ThreeDScene)`, and expect slow renders.
- LaTeX errors show up as a failed render with the log tail; a lone `%`, `&` or `_` in `Tex` is the usual cause, so escape them.
