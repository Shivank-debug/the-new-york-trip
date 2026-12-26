# The New York Trip

A playable story about two friends, one city, and a questionable number of photographs. It opens with a letter, takes a short flight, visits seven places and ends on a rooftop with a pizza.

Everything runs in the browser. No backend, accounts, analytics or secret keys. Progress is saved only on the visitor's own device.

## Run it

You need [Node.js](https://nodejs.org) 22 or newer.

```
cd site
npm ci
npm run dev
```

`npm run build` makes the finished site in `site/dist`. It works at any web address, including a sub-folder. To force a fixed one, change `site/site.config.ts`.

## Where things are

| Place | What it holds |
| --- | --- |
| `site/src/content.ts` | every word in the story |
| `site/src/state.ts` | the order of the story, and saving |
| `site/src/three/` | the 3D scenes and characters |
| `site/src/ui/` | buttons, speech bubbles, journal |
| `site/public/assets/` | finished models and pictures |
| `blender/web/` | the Blender scripts that made the scenes |

The large Blender working files and all original photos are left out on purpose.

## Handy test addresses

Add `?low` for the lighter version, or `?nogl` for the picture-book version without 3D.

## Putting it online

`.github/workflows/pages.yml` builds the site and publishes it with GitHub Pages. In the repository, open **Settings > Pages** and set **Source** to **GitHub Actions**, then run the workflow once from the **Actions** tab. After that, every push to `main` updates the site.

GitHub Pages for a private repository needs a paid GitHub plan. The published page can be opened by anyone who has the link. It asks search engines not to list it.

See [CREDITS.md](CREDITS.md) for models, fonts and libraries.
