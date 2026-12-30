"""Starter catalogue: title|year|M or S|genres|language|tags|storyline.

No image URLs, ratings or runtimes are hard-coded. `tmdb_import.py` fills them from TMDB.
Tags: H Hollywood, B Bollywood, K Korean drama, T Turkish series, A award winner, F family.
"""

CATEGORY_ORDER = [
    "Action Movies", "War Movies", "Romantic Movies", "Thriller & Mystery", "Horror", "Science Fiction",
    "Comedy", "Adventure", "Historical Movies", "Bollywood", "Hollywood", "Korean Dramas",
    "Turkish Series", "Documentaries", "Award-Winning Movies", "Family Entertainment",
]

DATA = """
The Dark Knight|2008|M|Action,Crime,Thriller|English|HA|Batman faces a criminal who wants to plunge Gotham into chaos.
Mad Max: Fury Road|2015|M|Action,Adventure,Science Fiction|English|HA|A desert chase erupts when a warlord's captives make a break for freedom.
John Wick|2014|M|Action,Thriller|English|H|A retired assassin returns to the underworld after a personal loss.
Die Hard|1988|M|Action,Thriller|English|H|An off-duty cop fights armed intruders inside a Los Angeles tower.
Gladiator|2000|M|Action,History,Adventure|English|HA|A betrayed Roman general fights his way back as a gladiator.
Mission: Impossible - Fallout|2018|M|Action,Adventure,Thriller|English|H|Ethan Hunt races to recover stolen plutonium.
The Matrix|1999|M|Action,Science Fiction|English|HA|A hacker learns that the world he knows is a simulation.
Terminator 2: Judgment Day|1991|M|Action,Science Fiction|English|HA|A reprogrammed machine protects a boy who will lead humanity.
The Raid|2011|M|Action,Thriller|Indonesian||A police squad is trapped in a tower run by a crime boss.
Heat|1995|M|Action,Crime,Thriller|English|H|A master thief and a detective circle each other in Los Angeles.
Saving Private Ryan|1998|M|War,History,Drama|English|HA|Soldiers cross Normandy to bring one paratrooper home.
Dunkirk|2017|M|War,History,Thriller|English|HA|Land, sea and air stories converge during a desperate evacuation.
1917|2019|M|War,Drama|English|A|Two soldiers carry a warning across enemy territory.
Apocalypse Now|1979|M|War,Drama|English|HA|A captain travels upriver to find a rogue colonel.
Full Metal Jacket|1987|M|War,Drama|English||Recruits are hardened in training and tested in Vietnam.
Hacksaw Ridge|2016|M|War,History,Drama|English|A|A medic who refuses to carry a weapon saves lives at Okinawa.
All Quiet on the Western Front|2022|M|War,Drama|German|A|A young German volunteer confronts the reality of the trenches.
Platoon|1986|M|War,Drama|English|HA|A new recruit is caught between two sergeants in Vietnam.
Schindler's List|1993|M|War,History,Drama|English|HA|A businessman works to save his Jewish employees during the Holocaust.
The Pianist|2002|M|War,History,Drama|English|A|A Jewish pianist struggles to survive in occupied Warsaw.
Titanic|1997|M|Romance,Drama,History|English|HA|Two passengers from different worlds fall in love aboard a doomed liner.
La La Land|2016|M|Romance,Comedy,Drama|English|HA|A pianist and an actress chase their ambitions in Los Angeles.
Pride & Prejudice|2005|M|Romance,Drama|English||Elizabeth Bennet clashes with the reserved Mr Darcy.
The Notebook|2004|M|Romance,Drama|English|H|A summer romance endures across a lifetime.
Before Sunrise|1995|M|Romance,Drama|English||Two strangers spend one night walking through Vienna.
Casablanca|1942|M|Romance,War,Drama|English|HA|A cafe owner must decide what to sacrifice for an old love.
Amelie|2001|M|Romance,Comedy|French||A shy Parisian quietly changes the lives around her.
Notting Hill|1999|M|Romance,Comedy|English||A bookshop owner's life changes when a film star walks in.
Eternal Sunshine of the Spotless Mind|2004|M|Romance,Science Fiction,Drama|English|HA|Former partners try to erase each other from memory.
Se7en|1995|M|Thriller,Mystery,Crime|English|H|Two detectives track a killer who follows the seven sins.
Gone Girl|2014|M|Thriller,Mystery,Drama|English|H|A husband becomes a suspect when his wife disappears.
The Silence of the Lambs|1991|M|Thriller,Horror,Crime|English|HA|A trainee agent seeks help from an imprisoned killer.
Shutter Island|2010|M|Thriller,Mystery|English|H|A marshal investigates a disappearance at an island asylum.
Prisoners|2013|M|Thriller,Mystery,Crime|English|H|A father takes matters into his own hands after his daughter vanishes.
Zodiac|2007|M|Thriller,Mystery,Crime|English|H|A cartoonist becomes obsessed with an unsolved murder case.
Knives Out|2019|M|Mystery,Comedy,Crime|English|H|A detective untangles a wealthy family's lies.
Memories of Murder|2003|M|Thriller,Mystery,Crime|Korean||Rural detectives hunt a serial killer.
The Shining|1980|M|Horror,Thriller|English|H|A winter caretaker unravels in an isolated hotel.
Get Out|2017|M|Horror,Thriller,Mystery|English|HA|A weekend visit to a girlfriend's parents turns sinister.
A Quiet Place|2018|M|Horror,Thriller,Science Fiction|English|H|A family survives creatures that hunt by sound.
Hereditary|2018|M|Horror,Mystery|English|H|A family is haunted after the death of its matriarch.
The Conjuring|2013|M|Horror,Mystery|English|H|Paranormal investigators help a family in a troubled farmhouse.
Alien|1979|M|Horror,Science Fiction|English|HA|A starship crew is stalked by a lethal organism.
The Exorcist|1973|M|Horror|English|HA|A mother seeks help for her possessed daughter.
It|2017|M|Horror,Adventure|English|H|Children confront a shape-shifting terror in their town.
Train to Busan|2016|M|Horror,Action,Thriller|Korean||Passengers fight to survive an outbreak aboard a train.
Inception|2010|M|Science Fiction,Action,Thriller|English|HA|A thief who steals from dreams is asked to plant an idea.
Interstellar|2014|M|Science Fiction,Adventure,Drama|English|HA|Explorers cross a wormhole to find humanity a new home.
Blade Runner 2049|2017|M|Science Fiction,Mystery,Drama|English|HA|A replicant officer uncovers a buried secret.
Arrival|2016|M|Science Fiction,Mystery,Drama|English|HA|A linguist tries to communicate with visitors from elsewhere.
Dune|2021|M|Science Fiction,Adventure|English|HA|A young heir is drawn into a war over a desert planet.
The Martian|2015|M|Science Fiction,Adventure|English|H|A stranded astronaut improvises to survive on Mars.
Back to the Future|1985|M|Science Fiction,Adventure,Comedy|English|HAF|A teenager is sent thirty years into the past.
2001: A Space Odyssey|1968|M|Science Fiction,Adventure|English|A|A mission to Jupiter tests the bond between crew and computer.
Ex Machina|2014|M|Science Fiction,Thriller|English|A|A programmer is invited to evaluate a humanlike AI.
Superbad|2007|M|Comedy|English|H|Two friends attempt one big night before graduation.
The Grand Budapest Hotel|2014|M|Comedy,Adventure|English|A|A concierge and his lobby boy are swept into a caper.
Groundhog Day|1993|M|Comedy,Romance|English|H|A weatherman relives the same day again and again.
The Hangover|2009|M|Comedy|English|H|Friends retrace a night they cannot remember to find the groom.
The Truman Show|1998|M|Comedy,Drama,Science Fiction|English|H|A man suspects his whole life is being broadcast.
Home Alone|1990|M|Comedy,Family|English|HF|A boy left behind defends his house from burglars.
Raiders of the Lost Ark|1981|M|Adventure,Action|English|HA|An archaeologist races rivals to an ancient relic.
The Lord of the Rings: The Fellowship of the Ring|2001|M|Adventure,Fantasy,Action|English|A|A hobbit sets out to destroy a ring of terrible power.
The Lord of the Rings: The Return of the King|2003|M|Adventure,Fantasy,Action|English|A|The fight for Middle-earth reaches its end.
Jurassic Park|1993|M|Adventure,Science Fiction|English|HAF|A theme park of cloned dinosaurs loses control.
Pirates of the Caribbean: The Curse of the Black Pearl|2003|M|Adventure,Fantasy,Action|English|HF|A blacksmith joins a wayward pirate to rescue a governor's daughter.
Life of Pi|2012|M|Adventure,Drama|English|AF|A boy shares a lifeboat with a tiger.
The Revenant|2015|M|Adventure,Drama,History|English|HA|A wounded frontiersman crawls toward survival and revenge.
Braveheart|1995|M|History,War,Action|English|HA|A Scottish rebel leads a revolt against English rule.
The King's Speech|2010|M|History,Drama|English|A|A reluctant monarch works to overcome his stammer.
Oppenheimer|2023|M|History,Drama,Thriller|English|HA|The physicist behind the atomic bomb faces its consequences.
Lincoln|2012|M|History,Drama|English|HA|A president fights to pass an amendment ending slavery.
12 Years a Slave|2013|M|History,Drama|English|A|A free man is kidnapped and sold into slavery.
Lawrence of Arabia|1962|M|History,War,Adventure|English|A|A British officer becomes a leader in the Arab Revolt.
Parasite|2019|M|Thriller,Comedy,Drama|Korean|A|A struggling family works its way into a wealthy household.
Spirited Away|2001|M|Animation,Family,Adventure|Japanese|AF|A girl must work in a spirit bathhouse to free her parents.
Toy Story|1995|M|Animation,Family,Comedy|English|HF|A cowboy doll feels threatened by a new space ranger.
Coco|2017|M|Animation,Family,Adventure|English|HAF|A boy visits the Land of the Dead to learn his family's story.
The Lion King|1994|M|Animation,Family,Adventure|English|HAF|An exiled cub must return to claim his place.
Up|2009|M|Animation,Family,Adventure|English|HAF|A widower flies his house toward a long-held dream.
Finding Nemo|2003|M|Animation,Family,Adventure|English|HAF|A timid fish crosses the ocean to find his son.
Paddington 2|2017|M|Family,Comedy,Adventure|English|F|A polite bear sets out to clear his name.
Sholay|1975|M|Action,Adventure|Hindi|B|Two small-time crooks are hired to catch a feared bandit.
Dilwale Dulhania Le Jayenge|1995|M|Romance,Comedy,Drama|Hindi|BF|Young love meets family tradition between Europe and Punjab.
Lagaan|2001|M|History,Drama,Adventure|Hindi|BA|Villagers stake their taxes on a cricket match.
3 Idiots|2009|M|Comedy,Drama|Hindi|BF|Friends look back on engineering college and a free-thinking classmate.
Dangal|2016|M|Drama,Family|Hindi|BF|A father trains his daughters to become champion wrestlers.
Taare Zameen Par|2007|M|Drama,Family|Hindi|BF|An art teacher recognises a struggling child's gift.
Zindagi Na Milegi Dobara|2011|M|Comedy,Adventure,Romance|Hindi|B|Three friends take a road trip through Spain.
Gully Boy|2019|M|Drama,Music|Hindi|B|A young man from Mumbai finds his voice in rap.
Andhadhun|2018|M|Thriller,Mystery,Comedy|Hindi|B|A pianist is tangled in a murder he may have witnessed.
Swades|2004|M|Drama|Hindi|B|A NASA engineer rediscovers his roots in rural India.
Queen|2013|M|Comedy,Drama|Hindi|B|A jilted bride takes her honeymoon alone.
Barfi!|2012|M|Romance,Comedy,Drama|Hindi|B|A charming young man finds love without many words.
Crash Landing on You|2019|S|Romance,Comedy,Drama|Korean|K|An heiress paraglides into North Korea.
Goblin|2016|S|Romance,Fantasy,Drama|Korean|K|An immortal searches for the bride who can end his curse.
Vincenzo|2021|S|Crime,Comedy,Drama|Korean|K|A mafia lawyer takes on a corrupt conglomerate.
Reply 1988|2015|S|Comedy,Drama,Family|Korean|KF|Neighbouring families share life on one Seoul street.
Signal|2016|S|Thriller,Mystery,Crime|Korean|K|A radio links detectives across time.
Kingdom|2019|S|Horror,History,Thriller|Korean|K|A crown prince investigates a mysterious plague.
Extraordinary Attorney Woo|2022|S|Drama,Comedy|Korean|K|A brilliant autistic lawyer starts at a top firm.
Squid Game|2021|S|Thriller,Drama|Korean|K|Debt-ridden players risk their lives in children's games.
Mr. Sunshine|2018|S|History,Romance,Drama|Korean|K|A soldier returns to Korea as the nation is threatened.
Hospital Playlist|2020|S|Drama,Comedy|Korean|K|Five doctors balance friendship and medicine.
Dirilis: Ertugrul|2014|S|History,Action,Adventure|Turkish|T|A tribal leader fights to secure a homeland.
Kurulus: Osman|2019|S|History,Action,Drama|Turkish|T|Ertugrul's son builds the foundations of a state.
Magnificent Century|2011|S|History,Drama,Romance|Turkish|T|Intrigue fills the court of Suleiman the Magnificent.
Ezel|2009|S|Crime,Thriller,Drama|Turkish|T|A betrayed man returns with a new face to take revenge.
Kara Sevda|2015|S|Romance,Drama|Turkish|T|A love divided by class and obsession.
Ask-i Memnu|2008|S|Romance,Drama|Turkish|T|A forbidden affair shakes a wealthy Istanbul household.
Erkenci Kus|2018|S|Romance,Comedy|Turkish|T|A daydreamer falls for her boss at an advertising agency.
Icerde|2016|S|Crime,Action,Drama|Turkish|T|Separated brothers end up on opposite sides of the law.
Breaking Bad|2008|S|Crime,Drama,Thriller|English|HA|A chemistry teacher turns to making drugs.
Stranger Things|2016|S|Science Fiction,Horror,Mystery|English|H|Children confront strange forces after a friend disappears.
The Crown|2016|S|History,Drama|English|A|The reign of Elizabeth II unfolds across decades.
Sherlock|2010|S|Mystery,Crime,Drama|English|A|A modern Holmes solves cases in London.
Dark|2017|S|Science Fiction,Mystery,Thriller|German||A missing child exposes secrets spanning generations.
Money Heist|2017|S|Crime,Thriller,Action|Spanish||A mastermind leads a heist on the Royal Mint of Spain.
The Office|2005|S|Comedy|English|HA|A film crew follows the staff of a paper company.
Friends|1994|S|Comedy,Romance|English|HA|Six friends navigate life in New York.
Game of Thrones|2011|S|Fantasy,Adventure,Drama|English|HA|Noble houses battle for a throne.
Chernobyl|2019|S|History,Drama,Thriller|English|A|Workers and scientists confront a nuclear disaster.
Band of Brothers|2001|S|War,History,Drama|English|A|A company of paratroopers fights across Europe.
The Mandalorian|2019|S|Science Fiction,Adventure,Action|English|HF|A lone bounty hunter protects a mysterious child.
Planet Earth|2006|S|Documentary|English|AF|A sweeping portrait of life across the planet's habitats.
Our Planet|2019|S|Documentary|English|AF|Wildlife and the pressures on its habitats.
The Last Dance|2020|S|Documentary,Sport|English|A|The story of the 1990s Chicago Bulls.
Free Solo|2018|M|Documentary,Adventure|English|A|A climber attempts El Capitan without ropes.
My Octopus Teacher|2020|M|Documentary|English|AF|A diver forms an unusual bond with an octopus.
March of the Penguins|2005|M|Documentary,Family|French|AF|Emperor penguins endure an Antarctic breeding season.
13th|2016|M|Documentary,History|English|A|An examination of race and imprisonment in the United States.
Man on Wire|2008|M|Documentary,History|English|A|A high-wire walk between the Twin Towers is retold.
"""

