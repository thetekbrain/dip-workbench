"""Begriffe, die DIP Workbench als Schlagwort vorschlägt, und ihre Namen im Modell RAM++.

Das Modell kennt 4585 englische Begriffe. Hier stehen nur solche, nach denen man Fotos sucht. Absichtlich
nicht dabei: Tätigkeiten wie „stehen“ und alles, was Menschen einordnet (Geschlecht, Beruf, Herkunft, Religion,
Gesundheit). Beim Alter gibt es nur „Baby“ und „Kind“, weil man danach oft sucht. Gespeichert
wird der erste englische Name, die deutschen und englischen Anzeigenamen kommen erst beim Anzeigen dazu.
"""

from __future__ import annotations

from . import i18n
from .english import KEYWORDS

# Erhöhen, wenn Begriffe dazukommen: Dann wertet der nächste Abgleich alle Dateien neu aus.
VERSION = 2

# Deutsch: Namen im Modell, getrennt mit „|“
_TERMS = """
Baby: baby|newborn
Kind: child|toddler
Familie: family|family photo
Gruppenfoto: group photo|team photo
Menschenmenge: crowd|crowded
Porträt: portrait|face close-up
Selfie: selfie
Hochzeit: wedding|bride|groom|wedding couple|wedding dress|wedding party|wedding photo|wedding reception|wedding cake
Geburtstag: birthday|birthday cake|birthday party
Weihnachten: christmas|christmas tree|christmas decoration|christmas market|christmas light|santa claus
Ostern: easter|easter egg|easter bunny
Halloween: halloween|halloween costume|halloween pumpkin
Karneval: costume|cosplay
Feier: party|celebration|banquet
Fest: festival|fair|fairground|carnival
Freizeitpark: amusement park|amusement ride|coaster|carousel
Riesenrad: ferris wheel
Feuerwerk: firework|firework display|sparkler
Konzert: concert|rock concert|music festival|gig
Theater: theater|opera|opera house
Tanz: dance|ballet|dancer|ballet dancer
Parade: parade|marching band
Demonstration: protest|demonstration
Ausstellung: exhibition|art exhibition|gallery|art gallery
Flohmarkt: flea market
Markt: market|farmer market|market stall|street market|bazaar|fruit market|vegetable market
Picknick: picnic
Grillen: barbecue|barbecue grill
Tier: animal|mammal|wildlife
Hund: dog|german shepherd|golden retriever|labrador|beagle|poodle|husky|dachshund|bulldog|Border collie|corgi|street dog
Katze: cat|tabby|persian cat|siamese
Pferd: horse|stallion|mare|pony|horseback|horse ride
Esel: donkey|mule
Kuh: cow|cattle|calf|bull|dairy
Schaf: sheep|lamb|ewe|ram
Ziege: goat
Schwein: pig
Huhn: chicken|hen|cock
Ente: duck|duckling|mallard|mallard duck
Gans: goose
Schwan: swan
Vogel: bird|sparrow|robin|blackbird|crow|raven|jay|magpie|seabird|water bird|woodpecker|hummingbird|starling
Greifvogel: eagle|bald eagle|falcon|vulture|osprey
Eule: owl|barn owl
Möwe: gull
Taube: pigeon
Storch: stork
Reiher: heron|egret
Pfau: peacock
Flamingo: flamingo
Papagei: parrot|macaw|cockatoo
Pinguin: penguin
Hase: rabbit|bunny
Eichhörnchen: squirrel
Igel: hedgehog
Maus: rat|hamster|guinea pig
Reh und Hirsch: deer|roe deer|fawn|reindeer|moose
Fuchs: fox
Wolf: wolf
Bär: bear|brown bear|polar bear|bear cub
Panda: panda|red panda
Löwe: lion
Tiger: tiger|bengal tiger
Leopard: leopard|cheetah|jaguar|snow leopard
Elefant: elephant|baby elephant
Giraffe: giraffe
Zebra: zebra
Nashorn: rhinoceros
Nilpferd: hippo
Kamel: camel
Alpaka: alpaca
Känguru: kangaroo
Koala: koala
Affe: monkey|ape|gorilla|chimpanzee|baboon|orangutan|macaque
Robbe: seal|sea lion|harbor seal
Wal: whale|humpback whale
Delfin: dolphin
Hai: shark
Fisch: fish|aquarium fish|goldfish|koi|clown fish
Schildkröte: turtle|tortoise|sea turtle
Schlange: snake|python
Eidechse: lizard|gecko|iguana|chameleon
Krokodil: crocodile
Frosch: frog|tree frog
Insekt: insect|bug|beetle|grasshopper|ant
Schmetterling: butterfly|swallowtail butterfly|moth
Biene: bee|bumblebee|wasp
Libelle: dragonfly
Marienkäfer: ladybird
Spinne: spider|spider web|garden spider
Schnecke: snail|slug
Krebs: crab|hermit crab|lobster
Muschel: seashell|shell
Qualle: jellyfish
Koralle: coral|coral reef
Aquarium: aquarium
Zoo: zoo
Bauernhof: farm|farmhouse|barn
Herde: herd|flock
Blume: flower|blossom|bloom|bouquet|floral arrangement|petal|daisy|dahlia|lily|marigold|pansy|peony|petunia|hibiscus|hibiscus flower|carnation|chrysanthemum|geranium
Rose: rose
Tulpe: tulip
Sonnenblume: sunflower|sunflower field
Mohn: poppy
Lavendel: lavender
Orchidee: orchid
Seerose: water lily|lotus
Kirschblüte: cherry blossom
Wildblumen: wildflower
Kaktus: cactus|succulent
Baum: tree|oak tree|birch tree|beech tree|oak|willow|maple|fir tree|tree trunk
Palme: palm tree|coconut tree
Laub: leaf|autumn leave|maple leaf
Herbst: autumn|autumn forest|autumn park|autumn tree
Winter: winter|winter scene|snowy|winter morning
Schnee: snow|snowfield|snowman|snowball
Eis und Frost: ice|frost|icicle|iceberg
Pilz: mushroom|fungi
Moos: moss
Farn: fern
Zimmerpflanze: houseplant
Garten: garden|backyard|formal garden|vegetable garden|japanese garden|botanical garden|flower bed
Park: park|city park
Wiese: grassland|grass|lawn|grassy|pasture
Feld: field|farmland|wheat field|corn field|flower field|rice field|hayfield
Weinberg: vineyard
Wald: forest|woodland|forest path|pine forest|birch|forest floor|spruce forest|jungle|rainforest
Berg: mountain|mountain range|alp|snow mountain|mountain landscape|mountain view|summit|mountain snowy
Hügel: hill|hillside|hill country
Tal: valley|river valley
Schlucht: canyon|ravine
Felsen: cliff|boulder|rock formation|rock face|rocky|rock arch
Höhle: cave|grotto|ice cave
Vulkan: volcano|lava
Gletscher: glacier
Wüste: desert|dune
Meer: sea|sea view
Strand: beach
Küste: coast|shore|seaside resort
Insel: island|islet|archipelago
Welle: wave
Leuchtturm: lighthouse
Hafen: harbor|dock
See: lake|lakeshore|mountain lake|lake house
Teich: pond|fish pond
Fluss: river|river bank|riverbed|mountain river
Bach: stream|creek|mountain stream
Wasserfall: waterfall
Brunnen: fountain
Damm: dam|reservoir
Moor: swamp|wetland
Himmel: sky|evening sky
Sonnenuntergang: sunset|evening sun
Sonnenaufgang: sunrise|dawn|morning sun
Dämmerung: dusk|twilight
Nacht: night|night view|night sky|city nightview
Mond: moon|moonlight
Sterne: constellation|galaxy
Polarlicht: aurora
Regenbogen: rainbow
Regen: rain|rainy
Nebel: fog|foggy|morning fog
Gewitter: lightning|thunderstorm|storm|storm cloud
Spiegelung: reflection
Schatten: shadow
Feuer: fire|bonfire|campfire|flame
Landschaft: landscape|scenery|countryside
Panorama: panorama
Stadt: city|downtown|city view|city street|street scene
Skyline: skyline|city skyline
Dorf: village|mountain village|fishing village
Platz: plaza|city square|town square
Straße: road|avenue|highway|road trip|country lane|desert road
Gasse: alley|pedestrian street
Weg: path|trail|mountain path
Kreuzung: intersection|crossroad|crosswalk
Gebäude: building|brick building|stone building|building facade|facade|office building
Hochhaus: skyscraper|tower block|rise building|modern tower
Haus: house|house exterior|cottage|mansion|villa|stone house
Hütte: cabin|hut|log cabin|chalet
Schuppen: shed
Kirche: church|cathedral|chapel|church tower|monastery
Altar: altar
Moschee: mosque
Synagoge: synagogue
Tempel: temple|pagoda|hindu temple|asia temple|shrine
Burg und Schloss: castle|palace|fort
Ruine: ruins
Turm: tower|bell tower|observation tower|tv tower
Brücke: bridge|foot bridge|suspension bridge|arch bridge|railroad bridge
Denkmal: monument|obelisk
Statue: statue|sculpture|bronze statue|bronze sculpture
Friedhof: graveyard|grave|gravestone
Museum: museum|natural history museum|science museum
Bibliothek: library|bookshelf
Buch: book|reading
Schule: school|classroom
Krankenhaus: hospital|hospital room
Stadion: stadium|football stadium|baseball stadium
Bahnhof: railway station|subway station
Flughafen: airport|airport terminal|airport runway
Tunnel: tunnel
Windrad: wind turbine|wind farm
Windmühle: windmill
Fabrik: factory|industrial area|power station
Lagerhalle: warehouse
Baustelle: construction site|scaffold|excavation
Renovierung: repair|remodel
Werkstatt: workshop|workbench|auto mechanic
Werkzeug: tool|hammer|drill|screwdriver|saw|toolbox
Leiter: ladder
Treppe: stair|stairs|stairwell
Tor und Tür: door|doorway
Fenster: window|glass window
Balkon: balcony
Terrasse: terrace|porch|restaurant patio
Pergola: pergola|gazebo
Zaun: fence|paling
Dach: roof|tile roof
Wohnzimmer: living room|family room
Schlafzimmer: bedroom|hotel room
Kinderzimmer: childs room|playroom|nursery
Küche: kitchen|kitchen counter
Badezimmer: bathroom
Esszimmer: dining room
Büro: office|office desk|home office
Flur: hallway|corridor
Keller: basement
Möbel: furniture
Schwimmbad: swimming pool|water park
Spielplatz: playground|sand box
Restaurant: restaurant|fastfood restaurant
Café: cafe|coffee shop
Bar: bar|tavern|nightclub
Biergarten: beer garden
Hotel: hotel|hotel lobby|resort
Geschäft: store|shop window|boutique|mall|supermarket|bakery
Essen: food|meal|dinner|lunch|cuisine
Frühstück: breakfast|brunch
Nachtisch: dessert|pudding|tiramisu
Kuchen: cake|birthday cake|chocolate cake|cheesecake|pie|cupcake|tart
Gebäck: pastry|biscuit|croissant|donut
Eiscreme: icecream|ice cream cone
Schokolade: chocolate
Brot: bread|baguette|toast
Käse: cheese
Fleisch: meat|steak|beef|pork|roast chicken|fried chicken
Wurst: sausage
Pizza: pizza
Nudeln: pasta|spaghetti|noodle
Burger: hamburger|cheeseburger
Pommes: French fries
Suppe: soup|stew
Salat: salad
Sushi: sushi|sashimi
Meeresfrüchte: seafood|shrimp
Gemüse: vegetable|tomato|carrot|broccoli|cucumber|onion|bell pepper
Kürbis: pumpkin
Kartoffeln: potato|mashed potato
Obst: fruit|apple|banana|strawberry|grape|pear|cherry|lemon|watermelon|raspberry|blueberry
Ei: egg|fried egg|boiled egg|scrambled egg
Getränk: drink|beverage|cocktail|juice|orange juice|lemonade|soda
Kaffee: coffee|cappuccino|espresso|latte
Tee: tea
Bier: beer|beer glass|beer bottle
Wein: wine|red wine|white wine|wine glass|wine bottle
Sekt: champagne|sparkling wine|champagne flute
Auto: car|sedan|suv|convertible|sports car
Motorrad: motorcycle|motorbike|moped|vespa
Fahrrad: bicycle|mountain bike|cycling|bike ride
Roller: scooter
Bus: bus|decker bus|tour bus|city bus
Lastwagen: truck|lorry|trailer truck
Wohnmobil: recreational vehicle|camper
Traktor: tractor|harvester
Bagger: excavator
Feuerwehr: fire truck|fire station
Polizei: police car|police
Rettungswagen: ambulance
Zug: train|bullet train|passenger train|railcar
Dampflok: steam train|steam locomotive
Straßenbahn: trolley
U-Bahn: subway
Gleise: train track|railroad|railway line
Seilbahn: cable car|chairlift|ski lift
Flugzeug: plane|airliner|jet|biplane|glider
Hubschrauber: helicopter
Heißluftballon: hot air balloon
Drohne: drone
Rakete: rocket|space shuttle
Boot: boat|rowboat|motorboat|speedboat|fishing boat|river boat
Segelboot: sailboat|sailing|catamaran
Schiff: cruise ship|passenger ship|ferry|cargo ship|container ship
Kanu und Kajak: canoe|kayak
Verkehr: traffic|traffic jam
Parkplatz: parking lot|parking garage
Tankstelle: gas station
Schild: sign|road sign|traffic sign|street sign
Sport: sport|sport equipment|sport team
Fußball: football|football match|football field|football player|goalkeeper
Basketball: basketball|basketball game|basketball court
Volleyball: volleyball|beach volleyball
Tennis: tennis|tennis court|tennis match|tennis player
Tischtennis: table tennis
Golf: golf|golf course
Laufen: marathon|runner|jog
Schwimmen: swim|swimmer
Tauchen: diver|snorkel|underwater
Surfen: surf|surfer|surfboard
Skifahren: ski|skier|ski slope|ski resort
Snowboard: snowboard|snowboarder
Schlittschuh: ice skating|skating rink|rink
Schlitten: sleigh
Klettern: climb|rock climbing|climber|rock climber
Wandern: hike|hiker|hiking equipment
Camping: camping|campsite|tent
Angeln: fishing|fishing pole|fisherman
Fitness: gym|yoga|fitness
Reiten: equestrian|horse farm
Kampfsport: boxing|karate|martial
Motorsport: motorsport|race car|formula 1|race track
Musik: music|guitar|piano|violin|drum|saxophonist|trumpet|orchestra pit
Spiel: board game|card game|chess|puzzle|playing card|lego
Spielzeug: toy|doll|toy car|stuffed animal|teddy
Luftballon: balloon
Geschenk: gift|gift box
Kerze: candle
Kunst: art|oil painting|drawing
Graffiti: street art|mural
Computer: computer|laptop|desktop computer|keyboard
Handy: smartphone|iphone
Kamera: camera
Fernseher: television
Uhr: clock|alarm clock
Schmuck: jewellery|necklace|earring|bracelet
Brille: glasses|sunglasses|goggles
Hut und Mütze: hat|cap|baseball hat|sun hat|straw hat
Schuhe: shoe|footwear|high heel|running shoe|boot
Kleid: dress|evening dress
Regenschirm: umbrella
Rucksack: backpack
Gepäck: luggage
Müll: garbage|waste
Holz: wood|lumber|log
Text und Dokument: document|handwriting|text|printed page|receipt|letter
Landkarte: map
Bildschirmfoto: screenshot
Nahaufnahme: close-up
Schwarzweiß: monochrome
"""

