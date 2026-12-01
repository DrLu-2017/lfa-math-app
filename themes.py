from __future__ import annotations
import random

DEFAULT_GRID = ["starter_1", "starter_2", "starter_3", "empty", "empty", "empty", "empty", "empty"]
DEFAULT_INVENTORY = ["starter_1", "starter_2", "starter_3"]

# 将旧版动森道具 ID 映射到统一或兼容键，保证老数据无缝兼容
LEGACY_NOOK_ID_MAP = {
    "tent": "starter_1",
    "pine": "starter_2",
    "flower": "starter_3",
}

THEMES = {
    "nook": {
        "icon": "🏝️",
        "FR": "Île Douce (Animal Crossing)",
        "DE": "Insel-Idylle (Animal Crossing)",
        "desc_FR": "Construis ton île paisible avec des cerisiers, maisons et habitants adorables.",
        "desc_DE": "Baue deine gemütliche Insel mit Kirschblüten und tierischen Nachbarn.",
        "currency_icon": "🔔",
        "currency_FR": "Clochettes",
        "currency_DE": "Sternis",
        "world_FR": "Mon Île",
        "world_DE": "Meine Insel",
        "shop_FR": "Boutique Nook",
        "shop_DE": "Nooks Laden",
        "app_bg": "#FAF6EE",
        "sidebar_bg": "#F5ECE0",
        "sidebar_border": "#EADBC8",
        "hero_grad": "linear-gradient(135deg, #FBF0E4 0%, #F5E6D3 100%)",
        "hero_border": "#EADBC8",
        "board_grad": "linear-gradient(180deg, #DCFCE7 0%, #E0F7FA 55%, #ECFDF5 100%)",
        "board_border": "#86EFAC",
        "board_ink": "#14532D",
        "tile_bg": "#FFFFFF",
        "tile_empty_bg": "rgba(255, 251, 245, 0.72)",
        "tile_border": "#10B981",
        "accent": "#135D3E",
        "levels": [
            {"level": 1, "min_xp": 0, "icon": "⛺", "FR": "Campeur 6e", "DE": "Insel-Neuling"},
            {"level": 2, "min_xp": 60, "icon": "🌱", "FR": "Jardinier", "DE": "Insel-Gärtner"},
            {"level": 3, "min_xp": 150, "icon": "🎣", "FR": "Explorateur", "DE": "Lagunen-Profi"},
            {"level": 4, "min_xp": 280, "icon": "🏡", "FR": "Bâtisseur Nook", "DE": "Insel-Baumeister"},
            {"level": 5, "min_xp": 450, "icon": "🦉", "FR": "Conservateur", "DE": "Museums-Profi"},
            {"level": 6, "min_xp": 680, "icon": "🎸", "FR": "Vedette Kéké", "DE": "K.K.-Star"},
            {"level": 7, "min_xp": 980, "icon": "🏝️", "FR": "Île 5 Étoiles", "DE": "5-Sterne-Insel"},
            {"level": 8, "min_xp": 1400, "icon": "👑", "FR": "Légende de l'Île", "DE": "Insel-Legende"},
        ],
        "items": {
            "empty": {"emoji": "🌿", "price": 0, "cat": "terrain", "FR": "Herbe sauvage", "DE": "Wiese", "quote_FR": "", "quote_DE": ""},
            "starter_1": {"emoji": "⛺", "price": 0, "cat": "building", "FR": "Tente d'accueil", "DE": "Start-Zelt", "quote_FR": "Bienvenue sur ton île de maths !", "quote_DE": "Willkommen auf deiner Mathe-Insel!"},
            "starter_2": {"emoji": "🌲", "price": 0, "cat": "nature", "FR": "Sapin parfumé", "DE": "Tannenbaum", "quote_FR": "L'air de l'île est si frais !", "quote_DE": "Die Inselluft ist so frisch!"},
            "starter_3": {"emoji": "🌼", "price": 0, "cat": "nature", "FR": "Fleurs jaunes", "DE": "Wiesenblumen", "quote_FR": "Des fleurs pour fêter chaque réussite !", "quote_DE": "Blumen für jeden Erfolg!"},
            "sakura": {"emoji": "🌸", "price": 15, "cat": "nature", "FR": "Cerisier en fleurs", "DE": "Kirschblütenbaum", "quote_FR": "Les pétales portent chance en contrôle !", "quote_DE": "Kirschblüten bringen Glück!"},
            "apple_tree": {"emoji": "🍎", "price": 20, "cat": "nature", "FR": "Pommier fruitier", "DE": "Apfelbaum", "quote_FR": "Des pommes pour compter les fractions !", "quote_DE": "Perfekt zum Bruchrechnen!"},
            "pond": {"emoji": "🪷", "price": 30, "cat": "nature", "FR": "Étang aux nénuphars", "DE": "Seerosenteich", "quote_FR": "Le nénuphar double de taille chaque jour !", "quote_DE": "Die Seerose verdoppelt sich täglich!"},
            "nook": {"emoji": "🦝", "price": 35, "cat": "villager", "FR": "Tom Nook", "DE": "Tom Nook", "quote_FR": "Oui oui ! Chaque exercice rapporte des Clochettes !", "quote_DE": "Ja, ja! Jede Aufgabe bringt Sternis!"},
            "isabelle": {"emoji": "🐶", "price": 40, "cat": "villager", "FR": "Marie (Mairie)", "DE": "Melinda", "quote_FR": "N'oublie pas ta Quête du Jour !", "quote_DE": "Vergiss deine Tages-Quest nicht!"},
            "cottage": {"emoji": "🏡", "price": 50, "cat": "building", "FR": "Maison douillette", "DE": "Inselhaus", "quote_FR": "Ta maison est prête !", "quote_DE": "Dein eigenes Inselhaus steht bereit!"},
            "celeste": {"emoji": "🦉", "price": 60, "cat": "villager", "FR": "Céleste", "DE": "Eufemia", "quote_FR": "Les triangles dessinent des constellations !", "quote_DE": "Dreiecke bilden Sternbilder!"},
            "kk": {"emoji": "🎸", "price": 75, "cat": "villager", "FR": "Kéké Laglisse", "DE": "K.K. Slider", "quote_FR": "Enchaîne un Combo x5 pour un concert !", "quote_DE": "Bei 5er-Kombo gibt's ein Konzert!"},
            "lighthouse": {"emoji": "🗼", "price": 85, "cat": "building", "FR": "Phare du cap", "DE": "Leuchtturm", "quote_FR": "Le phare éclaire la géométrie !", "quote_DE": "Der Leuchtturm weist den Weg!"},
            "museum": {"emoji": "🏛️", "price": 100, "cat": "building", "FR": "Musée des Maths", "DE": "Mathe-Museum", "quote_FR": "Toutes tes découvertes sont exposées ici !", "quote_DE": "Alle deine Erfolge im Museum!"},
            "ferris": {"emoji": "🎡", "price": 120, "cat": "building", "FR": "Grande Roue", "DE": "Riesenrad", "quote_FR": "La fête est ouverte sur l'île !", "quote_DE": "Riesenrad-Spaß auf der Insel!"},
        },
    },
    "expedition": {
        "icon": "🧭",
        "FR": "Exploration & Robinson (Naufragé)",
        "DE": "Abenteuer & Robinson-Expedition",
        "desc_FR": "Survie sur une île mystérieuse : construis ton radeau, explore la jungle et trouve le trésor !",
        "desc_DE": "Überlebe auf einer geheimnisvollen Insel: Baue ein Floß und finde den Schatz!",
        "currency_icon": "🧭",
        "currency_FR": "Boussoles",
        "currency_DE": "Kompasse",
        "world_FR": "Mon Campement",
        "world_DE": "Mein Lager",
        "shop_FR": "Établi de Survie",
        "shop_DE": "Expeditions-Lager",
        "app_bg": "#FAF5E8",
        "sidebar_bg": "#EFE4C8",
        "sidebar_border": "#D6C296",
        "hero_grad": "linear-gradient(135deg, #0F766E 0%, #0D9488 50%, #D97706 100%)",
        "hero_border": "#FDE68A",
        "board_grad": "linear-gradient(180deg, #38BDF8 0%, #7DD3FC 26%, #FDE68A 27%, #FCD34D 52%, #86EFAC 100%)",
        "board_border": "#D97706",
        "board_ink": "#451A03",
        "tile_bg": "rgba(255, 251, 235, 0.92)",
        "tile_empty_bg": "rgba(254, 243, 199, 0.52)",
        "tile_border": "#D97706",
        "accent": "#0F766E",
        "levels": [
            {"level": 1, "min_xp": 0, "icon": "🪵", "FR": "Naufragé", "DE": "Schiffbrüchiger"},
            {"level": 2, "min_xp": 60, "icon": "🔥", "FR": "Allumeur de Feu", "DE": "Feuermacher"},
            {"level": 3, "min_xp": 150, "icon": "🧭", "FR": "Éclaireur Jungle", "DE": "Dschungel-Späher"},
            {"level": 4, "min_xp": 280, "icon": "⛵", "FR": "Constructeur de Radeau", "DE": "Floßbauer"},
            {"level": 5, "min_xp": 450, "icon": "🗺️", "FR": "Cartographe", "DE": "Kartenzeichner"},
            {"level": 6, "min_xp": 680, "icon": "🦜", "FR": "Chasseur de Trésors", "DE": "Schatzsucher"},
            {"level": 7, "min_xp": 980, "icon": "⚓", "FR": "Navigateur d'Élite", "DE": "Meister-Seefahrer"},
            {"level": 8, "min_xp": 1400, "icon": "🏴‍☠️", "FR": "Roi des Explorateurs", "DE": "Entdecker-Legende"},
        ],
        "items": {
            "empty": {"emoji": "🏖️", "price": 0, "cat": "terrain", "FR": "Plage déserte", "DE": "Sandstrand", "quote_FR": "", "quote_DE": ""},
            "starter_1": {"emoji": "🔥", "price": 0, "cat": "building", "FR": "Feu de camp", "DE": "Lagerfeuer", "quote_FR": "Le feu éclaire nos calculs ce soir !", "quote_DE": "Das Lagerfeuer wärmt uns!"},
            "starter_2": {"emoji": "🌴", "price": 0, "cat": "nature", "FR": "Cocotier géant", "DE": "Kokospalme", "quote_FR": "Combien de noix de coco sur le palmier ?", "quote_DE": "Wie viele Kokosnüsse hängen oben?"},
            "starter_3": {"emoji": "🪵", "price": 0, "cat": "building", "FR": "Abri en bois", "DE": "Holzhütte", "quote_FR": "Un bon abri pour préparer l'expédition !", "quote_DE": "Ein sicherer Unterschlupf!"},
            "raft": {"emoji": "🛶", "price": 20, "cat": "building", "FR": "Radeau d'aventure", "DE": "Abenteuer-Floß", "quote_FR": "Prêt à traverser le lagon !", "quote_DE": "Bereit für die Lagune!"},
            "parrot": {"emoji": "🦜", "price": 30, "cat": "villager", "FR": "Coco le Perroquet", "DE": "Papagei Koko", "quote_FR": "Kwak ! Répète les tables et tu auras le trésor !", "quote_DE": "Krah! Übe fleißig für den Schatz!"},
            "monkey": {"emoji": "🐒", "price": 35, "cat": "villager", "FR": "Milo le Singe", "DE": "Äffchen Milo", "quote_FR": "J'adore grimper et résoudre des énigmes !", "quote_DE": "Ich liebe Klettern und Rätsel!"},
            "waterfall": {"emoji": "🏞️", "price": 40, "cat": "nature", "FR": "Cascade secrète", "DE": "Geheimer Wasserfall", "quote_FR": "Une source fraîche cachée dans la jungle.", "quote_DE": "Eine versteckte Quelle im Dschungel!"},
            "spyglass": {"emoji": "🔭", "price": 50, "cat": "building", "FR": "Longue-vue du cap", "DE": "Fernrohr-Posten", "quote_FR": "Terre en vue à l'horizon !", "quote_DE": "Land in Sicht am Horizont!"},
            "treehouse": {"emoji": "🛖", "price": 65, "cat": "building", "FR": "Cabane dans les arbres", "DE": "Baumhaus", "quote_FR": "Vue imprenable sur toute l'île !", "quote_DE": "Toller Ausblick über die Insel!"},
            "volcano": {"emoji": "🌋", "price": 80, "cat": "nature", "FR": "Volcan mystérieux", "DE": "Geheimnis-Vulkan", "quote_FR": "Le cratère cache des cristaux de géométrie !", "quote_DE": "Im Krater warten Geheimnisse!"},
            "captain": {"emoji": "🧭", "price": 90, "cat": "villager", "FR": "Capitaine Azur", "DE": "Kapitän Azur", "quote_FR": "Garde le cap ! Chaque erreur corrigée te rend plus fort.", "quote_DE": "Kurs halten! Jeder Fehler macht dich stärker."},
            "treasure": {"emoji": "🪙", "price": 100, "cat": "building", "FR": "Coffre au Trésor", "DE": "Schatztruhe", "quote_FR": "Le légendaire coffre de Robinson !", "quote_DE": "Die legendäre Schatztruhe!"},
            "ship": {"emoji": "⛵", "price": 120, "cat": "building", "FR": "Grand Galion", "DE": "Großes Segelschiff", "quote_FR": "Cap vers de nouveaux horizons !", "quote_DE": "Auf zu neuen Horizonten!"},
        },
    },
    "dungeon": {
        "icon": "🏰",
        "FR": "Quête du Donjon (Niveaux & Boss)",
        "DE": "Helden-Abenteuer (Level & Boss)",
        "desc_FR": "Affronte les défis mathématiques pour forger ton équipement et conquérir le château !",
        "desc_DE": "Meistere Mathe-Quests, schmiede deine Ausrüstung und erobere die Burg!",
        "currency_icon": "💎",
        "currency_FR": "Gemmes",
        "currency_DE": "Edelsteine",
        "world_FR": "Mon Bastion",
        "world_DE": "Meine Festung",
        "shop_FR": "Guilde des Héros",
        "shop_DE": "Heldengilde",
        "app_bg": "#F6F3FB",
        "sidebar_bg": "#EAE2F8",
        "sidebar_border": "#C4B5FD",
        "hero_grad": "linear-gradient(135deg, #4C1D95 0%, #7C3AED 60%, #EC4899 100%)",
        "hero_border": "#DDD6FE",
        "board_grad": "linear-gradient(180deg, #312E81 0%, #4338CA 25%, #DDD6FE 26%, #EDE9FE 100%)",
        "board_border": "#7C3AED",
        "board_ink": "#2E1065",
        "tile_bg": "rgba(255, 255, 255, 0.92)",
        "tile_empty_bg": "rgba(221, 214, 254, 0.45)",
        "tile_border": "#8B5CF6",
        "accent": "#6D28D9",
        "levels": [
            {"level": 1, "min_xp": 0, "icon": "🗡️", "FR": "Apprenti Aventurier", "DE": "Abenteuer-Neuling"},
            {"level": 2, "min_xp": 60, "icon": "🛡️", "FR": "Écuyer Courageux", "DE": "Tapferer Knappe"},
            {"level": 3, "min_xp": 150, "icon": "🏹", "FR": "Archer Précis", "DE": "Meister-Schütze"},
            {"level": 4, "min_xp": 280, "icon": "⚔️", "FR": "Chevalier du Calcul", "DE": "Rechen-Ritter"},
            {"level": 5, "min_xp": 450, "icon": "🧙", "FR": "Mage des Fractions", "DE": "Bruch-Magier"},
            {"level": 6, "min_xp": 680, "icon": "🐉", "FR": "Dompteur de Dragon", "DE": "Drachenzähmer"},
            {"level": 7, "min_xp": 980, "icon": "🏰", "FR": "Seigneur du Donjon", "DE": "Burgherr"},
            {"level": 8, "min_xp": 1400, "icon": "👑", "FR": "Héros Légendaire", "DE": "Legenden-Held"},
        ],
        "items": {
            "empty": {"emoji": "🪨", "price": 0, "cat": "terrain", "FR": "Dalle de pierre", "DE": "Steinfeld", "quote_FR": "", "quote_DE": ""},
            "starter_1": {"emoji": "⛺", "price": 0, "cat": "building", "FR": "Camp de la Guilde", "DE": "Gildenlager", "quote_FR": "Prépare tes sorts de calcul mental !", "quote_DE": "Bereite deine Rechenzauber vor!"},
            "starter_2": {"emoji": "🗡️", "price": 0, "cat": "building", "FR": "Épée de Bois", "DE": "Holzschwert", "quote_FR": "Une bonne arme pour débuter les niveaux !", "quote_DE": "Eine gute Startwaffe!"},
            "starter_3": {"emoji": "🧪", "price": 0, "cat": "nature", "FR": "Fiole d'Énergie", "DE": "Energie-Trank", "quote_FR": "Un indice bien utilisé sauve la partie !", "quote_DE": "Ein guter Tipp rettet die Runde!"},
            "shield": {"emoji": "🛡️", "price": 20, "cat": "building", "FR": "Bouclier d'Argent", "DE": "Silberschild", "quote_FR": "Protège ton Combo contre les pièges !", "quote_DE": "Schützt deine Kombo vor Fallen!"},
            "owl_mage": {"emoji": "🦉", "price": 30, "cat": "villager", "FR": "Maître Merlin", "DE": "Zauberer Merlin", "quote_FR": "Les parenthèses sont des boucliers magiques !", "quote_DE": "Klammern sind magische Schutzschilde!"},
            "forge": {"emoji": "⚒️", "price": 40, "cat": "building", "FR": "Forge Runique", "DE": "Runenschmiede", "quote_FR": "Forge tes compétences au rang Or !", "quote_DE": "Schmiede deine Fähigkeiten auf Gold!"},
            "wizard_tower": {"emoji": "🗼", "price": 55, "cat": "building", "FR": "Tour du Sorcier", "DE": "Magierturm", "quote_FR": "Grimpe les étages en réussissant les défis !", "quote_DE": "Erklimme die Stufen mit Rätseln!"},
            "knight": {"emoji": "🦊", "price": 60, "cat": "villager", "FR": "Chevalier Renard", "DE": "Ritter Fuchs", "quote_FR": "En avant ! Aucun Sommatif ne peut nous résister !", "quote_DE": "Vorwärts! Keine Prüfung hält uns auf!"},
            "phoenix": {"emoji": "🦅", "price": 75, "cat": "villager", "FR": "Phénix Doré", "DE": "Goldener Phönix", "quote_FR": "Corriger ses erreurs te fait renaître plus fort !", "quote_DE": "Fehler korrigieren macht dich unbesiegbar!"},
            "dragon": {"emoji": "🐉", "price": 95, "cat": "villager", "FR": "Dragon Gardien", "DE": "Wächterdrache", "quote_FR": "Grrr ! Ton allié fidèle pour les gros défis !", "quote_DE": "Dein treuer Drache für schwere Quests!"},
            "castle": {"emoji": "🏰", "price": 110, "cat": "building", "FR": "Château Royal", "DE": "Königsburg", "quote_FR": "Le grand palais des champions de 6e !", "quote_DE": "Die große Festung der Mathe-Champions!"},
            "crown": {"emoji": "👑", "price": 130, "cat": "building", "FR": "Trône de Cristal", "DE": "Kristallthron", "quote_FR": "La récompense suprême du donjon !", "quote_DE": "Die höchste Auszeichnung!"},
        },
    },
    "strategy": {
        "icon": "♟️",
        "FR": "Stratégie & Royaume Tactique",
        "DE": "Strategie & Taktik-Königreich",
        "desc_FR": "Développe ton royaume avec stratégie : fermes, ports, académies et citadelles !",
        "desc_DE": "Entwickle dein Königreich strategisch: Farmen, Häfen, Akademien und Zitadellen!",
        "currency_icon": "🪙",
        "currency_FR": "Écus d'Or",
        "currency_DE": "Goldtaler",
        "world_FR": "Mon Royaume",
        "world_DE": "Mein Königreich",
        "shop_FR": "Chambre Tactique",
        "shop_DE": "Strategie-Kammer",
        "app_bg": "#F3F6FA",
        "sidebar_bg": "#E2E8F0",
        "sidebar_border": "#94A3B8",
        "hero_grad": "linear-gradient(135deg, #1E3A8A 0%, #2563EB 60%, #0284C7 100%)",
        "hero_border": "#BFDBFE",
        "board_grad": "linear-gradient(180deg, #93C5FD 0%, #BFDBFE 25%, #D9F99D 26%, #BEF264 100%)",
        "board_border": "#1D4ED8",
        "board_ink": "#1E3A8A",
        "tile_bg": "rgba(255, 255, 255, 0.94)",
        "tile_empty_bg": "rgba(219, 234, 254, 0.55)",
        "tile_border": "#3B82F6",
        "accent": "#1D4ED8",
        "levels": [
            {"level": 1, "min_xp": 0, "icon": "♟️", "FR": "Pion Tactique", "DE": "Taktik-Bauer"},
            {"level": 2, "min_xp": 60, "icon": "🌾", "FR": "Intendant", "DE": "Verwalter"},
            {"level": 3, "min_xp": 150, "icon": "⚖️", "FR": "Économiste", "DE": "Ökonom"},
            {"level": 4, "min_xp": 280, "icon": "🏛️", "FR": "Architecte Royal", "DE": "Bau-Stratege"},
            {"level": 5, "min_xp": 450, "icon": "📜", "FR": "Conseiller", "DE": "Ratgeber"},
            {"level": 6, "min_xp": 680, "icon": "🐴", "FR": "Cavalier d'Élite", "DE": "Springer-Ass"},
            {"level": 7, "min_xp": 980, "icon": "🏯", "FR": "Gouverneur", "DE": "Gouverneur"},
            {"level": 8, "min_xp": 1400, "icon": "👑", "FR": "Grand Stratège", "DE": "Großmeister"},
        ],
        "items": {
            "empty": {"emoji": "🟩", "price": 0, "cat": "terrain", "FR": "Terrain vierge", "DE": "Freies Feld", "quote_FR": "", "quote_DE": ""},
            "starter_1": {"emoji": "🏘️", "price": 0, "cat": "building", "FR": "Petit Village", "DE": "Kleines Dorf", "quote_FR": "Tout grand royaume commence par un village !", "quote_DE": "Jedes Königreich beginnt klein!"},
            "starter_2": {"emoji": "🌾", "price": 0, "cat": "nature", "FR": "Champ de Blé", "DE": "Weizenfeld", "quote_FR": "Gère tes ressources avec proportionnalité !", "quote_DE": "Plane deine Ressourcen klug!"},
            "starter_3": {"emoji": "🚩", "price": 0, "cat": "building", "FR": "Poste d'Observation", "DE": "Wachposten", "quote_FR": "Anticipe chaque exercice comme aux échecs !", "quote_DE": "Denke zwei Züge voraus!"},
            "windmill": {"emoji": "🌬️", "price": 20, "cat": "building", "FR": "Moulin à Vent", "DE": "Windmühle", "quote_FR": "Transforme ton travail en énergie durable !", "quote_DE": "Fleiß bringt stetigen Ertrag!"},
            "harbor": {"emoji": "⚓", "price": 35, "cat": "building", "FR": "Port Marchand", "DE": "Handelshafen", "quote_FR": "Le commerce utilise les pourcentages !", "quote_DE": "Im Hafen braucht man Prozentrechnung!"},
            "tactician": {"emoji": "🦁", "price": 45, "cat": "villager", "FR": "Stratège Léon", "DE": "Stratege Leo", "quote_FR": "Vérifie toujours ton unité et ton ordre de grandeur !", "quote_DE": "Prüfe immer erst die Größenordnung!"},
            "library": {"emoji": "📚", "price": 55, "cat": "building", "FR": "Grande Bibliothèque", "DE": "Bibliothek", "quote_FR": "Toutes les Fiches Méthodes y sont rangées !", "quote_DE": "Hier lagert alles Wissen!"},
            "knight_statue": {"emoji": "♟️", "price": 65, "cat": "villager", "FR": "Maître des Échecs", "DE": "Schachmeister", "quote_FR": "La logique Kangourou est la clé de la victoire !", "quote_DE": "Logik ist der Schlüssel zum Sieg!"},
            "observatory": {"emoji": "🧭", "price": 80, "cat": "building", "FR": "Académie des Sciences", "DE": "Akademie", "quote_FR": "L'élite de la géométrie et de l'algèbre !", "quote_DE": "Zentrum für Geometrie und Algebra!"},
            "queen": {"emoji": "🦄", "price": 95, "cat": "villager", "FR": "Reine Tactique", "DE": "Taktik-Königin", "quote_FR": "Planifie ton contrôle Sommatif à l'avance !", "quote_DE": "Plane deine Klassenarbeit rechtzeitig!"},
            "citadel": {"emoji": "🏯", "price": 120, "cat": "building", "FR": "Citadelle Impériale", "DE": "Zitadelle", "quote_FR": "Un empire invincible bâti par les maths !", "quote_DE": "Eine unschlagbare Mathe-Zitadelle!"},
        },
    },
    "space": {
        "icon": "🚀",
        "FR": "Odyssée Spatiale (Espace)",
        "DE": "Weltraum-Odyssee (Space)",
        "desc_FR": "Explore la galaxie ! Construis ta base lunaire, lance ta fusée et recrute des astro-amis !",
        "desc_DE": "Erforsche die Galaxie! Baue deine Mondbasis, starte Raketen und sammle Sterne!",
        "currency_icon": "⭐",
        "currency_FR": "Étoiles",
        "currency_DE": "Sterne",
        "world_FR": "Ma Base Spatiale",
        "world_DE": "Meine Raumstation",
        "shop_FR": "Hangar Spatial",
        "shop_DE": "Raumfahrt-Hangar",
        "app_bg": "#EEF2FF",
        "sidebar_bg": "#E0E7FF",
        "sidebar_border": "#A5B4FC",
        "hero_grad": "linear-gradient(135deg, #0F172A 0%, #312E81 55%, #0284C7 100%)",
        "hero_border": "#7DD3FC",
        "board_grad": "linear-gradient(180deg, #090D16 0%, #1E1B4B 48%, #312E81 75%, #475569 100%)",
        "board_border": "#38BDF8",
        "board_ink": "#E0F2FE",
        "tile_bg": "rgba(30, 41, 59, 0.88)",
        "tile_empty_bg": "rgba(51, 65, 85, 0.55)",
        "tile_border": "#38BDF8",
        "accent": "#0284C7",
        "levels": [
            {"level": 1, "min_xp": 0, "icon": "🧑‍🚀", "FR": "Cadet Spatial", "DE": "Raum-Kadett"},
            {"level": 2, "min_xp": 60, "icon": "🛰️", "FR": "Opérateur Orbite", "DE": "Orbit-Funker"},
            {"level": 3, "min_xp": 150, "icon": "🛸", "FR": "Pilote Lunaire", "DE": "Mond-Pilot"},
            {"level": 4, "min_xp": 280, "icon": "🚀", "FR": "Commandant Fusée", "DE": "Raketen-Chef"},
            {"level": 5, "min_xp": 450, "icon": "🪐", "FR": "Explorateur Saturne", "DE": "Planeten-Forscher"},
            {"level": 6, "min_xp": 680, "icon": "🔭", "FR": "Astrophysicien", "DE": "Astrophysiker"},
            {"level": 7, "min_xp": 980, "icon": "🌠", "FR": "Amiral Galactique", "DE": "Galaxie-Admiral"},
            {"level": 8, "min_xp": 1400, "icon": "🌌", "FR": "Légende du Cosmos", "DE": "Kosmos-Legende"},
        ],
        "items": {
            "empty": {"emoji": "🌑", "price": 0, "cat": "terrain", "FR": "Cratère lunaire", "DE": "Mondkrater", "quote_FR": "", "quote_DE": ""},
            "starter_1": {"emoji": "🛸", "price": 0, "cat": "building", "FR": "Module d'Atterrissage", "DE": "Landekapsel", "quote_FR": "Atterrissage réussi sur la planète Maths !", "quote_DE": "Landung auf dem Mathe-Planeten geglückt!"},
            "starter_2": {"emoji": "🛰️", "price": 0, "cat": "building", "FR": "Mini Satellite", "DE": "Mini-Satellit", "quote_FR": "Signal reçu 5 sur 5 depuis la Terre !", "quote_DE": "Signal von der Erde empfangen!"},
            "starter_3": {"emoji": "✨", "price": 0, "cat": "nature", "FR": "Poussière d'Étoiles", "DE": "Sternenstaub", "quote_FR": "Chaque bonne réponse fait briller la galaxie !", "quote_DE": "Jede richtige Antwort lässt Sterne leuchten!"},
            "solar": {"emoji": "🔋", "price": 15, "cat": "building", "FR": "Panneaux Solaires", "DE": "Solarmodule", "quote_FR": "Énergie à 100 % pour le mode Blitz !", "quote_DE": "100 % Energie für den Blitz-Modus!"},
            "rover": {"emoji": "🚜", "price": 25, "cat": "building", "FR": "Rover Lunaire", "DE": "Mond-Rover", "quote_FR": "Exploration des cratères et mesures de distances !", "quote_DE": "Entfernungen auf dem Mond messen!"},
            "astro_cat": {"emoji": "🐱", "price": 35, "cat": "villager", "FR": "Astro-Chat", "DE": "Astro-Katze", "quote_FR": "Miaou ! En apesanteur, les fractions flottent !", "quote_DE": "Miau! Im All schweben die Brüche!"},
            "bot": {"emoji": "🤖", "price": 45, "cat": "villager", "FR": "Robot Calcul-9", "DE": "Roboter Rechen-9", "quote_FR": "Bip-bop ! Calcul de trajectoire par 10, 100, 1000 !", "quote_DE": "Piep! Kursberechnung mal 10, 100, 1000!"},
            "telescope": {"emoji": "🔭", "price": 55, "cat": "building", "FR": "Télescope Spatial", "DE": "Weltraumteleskop", "quote_FR": "Observation des angles à 180° dans les étoiles !", "quote_DE": "180°-Winkel zwischen den Sternen!"},
            "planet": {"emoji": "🪐", "price": 70, "cat": "nature", "FR": "Anneaux de Saturne", "DE": "Saturn-Planeten", "quote_FR": "Quel magnifique cercle parfait !", "quote_DE": "Ein wunderschöner perfekter Kreis!"},
            "astro_owl": {"emoji": "🦉", "price": 80, "cat": "villager", "FR": "Commandant Céleste", "DE": "Kommandant Eule", "quote_FR": "Prêt pour l'hyper-espace avec le chapitre N6 Algèbre !", "quote_DE": "Bereit für den Hyperraum mit Algebra N6!"},
            "station": {"emoji": "🛸", "price": 100, "cat": "building", "FR": "Station Orbitale", "DE": "Raumstation", "quote_FR": "Le quartier général intergalactique !", "quote_DE": "Das intergalaktische Hauptquartier!"},
            "rocket": {"emoji": "🚀", "price": 120, "cat": "building", "FR": "Fusée Supernova", "DE": "Supernova-Rakete", "quote_FR": "3, 2, 1... Décollage vers le niveau Grand Maître !", "quote_DE": "3, 2, 1... Start in Richtung Großmeister!"},
        },
    },
}


