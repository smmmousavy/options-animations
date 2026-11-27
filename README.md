# options-animations

Manim animations of option payoffs for teaching derivatives: calls, puts, straddles, time decay and short positions.

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/smmmousavy/options-animations/blob/main/options_animations_colab.ipynb)

## Run it in your browser (no installation)

Click the **Open in Colab** button above. It opens a Google Colab notebook that installs everything for you, lets you pick a scene and quality from a dropdown, optionally change the strike and premiums, and plays the finished video. You only need a Google account.

In the notebook, run Step 1 once (2 to 4 minutes), then Step 3 as often as you like.

## Scenes

| Scene | What it shows |
| --- | --- |
| `CallPutPayoff` | Long call payoff and profit, a moving terminal price, break-even, then a morph into a long put |
| `Straddle` | Long call and long put legs adding up to a long straddle |
| `TimeDecay` | Black-Scholes call value collapsing onto the payoff as T goes to 0 |
| `ShortCallPut` | Long call mirrored into a short call, then a morph into a short put |

## Running it on your own computer

### Requirements

- Python 3
- [Manim Community Edition](https://docs.manim.community/en/stable/installation.html)
- A LaTeX installation (the scenes use `MathTex` and `Tex`)

### Rendering

From the folder containing `options_animations.py`:

```bash
manim -pqh options_animations.py CallPutPayoff   # 1080p, opens when done
manim -pqh options_animations.py Straddle
manim -pqh options_animations.py TimeDecay
manim -pqh options_animations.py ShortCallPut
manim -qk  options_animations.py CallPutPayoff   # 4K
manim -ql  options_animations.py CallPutPayoff   # quick low-res preview
```

Videos are written to `./media/videos/options_animations/<quality>/`.

## Changing the example

The strike, premiums and price range are set at the top of the file (`K`, `CALL_PREM`, `PUT_PREM`, `S_MIN`, `S_MAX`). Edit them to match your own lecture examples.