GENRE_CATEGORY = {
    "Action": "Action Movies", "War": "War Movies", "Romance": "Romantic Movies", "Thriller": "Thriller & Mystery",
    "Mystery": "Thriller & Mystery", "Horror": "Horror", "Science Fiction": "Science Fiction", "Comedy": "Comedy",
    "Adventure": "Adventure", "History": "Historical Movies", "Documentary": "Documentaries", "Family": "Family Entertainment",
}
TAG_CATEGORY = {"H": "Hollywood", "B": "Bollywood", "K": "Korean Dramas", "T": "Turkish Series",
                "A": "Award-Winning Movies", "F": "Family Entertainment"}
# Categories whose name says "Movies" only take movies
MOVIE_ONLY = {"Action Movies", "War Movies", "Romantic Movies", "Historical Movies", "Award-Winning Movies"}


def categories_for(genres, tags, kind):
    names = {GENRE_CATEGORY[g] for g in genres.split(",") if g in GENRE_CATEGORY}
    names |= {TAG_CATEGORY[t] for t in tags}
    return sorted(n for n in names if kind == "movie" or n not in MOVIE_ONLY)


def iter_titles():
    for line in DATA.strip().splitlines():
        title, year, kind, genres, language, tags, description = line.split("|")
        kind = "movie" if kind == "M" else "series"
        yield {"title": title, "year": int(year), "content_type": kind, "genres": genres, "language": language,
               "description": description, "categories": categories_for(genres, tags, kind)}