def get_theme_meta(theme_key: str) -> dict:
    return THEMES.get(theme_key, THEMES["nook"])


def normalize_grid_and_inv(theme_key: str, grid: list[str] | None, inv: list[str] | None) -> tuple[list[str], list[str]]:
    items_map = get_theme_meta(theme_key)["items"]
    clean_inv = []
    for x in (inv or DEFAULT_INVENTORY):
        mapped = LEGACY_NOOK_ID_MAP.get(x, x)
        if mapped in items_map and mapped not in clean_inv:
            clean_inv.append(mapped)
    for starter in DEFAULT_INVENTORY:
        if starter not in clean_inv:
            clean_inv.append(starter)

    raw_grid = grid or list(DEFAULT_GRID)
    clean_grid = []
    for x in raw_grid[:8]:
        mapped = LEGACY_NOOK_ID_MAP.get(x, x)
        clean_grid.append(mapped if mapped in items_map else "empty")
    while len(clean_grid) < 8:
        clean_grid.append("empty")
    return clean_grid, clean_inv


def compute_world_stars(theme_key: str, inventory: list[str]) -> int:
    items_map = get_theme_meta(theme_key)["items"]
    owned_paid = [k for k in inventory if items_map.get(k, {}).get("price", 0) > 0]
    if len(owned_paid) >= 7:
        return 5
    if len(owned_paid) >= 5:
        return 4
    if len(owned_paid) >= 3:
        return 3
    if len(owned_paid) >= 1:
        return 2
    return 1


