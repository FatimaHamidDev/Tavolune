# Tavolune

**An animated restaurant website where all 17 dishes come apart into their ingredients.**

Click a burger, a plate of wings or a milkshake. It opens layer by layer, names what's inside, closes again and makes one slow turn. I built the food in Blender and the website in React.

[![Demo: a burger comes apart while scrolling, then wings and a milkshake open and turn in a popup](docs/demo.webp)](docs/demo.mp4)

**[Live demo](https://tavolune.netlify.app)** | **[Watch the full recording](docs/demo.mp4)** (80 seconds, no sound)

Tavolune is a concept, not a real restaurant. The name, food, prices and bookings are invented.

## The animations

- **Scroll to open:** on the home page, the burger comes apart into ten layers as you scroll, and closes when you scroll back
- **Click to look inside:** each of the 17 dishes has its own layers, from smashed beef to celery, ice and whipped cream. Labels follow the ingredients into place
- **Close and turn:** the next click puts the dish back together, and it makes one slow, full turn. You can click again at any moment
- **Growing posters:** on a computer, the menu is a row of colour posters, and the one you point at grows
- **Moon latte:** choose a booking date and the milk in the cup takes the shape of that night's moon

All of it is custom code. There is no animation library, and nothing here is a stock photo or a ready-made 3D model.

## Also in the website

- **Popups with their own link:** `/menu/full-moon` opens that dish directly, and the Back button closes it
- **Menu page:** all 17 dishes by section, quick to read
- **Book a table:** a demo form that sends nothing
- **Open or closed:** the header works out the status from the time in Lahore
- Works on phones, tablets and computers, supports keyboard use, and respects the "reduce motion" setting

![The menu as colour posters](docs/menu.jpg)

![A dish popup with every ingredient labelled](docs/popup.jpg)

![Booking page with the moon latte](docs/book.jpg)

## Built with

| Part | Tools |
| --- | --- |
| Website | React, Vite, React Router, Tailwind CSS |
| Food and pictures | Python, Blender (Cycles), OpenCV |
| Turning dishes | MP4 video and a small WebGL shader |
| Hosting | Netlify |

## How it works

```text
render/food.py, menu_food.py          build each ingredient from maths (Blender)
render/render_all.py, render_menu.py  render the pictures and note where each one sits
render/render_spin.py                 render one slow turn of each dish as a video
        |
        v
public/img/*.webp  +  public/spin/*.mp4  +  src/data/frames.json
        |
        v
React moves the pictures while you scroll, click or choose a date
```

- **Why pictures and not live 3D?** Cheese and tomato look real when light passes through them. That takes many seconds per picture, too slow for a browser. So the heavy work is done once, and visitors only download pictures and short videos.
- **Taking it apart:** every layer is its own transparent picture. When closed, one picture of the whole dish is shown, because it has real shadows between the layers.
- **One component for every dish:** `DishStage.jsx` holds the animation. The home page drives it with the scroll position and the popup drives it with time. A dish is only data in `src/data/menu.js`.
- **Fitting any shape:** a glass is tall and a plate is flat, so the code adds up the real height of all layers and works out the size and the gaps.
- **Popup with a link:** the address changes to the dish, while React Router keeps drawing the page behind it. The popup is a native `<dialog>`, so the browser handles focus and the Escape key.
- **Keeping it light:** lists use small pictures, and the layers and the video of a dish load only when its popup opens.
- **The slow turn:** a six-second video for each dish. MP4 has no transparency, so each video holds the colours on top and the dish's shape below, and a small WebGL shader joins them. Blender renders 36 or 72 pictures per turn and OpenCV works out the ones between.
- **Smooth movement:** positions are written straight to the elements on each frame. Using React state would re-render the page 60 times a second.
- **Moon:** two pictures of one cup, plain and full of milk. An SVG mask cuts the milk to the moon's shape. The phase uses the average 29.53-day cycle, so it can be several hours off.

## Folders

```text
docs/           screenshots and recording
render/         Blender scripts
public/img/     rendered pictures
public/spin/    one turn of each dish
src/
  components/   page sections
  data/         menu and picture positions
  lib/          scroll and pointer helpers, moon phase
  pages/        Home, Menu, Book, NotFound
```

## Run it

```bash
npm install
npm run dev
```

`npm run build` creates the production site in `dist`, and `npm run lint` checks the code. `netlify.toml` has the Netlify settings.

You only need this to change the food (Python 3.13, about three hours on two CPU cores):

```bash
pip install -r render/requirements.txt
python render/render_all.py output
python render/render_menu.py output
python render/render_spin.py public/spin
```

Then copy the pictures to `public/img` and join `frames.json` and `menu-frames.json` into `src/data/frames.json`.

## Next improvements

- Smaller pictures for phones
- Automated tests for the moon phase

## Author

Fatima Hamid, full-stack developer: [Website](https://fatimahamid.com), [GitHub](https://github.com/FatimaHamidDev), [LinkedIn](https://linkedin.com/in/fatimahamid-developer)