# Sehr allgemein: nur vorschlagen, wenn Platz bleibt
_BROAD = {"Tier", "Gebäude", "Essen", "Baum", "Himmel", "Möbel", "Holz", "Getränk", "Sport", "Landschaft", "Wiese",
          "Fenster", "Tor und Tür", "Schatten", "Haus", "Stadt", "Straße", "Blume", "Hut und Mütze", "Brille", "Schuhe",
          "Zaun", "Weg", "Kunst", "Herde"}

TERMS: dict[str, tuple[str, ...]] = {}  # Schlüssel (erster englischer Name) -> alle Namen im Modell
LABELS: dict[str, str] = {}  # Schlüssel -> deutsches Schlagwort
for _line in _TERMS.strip().splitlines():
    _label, _names = _line.split(": ")
    _key, *_others = _names.split("|")
    TERMS[_key], LABELS[_key] = (_key, *_others), _label
# Diese leitet `ml.TagModel` aus mehreren Hinweisen ab, siehe `ml.people` und `ml.sky`
DERIVED = {"person": "Person", "group": "Personen", "blue sky": "Blauer Himmel", "partly cloudy": "Himmel mit Wolken",
           "cloudy": "Bewölkter Himmel"}
LABELS.update(DERIVED)
BROAD = {key for key, label in LABELS.items() if label in _BROAD}
ENGLISH = {key: KEYWORDS.get(key, key[0].upper() + key[1:]) for key in LABELS}
_labels = ENGLISH if i18n.language == "en" else LABELS
# Schlagwörter aus beiden Sprachen erkennen, bei gleichem Wortlaut gilt die eingestellte
KEYS = {label.casefold(): key for labels in (ENGLISH if _labels is LABELS else LABELS, _labels)
        for key, label in labels.items()}


def label(key: str) -> str:
    """Anzeigename. Ein Schlüssel aus einer anderen Programmversion erscheint so, wie er gespeichert ist."""
    return _labels.get(key, key)