def render_world_html(theme_key: str, grid: list[str], world_title: str, owner_name: str, owner_avatar: str, inventory: list[str], lang: str = "FR") -> str:
    t = get_theme_meta(theme_key)
    clean_grid, clean_inv = normalize_grid_and_inv(theme_key, grid, inventory)
    stars = compute_world_stars(theme_key, clean_inv)
    star_icons = "⭐" * stars + "☆" * (5 - stars)
    items_map = t["items"]
    text_color = "#F8FAFC" if theme_key == "space" else t["board_ink"]
    cat_labels = {
        "nature": ("🌿 Nature" if lang == "FR" else "🌿 Natur", "#ECFDF5", "#065F46"),
        "building": ("🏡 Base" if lang == "FR" else "🏡 Bau", "#FEF3C7", "#92400E"),
        "villager": ("🐾 Allié" if lang == "FR" else "🐾 Freund", "#E0F2FE", "#075985"),
        "terrain": ("· Libre" if lang == "FR" else "· Frei", "#F1F5F9", "#64748B"),
    }

    tiles_html = ""
    for idx, item_id in enumerate(clean_grid):
        meta = items_map.get(item_id, items_map["empty"])
        is_empty = item_id == "empty"
        cls = "lfa-tile-empty" if is_empty else "lfa-tile-filled"
        pill_txt, pill_bg, pill_fg = cat_labels.get(meta["cat"], ("✨", "#ECFDF5", "#065F46"))
        if is_empty and theme_key == "space":
            pill_bg, pill_fg = "rgba(30,41,59,0.8)", "#94A3B8"
        tiles_html += (
            f'<div class="lfa-island-tile {cls}">'
            f'<div class="lfa-tile-top">'
            f'<span class="lfa-tile-emoji">{meta["emoji"]}</span>'
            f'<span class="lfa-tile-pill" style="background:{pill_bg};color:{pill_fg};">{pill_txt}</span>'
            f'</div>'
            f'<div class="lfa-tile-name" style="color:{text_color};">{meta[lang]}</div>'
            f'<div class="lfa-tile-slot" style="color:{"#94A3B8" if theme_key=="space" else "#64748B"};">Parcelle #{idx + 1}</div>'
            f'</div>'
        )
    return f"""
    <div class="lfa-island-board">
        <div class="lfa-island-header">
            <span>{t['icon']} <strong>{world_title}</strong> &nbsp;·&nbsp; {owner_avatar} {owner_name}</span>
            <span class="lfa-star-badge">{star_icons} &nbsp;({stars}/5)</span>
        </div>
        <div class="lfa-island-grid">
            {tiles_html}
        </div>
    </div>
    """


def get_theme_companion_greeting(theme_key: str, inventory: list[str], lang: str = "FR") -> tuple[str, str]:
    t = get_theme_meta(theme_key)
    items_map = t["items"]
    _, clean_inv = normalize_grid_and_inv(theme_key, None, inventory)
    companions = [k for k in clean_inv if items_map.get(k, {}).get("cat") == "villager"]
    if not companions:
        companions = ["starter_1"]
    pick = random.choice(companions)
    meta = items_map[pick]
    return f"{meta['emoji']} {meta[lang]}", meta[f"quote_{lang}"]
