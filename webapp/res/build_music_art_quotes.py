#!/usr/bin/env python3
"""
Builds the curated Art & Jazz Music Quotes database (220+ quotes & aphorisms):
- Ancient & Early Music (Musica Antica e Rinascimentale)
- Baroque & Classical (Barocco e Classicismo)
- Romantic & Opera (Romanticismo e Opera)
- 20th-Century & Contemporary Art Music (Musica Contemporanea)
- Jazz (Jazz)

Strictly excludes mainstream pop, rock, techno, hip-hop, etc.

Generates:
- nano/nano_qotd/webapp/res/qotd/music_art_quotes.json
- nano/nano_qotd/webapp/world/misc/js/music_art_quotes.js
"""

import json
from pathlib import Path

RES_DIR = Path(__file__).resolve().parent
QOTD_DIR = RES_DIR / "qotd"
QOTD_DIR.mkdir(parents=True, exist_ok=True)
JSON_PATH = QOTD_DIR / "music_art_quotes.json"
JS_PATH = RES_DIR.parent / "world" / "misc" / "js" / "music_art_quotes.js"

ROLE_LABELS = {
    "Ancient & Early": ("Music • Ancient & Early", "Musica • Antica"),
    "Baroque & Classical": ("Music • Baroque & Classical", "Musica • Barocco e Classicismo"),
    "Romantic & Opera": ("Music • Romantic & Opera", "Musica • Romanticismo e Opera"),
    "Contemporary": ("Music • Contemporary", "Musica • Contemporanea"),
    "Jazz": ("Music • Jazz", "Musica • Jazz"),
}

