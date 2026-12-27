// The restaurant is invented, so these dishes and prices are samples.
//
// Every dish has the same shape:
//   colors  background from the middle to the edge, then the colour behind the open dish
//   title   colour of the big name          ink     colour of the small text
//   lines   two short lines that slide in while the burger on the home page opens
//   bits    [picture, left %, top %, size in % of the width, depth] for the loose pieces around it
//   room    how much wider the view of the turning video is, 1.15 if left out
//   layers  names from the bottom up, in the same order as the pictures. [] has no label.
const beef = ["Smashed beef", "halal, 90 g"];
const lid = ["Sesame lid", "baked every day"];
const bun = ["Brioche bun", "toasted in butter"];
const espresso = ["Double espresso", "ground for this cup"];
const beans = ["Coffee beans", "roasted on Tuesdays"];

export const menu = [
  { title: "Burgers", items: [
    { id: "double", name: "Full Moon", short: "Double beef", price: 1450, text: "Two smashed beef patties, double cheddar, tomato, red onion and our smoky house sauce in a buttered brioche bun.",
      colors: ["#f04a1c", "#c9240e", "#7f1206", "#2a0a05"], title: "#ffb51c", ink: "#fdebd0", lines: ["Ten layers", "Two hands"],
      bits: [["tomato", 5, 43, 10, 1.1], ["onion", 80, 14, 9, 0.8], ["pickle", 17, 20, 6, 0.6], ["pickle", 89, 52, 7, 1.2]],
      layers: [bun, ["Lettuce", "cold and crisp"], ["Smashed beef", "halal, two 90 g patties"], ["Cheddar", "melted on the grill"], [], [], ["Tomato", "cut to order"], ["Red onion", "for the bite"], ["House sauce", "smoked paprika, garlic"], lid] },
    { id: "crispy", name: "Night Shift", short: "Crispy chicken", price: 1250, text: "Buttermilk chicken fried twice, garlic mayo below, chilli sauce on top, with cheese and sharp pickles between.",
      colors: ["#3a8a4c", "#1f5a30", "#0e2e18", "#07170c"], title: "#fdebd0", ink: "#fdebd0",
      bits: [["pickle", 6, 40, 8, 1.1], ["pickle", 84, 16, 7, 0.7], ["pickle", 20, 14, 5, 0.5], ["pickle", 90, 56, 10, 1.4]],
      layers: [bun, ["Garlic mayo", "made in house"], ["Crispy chicken", "halal, fried twice"], ["Cheese", "one thick slice"], ["Pickles", "three days in brine"], ["Lettuce", "cold and crisp"], ["Chilli sauce", "medium hot"], lid] },
    { id: "dark", name: "Eclipse", short: "Dark cocoa bun", price: 1550, text: "Our dark bun has a little cocoa and coffee in the dough. Inside: beef, white cheddar, tomato and honey mustard.",
      colors: ["#ffc94a", "#ffb51c", "#e08a00", "#2a1206"], title: "#2a110a", ink: "#2a110a",
      bits: [["bean-1", 6, 44, 7, 1], ["onion", 82, 15, 9, 0.8], ["tomato", 88, 54, 9, 1.2], ["bean-2", 19, 16, 5, 0.6]],
      layers: [["Dark bun", "cocoa and coffee"], ["Lettuce", "cold and crisp"], beef, ["White cheddar", "aged and nutty"], ["Tomato", "cut to order"], ["Red onion", "for the bite"], ["Honey mustard", "sweet, then hot"], ["Dark lid", "with white sesame"]] },
    { id: "half", name: "Half Moon", short: "The small one", price: 950, text: "One beef patty, cheddar, ketchup and onions cooked slowly until they turn brown and sweet.",
      colors: ["#a33a63", "#741f42", "#3d0c20", "#1d0510"], title: "#ffb51c", ink: "#fdebd0",
      bits: [["onion", 5, 42, 10, 1.1], ["onion", 82, 15, 8, 0.7], ["tomato", 88, 54, 8, 1.2], ["onion", 18, 14, 6, 0.5]],
      layers: [bun, ["Ketchup", "our own, less sugar"], beef, ["Cheddar", "melted on the grill"], ["Browned onions", "forty slow minutes"], lid] },
    { id: "green", name: "Green Cheese", short: "Grilled halloumi", price: 1150, text: "Thick halloumi off the grill, tomato, lettuce and cool mint yoghurt. No meat, and nobody misses it.",
      colors: ["#eef4cf", "#cfe08f", "#93b04a", "#122409"], title: "#1f4d2b", ink: "#173a20",
      bits: [["mint", 5, 42, 10, 1.1], ["tomato", 82, 15, 8, 0.7], ["mint", 87, 54, 10, 1.2], ["mint", 19, 15, 6, 0.5]],
      layers: [bun, ["Lettuce", "cold and crisp"], ["Halloumi", "grilled, three slices"], ["Tomato", "cut to order"], ["Mint yoghurt", "cool and sharp"], ["Fresh mint", "picked by hand"], lid] }
  ] },
  { title: "On the side", items: [
    { id: "fries", name: "Skin-on fries", short: "With house sauce", price: 450, text: "Real potatoes, cut with the skin on, fried twice and salted while they are still loud.",
      colors: ["#ffd463", "#ffb51c", "#e08c00", "#2b1204"], title: "#c9240e", ink: "#2a110a",
      bits: [["fry", 5, 40, 9, 1.1], ["fry", 83, 14, 8, 0.7], ["fry", 88, 54, 10, 1.3], ["fry", 19, 14, 6, 0.5]],
      layers: [["Potatoes", "washed, never peeled"], ["Paper box", "folds flat, no plastic"], ["Fries", "fried twice"], ["Sea salt", "while they are hot"], ["House sauce", "smoked paprika, garlic"]] },
    { id: "loaded", name: "Loaded fries", short: "Bring a friend", price: 750, text: "The same fries under warm cheese sauce, jalapeño, crispy onion and chives. One plate, several forks.",
      colors: ["#d9571a", "#a8310a", "#571403", "#210803"], title: "#ffb51c", ink: "#fdebd0",
      bits: [["jalapeno", 6, 42, 8, 1.1], ["fry", 83, 14, 8, 0.7], ["jalapeno", 88, 54, 9, 1.3], ["jalapeno", 19, 14, 5, 0.5]],
      layers: [["Black plate", "hot from the oven"], ["Skin-on fries", "a full portion"], ["Cheese sauce", "real cheddar"], ["Jalapeño", "fresh, not from a jar"], ["Crispy onion", "for the crunch"], ["Chives", "cut small"]] },
    { id: "rings", name: "Onion rings", short: "Six, in soda batter", price: 550, text: "Thick rings of sweet onion in a light soda batter, stacked high next to our chilli dip.",
      room: 1.4, colors: ["#4b9460", "#22653a", "#0d331b", "#06180c"], title: "#ffb51c", ink: "#fdebd0",
      bits: [["batter", 4, 42, 10, 1.1], ["onion", 83, 14, 9, 0.7], ["batter", 88, 54, 10, 1.3], ["onion", 18, 13, 6, 0.5]],
      layers: [["Plate", "warm"], ["Soda batter", "thin and crisp"], ["Sweet onion", "cut thick"], [], ["The top ring", "everyone wants it"], ["Sea salt", "at the very end"], ["Chilli dip", "medium hot"]] },
    { id: "wings", name: "Hot wings", short: "Nine, chilli butter", price: 850, text: "Halal chicken, crisp skin, and a glossy chilli butter that ends up on your sleeves. Blue cheese dip on the side.",
      room: 1.4, colors: ["#fff6e4", "#fbe3bd", "#e9b978", "#2e0703"], title: "#c9240e", ink: "#2a110a",
      bits: [["jalapeno", 6, 42, 7, 1.1], ["jalapeno", 84, 15, 6, 0.7], ["tomato", 88, 54, 9, 1.3], ["jalapeno", 19, 14, 5, 0.5]],
      layers: [["Plate", "warm"], ["Celery", "to cool you down"], ["Wings", "halal, crisp skin"], [], ["Chilli butter", "hot, then sweet"], ["Chives", "cut small"], ["Blue cheese dip", "for the brave"]] }
  ] },
  { title: "Coffee", items: [
    { id: "latte", name: "Moon latte", short: "Our signature", price: 650, text: "A double shot under silky milk. Ask for tonight's moon and we pour its shape on top.",
      colors: ["#fff6e6", "#fbe5c4", "#e8bd83", "#24100a"], title: "#2a110a", ink: "#2a110a",
      bits: [["bean-1", 6, 42, 8, 1.1], ["bean-2", 84, 15, 7, 0.7], ["bean-3", 88, 54, 9, 1.3], ["bean-2", 19, 14, 5, 0.5]],
      layers: [["Red saucer", "for the spoon"], beans, ["Red cup", "warmed first"], espresso, ["Steamed milk", "60 °C, no bubbles"], ["The pour", "drawn by hand"]] },
    { id: "flat", name: "Flat white", short: "Less milk, more coffee", price: 600, text: "The same double shot as the latte with half the milk, so the coffee stays in charge.",
      colors: ["#a9683c", "#734020", "#38190a", "#180903"], title: "#fdebd0", ink: "#fdebd0",
      bits: [["bean-3", 6, 42, 8, 1.1], ["drop", 84, 16, 4, 0.7], ["bean-1", 88, 54, 9, 1.3], ["drop", 20, 16, 3, 0.5]],
      layers: [["White saucer", "for the spoon"], beans, ["White cup", "smaller than a latte"], espresso, ["Silky milk", "just a little"], ["Rosetta", "drawn by hand"]] },
    { id: "espresso", name: "Espresso", short: "Short and dark", price: 400, text: "Eighteen grams of coffee, about thirty seconds, one small cup. Drink it before it gets cold.",
      colors: ["#ff7a3c", "#ea4d1b", "#a42a08", "#260a04"], title: "#2a110a", ink: "#fff3df",
      bits: [["bean-2", 6, 42, 8, 1.1], ["bean-1", 84, 15, 7, 0.7], ["bean-3", 88, 54, 9, 1.3], ["bean-3", 19, 14, 5, 0.5]],
      layers: [["Black saucer", "small, like the cup"], beans, ["Fresh grounds", "18 g"], ["Black cup", "warmed first"], ["Espresso", "about 30 seconds"], ["Crema", "the golden part"]] },
    { id: "iced", name: "Iced Spanish latte", short: "Sweet and cold", price: 750, text: "Condensed milk at the bottom, cold milk, a lot of ice, and a hot double shot poured over the top.",
      colors: ["#ffd9a0", "#eeb064", "#b86f28", "#2a1106"], title: "#2a110a", ink: "#2a110a",
      bits: [["ice", 7, 42, 8, 1.1], ["ice", 84, 15, 6, 0.7], ["bean-3", 88, 54, 9, 1.3], ["bean-1", 20, 15, 5, 0.5]],
      layers: [["Tall glass", "straight from the freezer"], ["Condensed milk", "two spoons"], ["Cold milk", "whole, not skimmed"], ["Ice", "lots of it"], ["Hot espresso", "poured last"], beans] },
    { id: "chai", name: "Doodh patti", short: "For the undecided", price: 300, text: "Strong tea cooked in milk, never in water, with cardamom. Served in a clay cup like it should be.",
      colors: ["#f0588a", "#bf2560", "#6a0c31", "#260311"], title: "#ffb51c", ink: "#fdebd0",
      bits: [["cardamom", 7, 42, 6, 1.1], ["cardamom", 85, 16, 5, 0.7], ["cardamom", 89, 54, 7, 1.3], ["cardamom", 21, 15, 4, 0.5]],
      layers: [["Black tea", "strong leaves"], ["Cardamom", "cracked, not ground"], ["Clay cup", "gives an earthy smell"], ["Whole milk", "instead of water"], ["Doodh patti", "cooked low and slow"]] }
  ] },
  { title: "Shakes and sweet", items: [
    { id: "shake", name: "Coffee shake", short: "Dessert with caffeine", price: 800, text: "Cold espresso and vanilla ice cream, whipped cream on top, and a few beans to chew.",
      colors: ["#ffe3cf", "#f8bd9b", "#d9824f", "#2a1006"], title: "#c9240e", ink: "#2a110a",
      bits: [["bean-1", 6, 42, 8, 1.1], ["drop", 84, 16, 5, 0.7], ["bean-2", 88, 54, 9, 1.3], ["drop", 20, 16, 3, 0.5]],
      layers: [["Shake glass", "cold and heavy"], beans, ["Vanilla ice cream", "three scoops"], ["Coffee shake", "blended thick"], ["Paper straw", "the wide one"], ["Whipped cream", "not from a can"], ["A few more beans", "to chew"]] },
    { id: "malt", name: "Chocolate malt", short: "Thick, very thick", price: 800, text: "Chocolate ice cream and malted milk, thick enough to need the wide straw. Dark chocolate on top.",
      colors: ["#f0401c", "#bd200d", "#6d0f05", "#240704"], title: "#fdebd0", ink: "#fdebd0",
      bits: [["chunk", 6, 42, 7, 1.1], ["chunk", 84, 15, 6, 0.7], ["chunk", 88, 54, 9, 1.3], ["chunk", 19, 14, 5, 0.5]],
      layers: [["Shake glass", "cold and heavy"], ["Malted milk", "the toasty part"], ["Chocolate ice cream", "three scoops"], ["Chocolate malt", "blended thick"], ["Paper straw", "the wide one"], ["Whipped cream", "not from a can"], ["Dark chocolate", "70%, broken by hand"]] },
    { id: "cookie", name: "Warm cookies", short: "Two on a plate", price: 400, text: "Browned butter, brown sugar and dark chocolate that is still melting when it reaches you.",
      colors: ["#8c5030", "#57290f", "#271006", "#120602"], title: "#ffb51c", ink: "#fdebd0",
      bits: [["chunk", 6, 42, 8, 1.1], ["chunk", 84, 15, 6, 0.7], ["chunk", 88, 54, 9, 1.3], ["chunk", 19, 14, 5, 0.5]],
      layers: [["Plate", "warm"], ["Brown sugar", "for the chew"], ["Butter", "browned first"], ["First cookie", "soft in the middle"], ["Second cookie", "because one is sad"], ["Dark chocolate", "still melting"], ["Sea salt", "just a pinch"]] }
  ] }
];

export const slug = dish => dish.name.toLowerCase().replaceAll(" ", "-");
export const dishes = menu.flatMap(group => group.items);
export const findDish = name => dishes.find(dish => slug(dish) === name);
export const groupOf = dish => menu.find(group => group.items.includes(dish));
export const rupees = amount => `Rs ${amount.toLocaleString("en-PK")}`;