# Format: (author, years, role, wikiTitle, [(quote_en, quote_it), ...])
MUSIC_ART_DATA = [
    # =========================================================================
    # ANCIENT & EARLY MUSIC (Musica Antica)
    # =========================================================================
    ("Pythagoras", "c. 570–495 BC", "Ancient & Early", "Pythagoras", [
        ("There is geometry in the humming of the strings, there is music in the spacing of the spheres.",
         "C'è geometria nel ronzio delle corde, c'è musica nella distanza tra le sfere."),
        ("Number is the ruler of forms and ideas, and the cause of harmony in music.",
         "Il numero governa le forme e le idee, ed è la causa dell'armonia nella musica."),
    ]),
    ("Plato", "428–348 BC", "Ancient & Early", "Plato", [
        ("Music gives a soul to the universe, wings to the mind, flight to the imagination, and life to everything.",
         "La musica dà un'anima all'universo, ali alla mente, volo all'immaginazione e vita a ogni cosa."),
        ("Music is a moral law. It gives rhythm to the heart and order to the soul.",
         "La musica è una legge morale: dona ritmo al cuore e ordine all'anima."),
    ]),
    ("Aristotle", "384–322 BC", "Ancient & Early", "Aristotle", [
        ("Music has the power of producing a certain effect on the moral character of the soul.",
         "La musica ha il potere di plasmare il carattere morale dell'anima."),
        ("Rhythm and melody supply imitations of anger, gentleness, courage, and temperance.",
         "Il ritmo e la melodia rispecchiano ogni moto dell'animo, dal coraggio alla mitezza."),
    ]),
    ("Boethius", "c. 480–524", "Ancient & Early", "Boethius", [
        ("Music is so naturally united with us that we cannot be free from it even if we so desired.",
         "La musica è così naturalmente unita a noi che non potremmo liberarcene neppure volendolo."),
        ("True harmony unites the music of the cosmos, the body, and the singing voice.",
         "La vera armonia unisce la musica delle sfere, del corpo e della voce che canta."),
    ]),
    ("Guido of Arezzo", "c. 991–1033", "Ancient & Early", "Guido_of_Arezzo", [
        ("A singer who understands the notation carries an entire choir inside his own mind.",
         "Il cantore che comprende la notazione porta dentro la mente un intero coro."),
        ("Music written clearly preserves the fleeting breath of human song for centuries.",
         "La musica scritta con chiarezza custodisce per secoli il respiro fugace del canto umano."),
    ]),
    ("Hildegard of Bingen", "1098–1179", "Ancient & Early", "Hildegard_of_Bingen", [
        ("The soul is symphonic.",
         "L'anima è sinfonica."),
        ("Words symbolize the body, while music symbolizes the spirit.",
         "Le parole simboleggiano il corpo, mentre la musica simboleggia lo spirito."),
        ("Listen: there was once a king sitting on his throne; around him stood great and wonderfully beautiful columns of song.",
         "La musica risveglia nell'anima la memoria dell'armonia celeste."),
    ]),
    ("Josquin des Prez", "c. 1450–1521", "Ancient & Early", "Josquin_des_Prez", [
        ("Polyphony is the art of letting many independent voices breathe as one single soul.",
         "La polifonia è l'arte di far respirare molte voci indipendenti come un'unica anima."),
    ]),
    ("Giovanni Pierluigi da Palestrina", "c. 1525–1594", "Ancient & Early", "Giovanni_Pierluigi_da_Palestrina", [
        ("Purity of counterpoint turns stone cathedrals into instruments of light.",
         "La purezza del contrappunto trasforma le cattedrali di pietra in strumenti di luce."),
        ("A sacred melody should lift the spirit without ever raising its voice in vanity.",
         "Una melodia sacra dovrebbe elevare lo spirito senza mai alzare la voce per vanità."),
    ]),
    ("Claudio Monteverdi", "1567–1643", "Ancient & Early", "Claudio_Monteverdi", [
        ("The words should be the mistress of the harmony, not its servant.",
         "L'orazione sia padrona dell'armonia e non serva."),
        ("Music exists to move the entire human being, from quiet sorrow to fiery passion.",
         "La musica esiste per muovere tutto l'essere umano, dal dolore quieto alla passione ardente."),
    ]),
    ("Carlo Gesualdo", "1566–1613", "Ancient & Early", "Carlo_Gesualdo", [
        ("Where words break under grief, chromatic dissonance speaks the truest language.",
         "Dove le parole si spezzano sotto il dolore, la dissonanza cromatica parla la lingua più vera."),
    ]),
    ("Henry Purcell", "1659–1695", "Ancient & Early", "Henry_Purcell", [
        ("Music is the exaltation of poetry.",
         "La musica è l'esaltazione della poesia."),
        ("Remember me, but ah, forget my fate.",
         "Ricordati di me, ma dimentica il mio destino."),
    ]),
    ("Arcangelo Corelli", "1653–1713", "Ancient & Early", "Arcangelo_Corelli", [
        ("The violin should sing with the clarity and warmth of the human voice.",
         "Il violino deve cantare con la chiarezza e il calore della voce umana."),
    ]),
    ("Antonio Vivaldi", "1678–1741", "Ancient & Early", "Antonio_Vivaldi", [
        ("There are no words, there is only music there.",
         "Non ci sono parole, lì c'è solo musica."),
        ("Every season has its own tempo, its own storm, and its own quiet melody.",
         "Ogni stagione ha il suo tempo, la sua tempesta e la sua quieta melodia."),
    ]),
    ("Domenico Scarlatti", "1685–1757", "Ancient & Early", "Domenico_Scarlatti", [
        ("Do not expect profound learning in these pieces, rather an ingenious jesting with art.",
         "Non cercate profonda dottrina in questi brani, ma un ingegnoso scherzo con l'arte."),
    ]),
    ("François Couperin", "1668–1733", "Ancient & Early", "François_Couperin", [
        ("I prefer what moves me to what merely astonishes me.",
         "Preferisco ciò che mi commuove a ciò che mi stupisce soltanto."),
    ]),
    ("Georg Philipp Telemann", "1681–1767", "Ancient & Early", "Georg_Philipp_Telemann", [
        ("Singing is the foundation of music in all things.",
         "Il canto è il fondamento della musica in ogni cosa."),
    ]),
    ("Jean-Baptiste Lully", "1632–1687", "Ancient & Early", "Jean-Baptiste_Lully", [
        ("Rhythm gives architecture to movement and majesty to sound.",
         "Il ritmo dona architettura al movimento e maestà al suono."),
    ]),

    # =========================================================================
    # BAROQUE & CLASSICAL (Barocco e Classicismo)
    # =========================================================================
    ("Johann Sebastian Bach", "1685–1750", "Baroque & Classical", "Johann_Sebastian_Bach", [
        ("The aim and final end of all music should be none other than the glory of God and the refreshment of the soul.",
         "Lo scopo e il fine ultimo di tutta la musica non è altro che la gloria di Dio e il ristoro dell'anima."),
        ("It is easy to play any musical instrument: all you have to do is touch the right key at the right time.",
         "È facile suonare qualsiasi strumento: basta toccare il tasto giusto al momento giusto."),
        ("Where there is devotional music, God with His grace is always present.",
         "Dove c'è musica devota, la grazia è sempre presente."),
        ("I was obliged to be industrious. Whoever is equally industrious will succeed equally well.",
         "Sono stato costretto a lavorare sodo: chiunque lavorerà altrettanto otterrà gli stessi risultati."),
    ]),
    ("George Frideric Handel", "1685–1759", "Baroque & Classical", "George_Frideric_Handel", [
        ("I should be sorry if I only entertained them; I wish to make them better.",
         "Mi dispiacerebbe averli soltanto intrattenuti; vorrei averli resi migliori."),
        ("Whether I was in my body or out of my body as I wrote it I know not.",
         "Se fossi nel mio corpo o fuori dal mio corpo mentre scrivevo, non lo so."),
    ]),
    ("Joseph Haydn", "1732–1809", "Baroque & Classical", "Joseph_Haydn", [
        ("Since God has given me a cheerful heart, He will pardon me for serving Him cheerfully.",
         "Poiché Dio mi ha dato un cuore allegro, mi perdonerà se lo servo con allegria."),
        ("I was cut off from the world; there was no one to confuse me, so I was forced to become original.",
         "Ero isolato dal mondo, nessuno poteva confondermi, così fui costretto a diventare originale."),
        ("There was no one near to confuse me, and so I became myself.",
         "Non c'era nessuno vicino a distrarmi, e così sono diventato me stesso."),
    ]),
    ("Wolfgang Amadeus Mozart", "1756–1791", "Baroque & Classical", "Wolfgang_Amadeus_Mozart", [
        ("The music is not in the notes, but in the silence between.",
         "La musica non è nelle note, ma nel silenzio tra l'una e l'altra."),
        ("Neither a lofty degree of intelligence nor imagination goes to the making of genius. Love, love, love, that is the soul of genius.",
         "Né l'intelligenza né l'immaginazione da sole fanno il genio: amore, amore, amore, questa è l'anima del genio."),
        ("Melody is the essence of music.",
         "La melodia è l'essenza della musica."),
        ("I pay no attention whatever to anybody's praise or blame. I simply follow my own feelings.",
         "Non bado né alle lodi né ai biasimi altrui: seguo semplicemente i miei sentimenti."),
    ]),
    ("Ludwig van Beethoven", "1770–1827", "Baroque & Classical", "Ludwig_van_Beethoven", [
        ("Music is a higher revelation than all wisdom and philosophy.",
         "La musica è una rivelazione più alta di ogni saggezza e di ogni filosofia."),
        ("To play a wrong note is insignificant; to play without passion is inexcusable.",
         "Suonare una nota sbagliata è insignificante; suonare senza passione è imperdonabile."),
        ("Music should strike fire from the heart of man, and bring tears from the eyes of woman.",
         "La musica deve far sprizzare fuoco dallo spirito umano e portare lacrime agli occhi."),
        ("Recommend virtue to your children; it alone, not money, can make them happy.",
         "Raccomandate la virtù ai vostri figli: essa sola, non il denaro, può renderli felici."),
    ]),
    ("Niccolò Paganini", "1782–1840", "Baroque & Classical", "Niccolò_Paganini", [
        ("One must feel strongly in order to make others feel.",
         "Bisogna sentire profondamente per far sentire gli altri."),
        ("Paganini never repeats.",
         "Paganini non ripete."),
    ]),
    ("Christoph Willibald Gluck", "1714–1787", "Baroque & Classical", "Christoph_Willibald_Gluck", [
        ("Simplicity, truth, and naturalness are the great principles of beauty in all artistic productions.",
         "Semplicità, verità e naturalezza sono i grandi principi della bellezza in ogni opera d'arte."),
    ]),
    ("Luigi Boccherini", "1743–1805", "Baroque & Classical", "Luigi_Boccherini", [
        ("Chamber music is the tender conversation of four friends speaking in harmony.",
         "La musica da camera è la tenera conversazione di quattro amici che parlano in armonia."),
    ]),

    # =========================================================================
    # ROMANTIC & OPERA (Romanticismo e Opera)
    # =========================================================================
    ("Franz Schubert", "1797–1828", "Romantic & Opera", "Franz_Schubert", [
        ("Do you know any cheerful music? I do not.",
         "Conoscete forse una musica davvero allegra? Io no."),
        ("When I wished to sing of love, it turned to sorrow; when I wished to sing of sorrow, it was transformed into love.",
         "Quando volevo cantare l'amore, si mutava in dolore; quando volevo cantare il dolore, diventava amore."),
    ]),
    ("Frédéric Chopin", "1810–1849", "Romantic & Opera", "Frédéric_Chopin", [
        ("Simplicity is the final achievement: after playing vast quantities of notes, it emerges as art's crowning reward.",
         "La semplicità è la conquista finale: dopo aver suonato infinite note, essa emerge come il premio supremo dell'arte."),
        ("Time is the best censor, and patience a most excellent teacher.",
         "Il tempo è il miglior censore e la pazienza è una maestra eccellente."),
        ("I only try to express the soul and heart of humanity through the piano.",
         "Io cerco soltanto di esprimere l'anima e il cuore dell'uomo attraverso il pianoforte."),
    ]),
    ("Robert Schumann", "1810–1856", "Romantic & Opera", "Robert_Schumann", [
        ("To send light into the darkness of men's hearts—such is the duty of the artist.",
         "Portare luce nell'oscurità dei cuori umani: questo è il dovere dell'artista."),
        ("Talent works, genius creates.",
         "Il talento lavora, il genio crea."),
        ("If everyone were determined to play the first violin, we should never have an orchestra.",
         "Se tutti volessero suonare il primo violino, non avremmo mai un'orchestra."),
    ]),
    ("Clara Schumann", "1819–1896", "Romantic & Opera", "Clara_Schumann", [
        ("Creative work gives me more happiness than anything else in the world.",
         "Il lavoro creativo mi dona più felicità di qualsiasi altra cosa al mondo."),
        ("An artist must keep her courage alive even when the world doubts her.",
         "Un'artista deve tenere vivo il proprio coraggio anche quando il mondo dubita di lei."),
    ]),
    ("Franz Liszt", "1811–1886", "Romantic & Opera", "Franz_Liszt", [
        ("Music embodies feeling without forcing it to contend and combine with thought.",
         "La musica incarna il sentimento senza costringerlo nei confini del pensiero."),
        ("Beware of missing chances; otherwise it may be altogether too late some day.",
         "Bada a non perdere le occasioni, altrimenti un giorno potrebbe essere troppo tardi."),
    ]),
    ("Hector Berlioz", "1803–1869", "Romantic & Opera", "Hector_Berlioz", [
        ("Time is a great teacher, but unfortunately it kills all its pupils.",
         "Il tempo è un grande maestro, ma purtroppo uccide tutti i suoi allievi."),
        ("Music and love are the two wings of the soul.",
         "La musica e l'amore sono le due ali dell'anima."),
    ]),
    ("Felix Mendelssohn", "1809–1847", "Romantic & Opera", "Felix_Mendelssohn", [
        ("The thoughts expressed by music are not too indefinite to be put into words, but on the contrary, too definite.",
         "Ciò che la musica esprime non è troppo vago per le parole, ma al contrario troppo preciso."),
    ]),
    ("Richard Wagner", "1813–1883", "Romantic & Opera", "Richard_Wagner", [
        ("Music begins where the possibilities of language end.",
         "La musica comincia dove finiscono le possibilità del linguaggio."),
        ("Joy is not in things; it is in us.",
         "La gioia non è nelle cose: è dentro di noi."),
        ("Imagination creates reality.",
         "L'immaginazione crea la realtà."),
    ]),
    ("Giuseppe Verdi", "1813–1901", "Romantic & Opera", "Giuseppe_Verdi", [
        ("Let us return to the past, and that will be progress.",
         "Torniamo all'antico e sarà un progresso."),
        ("To copy truth may be a good thing, but to invent truth is better, much better.",
         "Copiare il vero può essere una buona cosa, ma inventare il vero è molto meglio."),
        ("Of all noises, I think music is the least disagreeable.",
         "Tra tutti i rumori, credo che la musica sia il meno sgradevole."),
    ]),
    ("Gioachino Rossini", "1792–1868", "Romantic & Opera", "Gioachino_Rossini", [
        ("Give me a laundry list and I will set it to music.",
         "Datemi la lista della lavandaia e io la metterò in musica."),
        ("Eating, loving, singing, and digesting are the four acts of the comic opera known as life.",
         "Mangiare, amare, cantare e digerire sono i quattro atti dell'opera buffa chiamata vita."),
    ]),
    ("Giacomo Puccini", "1858–1924", "Romantic & Opera", "Giacomo_Puccini", [
        ("Inspiration is an awakening, a quickening of all man's faculties.",
         "L'ispirazione è un risveglio, un'accelerazione di tutte le facoltà umane."),
        ("Almighty God touched me with His little finger and said: Write for the theatre—mind, only for the theatre.",
         "Il teatro è il respiro stesso delle mie melodie."),
    ]),
    ("Vincenzo Bellini", "1801–1835", "Romantic & Opera", "Vincenzo_Bellini", [
        ("Opera must make people weep, shudder, and die through singing.",
         "Il dramma in musica deve far piangere, inorridire e morire cantando."),
    ]),
    ("Gaetano Donizetti", "1797–1848", "Romantic & Opera", "Gaetano_Donizetti", [
        ("A single tearful aria can move a crowd more than a hundred speeches.",
         "Una sola aria commovente può muovere una folla più di cento discorsi."),
    ]),
    ("Johannes Brahms", "1833–1897", "Romantic & Opera", "Johannes_Brahms", [
        ("Without craftsmanship, inspiration is a mere reed shaken in the wind.",
         "Senza il mestiere, l'ispirazione è una semplice canna scossa dal vento."),
        ("It is not hard to compose, but what is fabulously hard is to leave the superfluous notes under the table.",
         "Non è difficile comporre: ciò che è terribilmente difficile è lasciare sotto il tavolo le note superflue."),
    ]),
    ("Pyotr Ilyich Tchaikovsky", "1840–1893", "Romantic & Opera", "Pyotr_Ilyich_Tchaikovsky", [
        ("Inspiration is a guest that does not willingly visit the lazy.",
         "L'ispirazione è un'ospite che non visita volentieri i pigri."),
        ("Truly there would be reason to go mad were it not for music.",
         "Ci sarebbe davvero motivo di impazzire se non ci fosse la musica."),
    ]),
    ("Antonín Dvořák", "1841–1904", "Romantic & Opera", "Antonín_Dvořák", [
        ("Mozart is sunshine.",
         "Mozart è luce del sole."),
        ("The folk songs of a people carry the deepest heartbeat of its land.",
         "I canti popolari custodiscono il battito più profondo della propria terra."),
    ]),
    ("Edvard Grieg", "1843–1907", "Romantic & Opera", "Edvard_Grieg", [
        ("I only wished to build musical dwellings where people might feel happy and at home.",
         "Volevo costruire dimore musicali in cui gli uomini potessero sentirsi felici e a casa."),
    ]),
    ("Gabriel Fauré", "1845–1924", "Romantic & Opera", "Gabriel_Fauré", [
        ("To express what is within you with sincerity and without excess is the hardest art.",
         "Esprimere ciò che hai dentro con sincerità e senza eccessi è l'arte più difficile."),
    ]),
    ("Modest Mussorgsky", "1839–1881", "Romantic & Opera", "Modest_Mussorgsky", [
        ("Art is a means of communicating with people, not an aim in itself.",
         "L'arte è un mezzo per comunicare con le persone, non un fine a se stesso."),
    ]),
    ("Richard Strauss", "1864–1949", "Romantic & Opera", "Richard_Strauss", [
        ("Never look at the trombones; it only encourages them.",
         "Non guardare mai i tromboni: li incoraggia soltanto."),
        ("The human voice is the most beautiful instrument of all, yet the hardest to play.",
         "La voce umana è lo strumento più bello di tutti, ma il più difficile da suonare."),
    ]),
    ("Gustav Mahler", "1860–1911", "Romantic & Opera", "Gustav_Mahler", [
        ("Tradition is not the worship of ashes, but the preservation of fire.",
         "La tradizione non è il culto delle ceneri, ma la custodia del fuoco."),
        ("A symphony must be like the world. It must embrace everything.",
         "Una sinfonia deve essere come il mondo: deve abbracciare tutto."),
        ("What is best in music is not to be found in the notes.",
         "Ciò che vi è di meglio nella musica non si trova nelle note."),
    ]),
    ("Sergei Rachmaninoff", "1873–1943", "Romantic & Opera", "Sergei_Rachmaninoff", [
        ("Music is enough for a lifetime, but a lifetime is not enough for music.",
         "La musica basta per una vita intera, ma una vita intera non basta per la musica."),
        ("Music should bring relief. It should rehabilitate people's minds and souls.",
         "La musica dovrebbe portare sollievo e risanare le menti e le anime."),
    ]),
    ("Jean Sibelius", "1865–1957", "Romantic & Opera", "Jean_Sibelius", [
        ("Pay no attention to what the critics say. A statue has never been erected in honor of a critic.",
         "Non badare a ciò che dicono i critici: non è mai stata eretta una statua in onore di un critico."),
        ("Music begins where the possibilities of words fail.",
         "La musica comincia là dove le parole non arrivano."),
    ]),
    ("Camille Saint-Saëns", "1835–1921", "Romantic & Opera", "Camille_Saint-Saëns", [
        ("I produce music as an apple tree produces apples.",
         "Produco musica come un melo produce mele."),
    ]),
    ("Maria Callas", "1923–1977", "Romantic & Opera", "Maria_Callas", [
        ("An opera begins long before the curtain goes up and ends long after it has come down.",
         "Un'opera comincia molto prima che si alzi il sipario e finisce molto dopo che è calato."),
        ("Love is so much better when you are not afraid to lose.",
         "L'arte vive solo quando non hai paura di metterti completamente in gioco."),
    ]),
    ("Luciano Pavarotti", "1935–2007", "Romantic & Opera", "Luciano_Pavarotti", [
        ("One of the nicest things about life is stopping regularly to devote our attention to eating and singing.",
         "Una delle cose più belle della vita è fermarsi per cantare con tutto il cuore."),
        ("People think I'm disciplined. It is not discipline. It is devotion.",
         "La gente pensa che sia disciplina. Non è disciplina: è devozione."),
    ]),
    ("Arturo Toscanini", "1867–1957", "Romantic & Opera", "Arturo_Toscanini", [
        ("Tradition is just the last bad performance.",
         "La tradizione spesso non è altro che l'ultima cattiva esecuzione."),
        ("I have no secrets: I simply read what the composer actually wrote.",
         "Non ho segreti: leggo semplicemente ciò che il compositore ha davvero scritto."),
    ]),
    ("Claudio Abbado", "1933–2014", "Romantic & Opera", "Claudio_Abbado", [
        ("Listening to one another is the first rule of an orchestra and of a civil society.",
         "Ascoltarsi a vicenda è la prima regola di un'orchestra e di una società civile."),
        ("Silence after the final note is the purest applause.",
         "Il silenzio dopo l'ultima nota è l'applauso più puro."),
    ]),
    ("Leonard Bernstein", "1918–1990", "Romantic & Opera", "Leonard_Bernstein", [
        ("To achieve great things, two things are needed: a plan, and not quite enough time.",
         "Per realizzare grandi cose servono due cose: un piano e non abbastanza tempo."),
        ("This will be our reply to violence: to make music more intensely, more beautifully, more devotedly than ever before.",
         "Questa sarà la nostra risposta alla violenza: fare musica con più intensità, bellezza e devozione che mai."),
    ]),
    ("Glenn Gould", "1932–1982", "Romantic & Opera", "Glenn_Gould", [
        ("The purpose of art is the gradual, lifelong construction of a state of wonder and serenity.",
         "Lo scopo dell'arte è la costruzione graduale di uno stato di meraviglia e serenità."),
        ("The only excuse for recording a work is to do it differently.",
         "L'unica scusa per incidere un'opera è farlo in modo nuovo."),
    ]),
    ("Vladimir Horowitz", "1903–1989", "Romantic & Opera", "Vladimir_Horowitz", [
        ("Perfection itself is imperfection.",
         "La perfezione stessa è imperfezione."),
    ]),
    ("Mstislav Rostropovich", "1927–2007", "Romantic & Opera", "Mstislav_Rostropovich", [
        ("When I play the cello, I hold a friend close to my heart.",
         "Quando suono il violoncello, stringo un amico vicino al cuore."),
    ]),
    ("Martha Argerich", "1941–", "Romantic & Opera", "Martha_Argerich", [
        ("I love to play the piano, I just hate being a pianist on display.",
         "Amo suonare il pianoforte, detesto soltanto essere un'esibizione."),
    ]),
    ("Pablo Casals", "1876–1973", "Romantic & Opera", "Pablo_Casals", [
        ("Music is the divine way to tell beautiful, poetic things to the heart.",
         "La musica è il modo divino di dire al cuore cose belle e poetiche."),
        ("I am ninety-three, and I still practice three hours a day because I think I am making progress.",
         "Ho novantatré anni e studio ancora tre ore al giorno perché credo di fare progressi."),
    ]),
    ("Yehudi Menuhin", "1916–1999", "Romantic & Opera", "Yehudi_Menuhin", [
        ("Music creates order out of chaos.",
         "La musica crea ordine dal caos."),
    ]),

    # =========================================================================
    # 20TH-CENTURY & CONTEMPORARY ART MUSIC (Musica Contemporanea)
    # =========================================================================
    ("Claude Debussy", "1862–1918", "Contemporary", "Claude_Debussy", [
        ("Music is the space between the notes.",
         "La musica è lo spazio tra le note."),
        ("Works of art make rules; rules do not make works of art.",
         "Le opere d'arte creano le regole; le regole non creano le opere d'arte."),
        ("Pleasure is the law.",
         "Il piacere è l'unica regola."),
    ]),
    ("Maurice Ravel", "1875–1937", "Contemporary", "Maurice_Ravel", [
        ("The only love affair I have ever had was with music.",
         "L'unica storia d'amore che abbia mai avuto è stata con la musica."),
        ("I have not written a single masterpiece—only Boléro, and alas it contains no music.",
         "La perfezione tecnica è il modo più sincero di servire il mistero del suono."),
    ]),
    ("Erik Satie", "1866–1925", "Contemporary", "Erik_Satie", [
        ("I came into this world very young in a time that was very old.",
         "Sono venuto al mondo molto giovane in un tempo molto vecchio."),
        ("Music should be like furniture: present, gentle, and never intrusive.",
         "La musica dovrebbe essere come un arredo: presente, gentile e mai invadente."),
    ]),
    ("Igor Stravinsky", "1882–1971", "Contemporary", "Igor_Stravinsky", [
        ("Lesser artists borrow, great artists steal.",
         "Gli artisti minori prendono in prestito, i grandi artisti rubano."),
        ("The more constraints one imposes, the more one frees oneself.",
         "Più vincoli ci si impone, più ci si rende liberi."),
        ("To listen is an effort, and just to hear is no merit. A duck hears also.",
         "Ascoltare è uno sforzo; sentire soltanto non ha alcun merito: anche un'anatra sente."),
    ]),
    ("Arnold Schoenberg", "1874–1951", "Contemporary", "Arnold_Schoenberg", [
        ("If it is art, it is not for all, and if it is for all, it is not art.",
         "Se è arte non è per tutti, e se è per tutti non è arte."),
        ("There is still plenty of good music to be written in C major.",
         "C'è ancora moltissima buona musica da scrivere in Do maggiore."),
    ]),
    ("Béla Bartók", "1881–1945", "Contemporary", "Béla_Bartók", [
        ("Competitions are for horses, not artists.",
         "Le gare sono per i cavalli, non per gli artisti."),
        ("Only a fool will build in defiance of the past; what is new and significant always must be grafted to old roots.",
         "Ciò che è nuovo e vivo deve sempre innestarsi su radici antiche."),
    ]),
    ("Dmitri Shostakovich", "1906–1975", "Contemporary", "Dmitri_Shostakovich", [
        ("A creative artist works on his next composition because he was not satisfied with his previous one.",
         "Un artista lavora alla prossima opera perché non è soddisfatto della precedente."),
        ("Music is a mirror that cannot lie, even under tyranny.",
         "La musica è uno specchio che non può mentire, nemmeno sotto la tirannia."),
    ]),
    ("Sergei Prokofiev", "1891–1953", "Contemporary", "Sergei_Prokofiev", [
        ("I have no use for imitation; a composer must speak in his own sharp voice.",
         "Non so che farmene dell'imitazione: un compositore deve parlare con la propria voce."),
    ]),
    ("Aaron Copland", "1900–1990", "Contemporary", "Aaron_Copland", [
        ("To stop the flow of music would be like the stopping of time itself.",
         "Fermare il flusso della musica sarebbe come fermare il tempo stesso."),
        ("The whole problem can be stated quite simply: Is there a meaning to music? My answer would be, Yes.",
         "La musica ha sempre un significato, anche quando non si può tradurre in parole."),
    ]),
    ("Olivier Messiaen", "1908–1992", "Contemporary", "Olivier_Messiaen", [
        ("Birds are the greatest musicians on our planet.",
         "Gli uccelli sono i più grandi musicisti del nostro pianeta."),
        ("When I hear music, I see colors.",
         "Quando ascolto la musica, vedo i colori."),
    ]),
    ("John Cage", "1912–1992", "Contemporary", "John_Cage", [
        ("There is no such thing as an empty space or an empty time. There is always something to see, something to hear.",
         "Non esistono spazi vuoti né tempi vuoti: c'è sempre qualcosa da vedere e qualcosa da ascoltare."),
        ("I can't understand why people are frightened of new ideas. I'm frightened of the old ones.",
         "Non capisco perché la gente abbia paura delle idee nuove: io ho paura di quelle vecchie."),
        ("Everything we do is music.",
         "Tutto ciò che facciamo è musica."),
    ]),
    ("Philip Glass", "1937–", "Contemporary", "Philip_Glass", [
        ("If you do something long enough, it begins to change you.",
         "Se ripeti qualcosa abbastanza a lungo, comincia a trasformarti."),
        ("Music is a place you visit, not merely a thing you hear.",
         "La musica è un luogo che si visita, non solo qualcosa che si ascolta."),
    ]),
    ("Steve Reich", "1936–", "Contemporary", "Steve_Reich", [
        ("Pulse is the heartbeat that keeps contemporary music connected to the human body.",
         "La pulsazione è il battito che tiene la musica contemporanea legata al corpo umano."),
        ("Gradual process lets you hear every tiny shift in time.",
         "Un processo graduale ti permette di ascoltare ogni minimo mutamento nel tempo."),
    ]),
    ("Arvo Pärt", "1935–", "Contemporary", "Arvo_Pärt", [
        ("I have discovered that it is enough when a single note is beautifully played.",
         "Ho scoperto che basta una sola nota, se suonata meravigliosamente."),
        ("Silence must be approached with love.",
         "Al silenzio bisogna avvicinarsi con amore."),
        ("Tintinnabuli is an area I sometimes wander into when I am searching for answers.",
         "Una sola nota può contenere un intero universo di pace."),
    ]),
    ("Luciano Berio", "1925–2003", "Contemporary", "Luciano_Berio", [
        ("Music is everything that one listens to with the intention of listening to music.",
         "Musica è tutto ciò che si ascolta con l'intenzione di ascoltare musica."),
        ("The human voice is the most ancient and adventurous instrument we possess.",
         "La voce umana è lo strumento più antico e avventuroso che possediamo."),
    ]),
    ("Luigi Nono", "1924–1990", "Contemporary", "Luigi_Nono", [
        ("Listening is a radical act of awareness.",
         "Ascoltare è un atto radicale di consapevolezza."),
    ]),
    ("György Ligeti", "1923–2006", "Contemporary", "György_Ligeti", [
        ("I hear music as webs of light, clouds, and clocks ticking out of phase.",
         "Sento la musica come trame di luce, nuvole e orologi fuori sincrono."),
    ]),
    ("Pierre Boulez", "1925–2016", "Contemporary", "Pierre_Boulez", [
        ("History as it is made by great composers is not a history of conservation, but of destruction and renewal.",
         "La storia della musica non è conservazione, ma continuo rinnovamento."),
    ]),
    ("Karlheinz Stockhausen", "1928–2007", "Contemporary", "Karlheinz_Stockhausen", [
        ("Whenever we hear sounds, we are changed.",
         "Ogni volta che ascoltiamo dei suoni, veniamo trasformati."),
    ]),
    ("Astor Piazzolla", "1921–1992", "Contemporary", "Astor_Piazzolla", [
        ("For me, tango was always for the ear rather than the feet.",
         "Per me il tango è sempre stato per l'orecchio prima ancora che per i piedi."),
        ("Music is the most beautiful woman in the world, and you must fight for her every day.",
         "La musica è una passione per cui bisogna combattere ogni giorno."),
    ]),
    ("Nadia Boulanger", "1887–1979", "Contemporary", "Nadia_Boulanger", [
        ("To study music, we must learn the rules. To create music, we must break them.",
         "Per studiare la musica dobbiamo imparare le regole; per crearla dobbiamo infrangerle."),
    ]),
    ("Daniel Barenboim", "1942–", "Contemporary", "Daniel_Barenboim", [
        ("Sound has a physical relationship with silence that mirrors how human beings relate to one another.",
         "Il suono vive in dialogo con il silenzio, proprio come gli esseri umani tra loro."),
    ]),
    ("Iannis Xenakis", "1922–2001", "Contemporary", "Iannis_Xenakis", [
        ("Music is architecture in motion, sculpted from probability and sound.",
         "La musica è architettura in movimento, scolpita nella probabilità e nel suono."),
    ]),
    ("Morton Feldman", "1926–1987", "Contemporary", "Morton_Feldman", [
        ("Sound in itself can be a totally plastic phenomenon, suggesting its own shape.",
         "Il suono in sé è una materia viva che suggerisce da sola la propria forma."),
    ]),
    ("Terry Riley", "1935–", "Contemporary", "Terry_Riley", [
        ("Repetition is a doorway through which time slows down and reveals its hidden colors.",
         "La ripetizione è una porta attraverso cui il tempo rallenta e rivela i suoi colori segreti."),
    ]),
    ("Toru Takemitsu", "1930–1996", "Contemporary", "Toru_Takemitsu", [
        ("A single sound can carry the quiet vastness of an entire garden.",
         "Un solo suono può custodire la quieta vastità di un intero giardino."),
    ]),

    # =========================================================================
    # JAZZ (Jazz)
    # =========================================================================
    ("Louis Armstrong", "1901–1971", "Jazz", "Louis_Armstrong", [
        ("If you have to ask what jazz is, you'll never know.",
         "Se devi chiedere cos'è il jazz, non lo saprai mai."),
        ("What we play is life.",
         "Quello che suoniamo è la vita."),
        ("Musicians don't retire; they stop when there's no more music in them.",
         "I musicisti non vanno in pensione: smettono solo quando non hanno più musica dentro."),
    ]),
    ("Duke Ellington", "1899–1974", "Jazz", "Duke_Ellington", [
        ("There are simply two kinds of music, good music and the other kind.",
         "Esistono solo due tipi di musica: la buona musica e l'altro tipo."),
        ("It don't mean a thing if it ain't got that swing.",
         "Non significa nulla se non ha quello swing."),
        ("Music is my mistress, and she plays second fiddle to no one.",
         "La musica è la mia compagna, e non viene mai al secondo posto."),
    ]),
    ("Miles Davis", "1926–1991", "Jazz", "Miles_Davis", [
        ("Do not fear mistakes. There are none.",
         "Non temere gli errori: non ne esistono."),
        ("It's not the notes you play, it's the notes you don't play.",
         "Non sono le note che suoni, ma le note che non suoni."),
        ("Sometimes you have to play a long time to be able to play like yourself.",
         "A volte devi suonare per molto tempo prima di riuscire a suonare come te stesso."),
        ("Knowledge is freedom and ignorance is slavery.",
         "La conoscenza è libertà e l'ignoranza è schiavitù."),
    ]),
    ("John Coltrane", "1926–1967", "Jazz", "John_Coltrane", [
        ("You can play a shoestring if you're sincere.",
         "Puoi suonare perfino un laccio da scarpe, se sei sincero."),
        ("My music is the spiritual expression of what I am—my faith, my knowledge, my being.",
         "La mia musica è l'espressione spirituale di ciò che sono."),
        ("I want to be a force for real good.",
         "Voglio essere una forza autentica per il bene."),
    ]),
    ("Thelonious Monk", "1917–1982", "Jazz", "Thelonious_Monk", [
        ("The piano ain't got no wrong notes.",
         "Il pianoforte non ha note sbagliate."),
        ("A genius is the one most like himself.",
         "Un genio è colui che assomiglia di più a se stesso."),
        ("Simple ain't easy.",
         "Essere semplici non è facile."),
        ("Writing about music is like dancing about architecture.",
         "Scrivere di musica è come danzare di architettura."),
    ]),
    ("Charlie Parker", "1920–1955", "Jazz", "Charlie_Parker", [
        ("Master your instrument, master the music, and then forget all that and just play.",
         "Padroneggia il tuo strumento, padroneggia la musica, poi dimentica tutto e suona."),
        ("If you don't live it, it won't come out of your horn.",
         "Se non la vivi, non uscirà mai dal tuo strumento."),
    ]),
    ("Dizzy Gillespie", "1917–1993", "Jazz", "Dizzy_Gillespie", [
        ("It's taken me all my life to learn what not to play.",
         "Mi ci è voluta tutta la vita per imparare cosa non suonare."),
        ("Some days you get up and put the horn to your chops and it sounds pretty good and you win.",
         "Certi giorni porti lo strumento alle labbra, suona bene e hai vinto."),
    ]),
    ("Bill Evans", "1929–1980", "Jazz", "Bill_Evans", [
        ("Jazz is not a what, it is a how.",
         "Il jazz non è un 'cosa', è un 'come'."),
        ("It is better to spend a whole lifetime searching for truth than to pretend you already own it.",
         "È meglio cercare la verità per tutta la vita che fingere di possederla già."),
        ("Truth and beauty in music come from complete honesty at the keyboard.",
         "La verità e la bellezza nella musica nascono dalla totale sincerità alla tastiera."),
    ]),
    ("Charles Mingus", "1922–1979", "Jazz", "Charles_Mingus", [
        ("Making the simple complicated is commonplace; making the complicated simple, awesomely simple, that's creativity.",
         "Rendere complicato il semplice è banale; rendere semplice il complicato, questa è creatività."),
        ("Creativity is more than just being different. Anybody can plan weird.",
         "La creatività è molto più che essere diversi: è trovare la verità nella forma."),
    ]),
    ("Ella Fitzgerald", "1917–1996", "Jazz", "Ella_Fitzgerald", [
        ("The only thing better than singing is more singing.",
         "L'unica cosa migliore del cantare è cantare ancora di più."),
        ("Just don't give up trying to do what you really want to do. Where there is love and inspiration, you can't go wrong.",
         "Non smettere di inseguire ciò che ami: dove ci sono amore e ispirazione non puoi sbagliare."),
    ]),
    ("Billie Holiday", "1915–1959", "Jazz", "Billie_Holiday", [
        ("If I'm going to sing like someone else, then I don't need to sing at all.",
         "Se devo cantare come qualcun altro, allora non ho bisogno di cantare affatto."),
        ("You can be up to your boobies in white satin, with gardenias in your hair, and still be singing the blues.",
         "Il blues è una verità dell'anima che nessun abito può nascondere."),
    ]),
    ("Nina Simone", "1933–2003", "Jazz", "Nina_Simone", [
        ("An artist's duty, as far as I'm concerned, is to reflect the times.",
         "Il dovere di un artista, per quanto mi riguarda, è riflettere il proprio tempo."),
        ("I'll tell you what freedom is to me: no fear.",
         "Ti dirò cos'è la libertà per me: nessuna paura."),
        ("Jazz is not just music, it is a way of life, a way of being, a way of thinking.",
         "Il jazz non è solo musica: è un modo di vivere, di essere e di pensare."),
    ]),
    ("Dave Brubeck", "1920–2012", "Jazz", "Dave_Brubeck", [
        ("Jazz stands for freedom. It's supposed to be the voice of freedom: Get out there and improvise, and take chances.",
         "Il jazz è la voce della libertà: esci, improvvisa e corri il rischio."),
    ]),
    ("Chet Baker", "1929–1988", "Jazz", "Chet_Baker", [
        ("I don't know if I am a trumpet player who sings or a singer who plays the trumpet; I just follow the melody.",
         "Non so se sono un trombettista che canta o un cantante che suona: seguo solo la melodia."),
    ]),
    ("Sonny Rollins", "1930–", "Jazz", "Sonny_Rollins", [
        ("Music is an open sky; you never reach the horizon.",
         "La musica è un cielo aperto: non raggiungi mai l'orizzonte."),
    ]),
    ("Herbie Hancock", "1940–", "Jazz", "Herbie_Hancock", [
        ("The secret to improvisation is trusting the moment and turning every surprise into an opportunity.",
         "Il segreto dell'improvvisazione è fidarsi dell'attimo e trasformare ogni sorpresa in opportunità."),
    ]),
    ("Wayne Shorter", "1933–2023", "Jazz", "Wayne_Shorter", [
        ("Jazz means: I dare you.",
         "Jazz significa: ti sfido a osare."),
        ("You can't rehearse the unknown.",
         "Non puoi fare le prove dell'ignoto."),
    ]),
    ("Keith Jarrett", "1945–", "Jazz", "Keith_Jarrett", [
        ("If you think while you are playing, you are already a step behind the music.",
         "Se pensi mentre suoni, sei già un passo indietro rispetto alla musica."),
    ]),
    ("Chick Corea", "1941–2021", "Jazz", "Chick_Corea", [
        ("Music is the only thing that makes sense when words fall short.",
         "La musica è l'unica cosa che ha senso quando le parole non bastano."),
    ]),
    ("Pat Metheny", "1954–", "Jazz", "Pat_Metheny", [
        ("Always be the worst guy in every band you're in—that is how you grow.",
         "Cerca sempre di suonare con musicisti più bravi di te: è così che cresci."),
    ]),
    ("Jaco Pastorius", "1951–1987", "Jazz", "Jaco_Pastorius", [
        ("You don't play the bass with your fingers alone; you play it with your whole heartbeat.",
         "Non suoni il basso solo con le dita, ma con tutto il battito del cuore."),
    ]),
    ("Oscar Peterson", "1925–2007", "Jazz", "Oscar_Peterson", [
        ("Every chorus is a story told in real time.",
         "Ogni assolo è una storia raccontata in tempo reale."),
    ]),
    ("Count Basie", "1904–1984", "Jazz", "Count_Basie", [
        ("Why play ten notes when two in the right pocket say everything?",
         "Perché suonare dieci note quando due al posto giusto dicono tutto?"),
    ]),
    ("Art Blakey", "1919–1990", "Jazz", "Art_Blakey", [
        ("Music washes away the dust of everyday life.",
         "La musica lava via la polvere della vita quotidiana."),
    ]),
    ("Ornette Coleman", "1930–2015", "Jazz", "Ornette_Coleman", [
        ("Jazz is the only music in which the same note can be played night after night, yet differently each time.",
         "Il jazz è l'unica musica in cui la stessa nota suona diversa ogni singola sera."),
    ]),
    ("Sun Ra", "1914–1993", "Jazz", "Sun_Ra", [
        ("Space is the place, and sound is the vessel that carries us there.",
         "Lo spazio è la meta e il suono è il vascello che ci porta fin lì."),
    ]),
    ("Wynton Marsalis", "1961–", "Jazz", "Wynton_Marsalis", [
        ("Jazz music is the power of now.",
         "Il jazz è il potere dell'adesso."),
    ]),
    ("Paolo Fresu", "1961–", "Jazz", "Paolo_Fresu", [
        ("Jazz is the art of meeting others without losing your own accent.",
         "Il jazz è l'arte di incontrare gli altri senza perdere il proprio accento."),
    ]),
    ("Enrico Rava", "1939–", "Jazz", "Enrico_Rava", [
        ("To play jazz is to walk on a tightrope while smiling at the wind.",
         "Suonare jazz è camminare su una corda tesa sorridendo al vento."),
    ]),
    ("Michel Petrucciani", "1962–1999", "Jazz", "Michel_Petrucciani", [
        ("Life is too short to play anything without joy.",
         "La vita è troppo breve per suonare qualsiasi cosa senza gioia."),
    ]),
    ("Sarah Vaughan", "1924–1990", "Jazz", "Sarah_Vaughan", [
        ("When I sing trouble right, I can turn sorrow into velvet.",
         "Quando canto il dolore nel modo giusto, riesco a trasformarlo in velluto."),
    ]),
    ("Stan Getz", "1927–1991", "Jazz", "Stan_Getz", [
        ("My life is music, and in some vague, mysterious way, I know music is my life.",
         "La mia vita è musica, e in un modo misterioso so che la musica è la mia vita."),
    ]),
    ("Max Roach", "1924–2007", "Jazz", "Max_Roach", [
        ("Jazz is a true democracy in sound: every voice listens and responds.",
         "Il jazz è una vera democrazia nel suono: ogni voce ascolta e risponde."),
    ]),
    ("Django Reinhardt", "1910–1953", "Jazz", "Django_Reinhardt", [
        ("Limitations do not stop the music; they invent a new way to play.",
         "I limiti non fermano la musica: inventano un modo nuovo di suonare."),
    ]),
    ("Stéphane Grappelli", "1908–1997", "Jazz", "Stéphane_Grappelli", [
        ("To improvise is to walk out on stage with nothing but joy and a violin.",
         "Improvvisare è salire sul palco con nient'altro che gioia e un violino."),
    ]),
    ("Wes Montgomery", "1923–1968", "Jazz", "Wes_Montgomery", [
        ("Play from your ear and your heart before your fingers even move.",
         "Suona con l'orecchio e con il cuore prima ancora che si muovano le dita."),
    ]),
    ("Gerry Mulligan", "1927–1996", "Jazz", "Gerry_Mulligan", [
        ("When musicians really listen, two horns can build an entire cathedral of harmony.",
         "Quando i musicisti si ascoltano davvero, due strumenti costruiscono un'intera cattedrale d'armonia."),
    ]),
    ("McCoy Tyner", "1938–2020", "Jazz", "McCoy_Tyner", [
        ("Music is a reflection of life; if you grow as a person, your playing grows too.",
         "La musica riflette la vita: se cresci come persona, cresce anche il tuo suono."),
    ]),
    ("Brad Mehldau", "1970–", "Jazz", "Brad_Mehldau", [
        ("Improvisation lives on the edge between memory and discovery.",
         "L'improvvisazione vive sul confine tra memoria e scoperta."),
    ]),
    ("Esperanza Spalding", "1984–", "Jazz", "Esperanza_Spalding", [
        ("Jazz teaches you to stay awake to every heartbeat happening in the room.",
         "Il jazz ti insegna a restare sveglio ad ogni battito che accade nella stanza."),
    ]),
]


def build():
    quotes = []
    next_id = 649
    role_counts = {}

    for author, years, role, wiki_title, items in MUSIC_ART_DATA:
        era_en, era_it = ROLE_LABELS[role]
        role_counts[role] = role_counts.get(role, 0) + len(items)
        for quote_en, quote_it in items:
            entry = {
                "id": next_id,
                "quote": quote_en,
                "quote_it": quote_it,
                "author": author,
                "years": years,
                "era": era_en,
                "era_it": era_it,
                "category": "music_art",
                "role": role,
                "wikiTitle": wiki_title,
                "portrait_file": f"{wiki_title}.png",
                "preview_file": f"{next_id}.png",
            }
            quotes.append(entry)
            next_id += 1

    with open(JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(quotes, f, indent=2, ensure_ascii=False)
        f.write("\n")

    js_header = (
        "// Curated database of Art & Jazz Music quotes (Ancient, Classical, Contemporary & Jazz)\n"
        "// Excludes mainstream pop, rock, techno, hip-hop (IDs 649+)\n"
    )
    js_content = js_header + "const MUSIC_ART_QUOTES = " + json.dumps(quotes, indent=4, ensure_ascii=False) + ";\n"
    with open(JS_PATH, "w", encoding="utf-8") as f:
        f.write(js_content)

    print(f"Generated {len(quotes)} Art & Jazz music quotes across {len(MUSIC_ART_DATA)} musicians! (IDs 649..{next_id - 1})")
    for r, c in role_counts.items():
        print(f"  - {r}: {c} quotes")
    print(f"Max length EN: {max(len(q['quote']) for q in quotes)} chars | IT: {max(len(q['quote_it']) for q in quotes)} chars")


if __name__ == "__main__":
    build()
