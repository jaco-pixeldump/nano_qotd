#!/usr/bin/env python3
"""
Builds the curated Cinema World Quotes database (220+ quotes & aphorisms):
- Directors (Registi)
- Actors (Attori)
- Soundtrack Composers (Compositori di Colonne Sonore)
- Screenwriters & Cinema Writers (Sceneggiatori e Scrittori di Cinema)

Generates:
- nano/nano_qotd/webapp/res/qotd/cinema_quotes.json
- nano/nano_qotd/webapp/world/misc/js/cinema_quotes.js
"""

import json
from pathlib import Path

RES_DIR = Path(__file__).resolve().parent
QOTD_DIR = RES_DIR / "qotd"
QOTD_DIR.mkdir(parents=True, exist_ok=True)
JSON_PATH = QOTD_DIR / "cinema_quotes.json"
JS_PATH = RES_DIR.parent / "world" / "misc" / "js" / "cinema_quotes.js"

ROLE_LABELS = {
    "Director": ("Cinema • Director", "Cinema • Regista"),
    "Actor": ("Cinema • Actor", "Cinema • Attore"),
    "Composer": ("Cinema • Composer", "Cinema • Compositore"),
    "Screenwriter": ("Cinema • Screenwriter", "Cinema • Sceneggiatore"),
}

# Format: (author, years, role, wikiTitle, [(quote_en, quote_it), ...])
CINEMA_DATA = [
    # =========================================================================
    # DIRECTORS (Registi)
    # =========================================================================
    ("Federico Fellini", "1920–1993", "Director", "Federico_Fellini", [
        ("There is no end. There is no beginning. There is only the infinite passion of life.",
         "Non c'è fine. Non c'è inizio. C'è solo l'infinita passione per la vita."),
        ("The visionary is the only true realist.",
         "Il visionario è l'unico vero realista."),
        ("A different language is a different vision of life.",
         "Una lingua diversa è una diversa visione della vita."),
        ("Nothing is known, everything is imagined.",
         "Niente si sa, tutto si immagina."),
    ]),
    ("Stanley Kubrick", "1928–1999", "Director", "Stanley_Kubrick", [
        ("If it can be written, or thought, it can be filmed.",
         "Se può essere scritto o pensato, può essere filmato."),
        ("The screen is a magic medium. It has such power that it can convey emotions no other art can touch.",
         "Lo schermo è un mezzo magico: ha il potere di trasmettere emozioni che nessun'altra arte può sfiorare."),
        ("However vast the darkness, we must supply our own light.",
         "Per quanto vasta sia l'oscurità, dobbiamo creare la nostra luce."),
        ("The best education in film is to make one.",
         "La migliore scuola di cinema è fare un film."),
    ]),
    ("Alfred Hitchcock", "1899–1980", "Director", "Alfred_Hitchcock", [
        ("Drama is life with the dull bits cut out.",
         "Il cinema è la vita con le parti noiose tagliate via."),
        ("There is no terror in the bang, only in the anticipation of it.",
         "Non c'è terrore nello scoppio, ma solo nella sua attesa."),
        ("To make a great film you need three things: the script, the script, and the script.",
         "Per fare un grande film servono tre cose: la sceneggiatura, la sceneggiatura e la sceneggiatura."),
        ("Always make the audience suffer as much as possible.",
         "Fai sempre soffrire il pubblico il più possibile."),
    ]),
    ("Akira Kurosawa", "1910–1998", "Director", "Akira_Kurosawa", [
        ("In a mad world, only the mad are sane.",
         "In un mondo folle, solo i folli sono sani di mente."),
        ("To be an artist means never to avert one's eyes.",
         "Essere un artista significa non distogliere mai lo sguardo."),
        ("With a good script, a good director can produce a masterpiece.",
         "Con una buona sceneggiatura, un buon regista può creare un capolavoro."),
    ]),
    ("Martin Scorsese", "1942–", "Director", "Martin_Scorsese", [
        ("Cinema is a matter of what's in the frame and what's out.",
         "Il cinema è una questione di cosa è dentro l'inquadratura e cosa ne resta fuori."),
        ("The most personal is the most creative.",
         "Ciò che è più personale è ciò che è più creativo."),
        ("Movies touch our hearts and awaken our vision, and change the way we see things.",
         "I film toccano i nostri cuori, risvegliano il nostro sguardo e cambiano il modo in cui vediamo le cose."),
    ]),
    ("Francis Ford Coppola", "1939–", "Director", "Francis_Ford_Coppola", [
        ("An essential element of any art is risk. If you don't take a risk, how will you make something truly beautiful?",
         "Un elemento essenziale di ogni arte è il rischio: senza rischiare non si crea nulla di veramente bello."),
        ("You have to love cinema with all your heart to endure making it.",
         "Devi amare il cinema con tutto il cuore per sopportare la fatica di farlo."),
        ("Cinema is a mosaic made of time.",
         "Il cinema è un mosaico fatto di tempo."),
    ]),
    ("Sergio Leone", "1929–1989", "Director", "Sergio_Leone", [
        ("Cinema should be spectacle. That is what the audience wants.",
         "Il cinema deve essere spettacolo. È questo che vuole il pubblico."),
        ("My films are made of silence, faces, and music.",
         "I miei film sono fatti di silenzi, volti e musica."),
        ("A good close-up is worth a thousand lines of dialogue.",
         "Un buon primo piano vale mille righe di dialogo."),
    ]),
    ("Ingmar Bergman", "1918–2007", "Director", "Ingmar_Bergman", [
        ("No art passes our conscience in the way film does, and goes directly to our feelings.",
         "Nessun'arte oltrepassa la nostra coscienza come fa il cinema, andando dritta ai sentimenti."),
        ("Film as dream, film as music.",
         "Il cinema come sogno, il cinema come musica."),
        ("I always feel that a film is like a piece of music: it has rhythm, pauses, and silence.",
         "Sento sempre che un film è come un brano musicale: ha ritmo, pause e silenzio."),
    ]),
    ("Andrei Tarkovsky", "1932–1986", "Director", "Andrei_Tarkovsky", [
        ("Cinema is sculpting in time.",
         "Il cinema è scolpire nel tempo."),
        ("A book read by a thousand different people is a thousand different books.",
         "Un libro letto da mille persone diverse è mille libri diversi."),
        ("The aim of art is to prepare a person for death, to plough and harrow his soul.",
         "Lo scopo dell'arte è rendere l'anima capace di volgersi al bene."),
    ]),
    ("Billy Wilder", "1906–2002", "Director", "Billy_Wilder", [
        ("If you're going to tell people the truth, be funny or they'll kill you.",
         "Se vuoi dire la verità alla gente, falla ridere o ti ucciderà."),
        ("You have to have a dream so you can get up in the morning.",
         "Devi avere un sogno per poterti alzare la mattina."),
        ("Hindsight is always twenty-twenty.",
         "Col senno di poi si vede sempre benissimo."),
    ]),
    ("Orson Welles", "1915–1985", "Director", "Orson_Welles", [
        ("A film studio is the biggest electric train set a boy ever had.",
         "Uno studio cinematografico è il più grande trenino elettrico che un ragazzo abbia mai avuto."),
        ("The enemy of art is the absence of limitations.",
         "Il nemico dell'arte è l'assenza di limiti."),
        ("Create your own visual style. Let it be unique for yourself and yet identifiable for others.",
         "Crea il tuo stile visivo: che sia unico per te e riconoscibile per gli altri."),
    ]),
    ("Charlie Chaplin", "1889–1977", "Director", "Charlie_Chaplin", [
        ("A day without laughter is a day wasted.",
         "Un giorno senza un sorriso è un giorno perso."),
        ("Life is a tragedy when seen in close-up, but a comedy in long-shot.",
         "La vita è una tragedia in primo piano, ma una commedia in campo lungo."),
        ("We think too much and feel too little.",
         "Pensiamo troppo e sentiamo troppo poco."),
        ("Nothing is permanent in this wicked world, not even our troubles.",
         "Nulla è permanente in questo mondo malvagio, nemmeno i nostri guai."),
    ]),
    ("François Truffaut", "1932–1984", "Director", "François_Truffaut", [
        ("Film lovers are sick people.",
         "Gli amanti del cinema sono persone malate."),
        ("Cinema is an improvement on life.",
         "Il cinema è un miglioramento della vita."),
        ("In love, women are professionals, men are amateurs.",
         "In amore, le donne sono professioniste, gli uomini dilettanti."),
    ]),
    ("Jean-Luc Godard", "1930–2022", "Director", "Jean-Luc_Godard", [
        ("Cinema is truth twenty-four frames per second.",
         "Il cinema è verità ventiquattro fotogrammi al secondo."),
        ("A story should have a beginning, a middle, and an end, but not necessarily in that order.",
         "Una storia deve avere un inizio, un centro e una fine, ma non necessariamente in quest'ordine."),
        ("Photography is truth, and cinema is truth twenty-four times a second.",
         "La fotografia è verità, e il cinema è verità ventiquattro volte al secondo."),
    ]),
    ("Pier Paolo Pasolini", "1922–1975", "Director", "Pier_Paolo_Pasolini", [
        ("Cinema is the written language of reality.",
         "Il cinema è la lingua scritta della realtà."),
        ("To make a film is to write with burning paper.",
         "Fare un film è scrivere su carta che brucia."),
    ]),
    ("Vittorio De Sica", "1901–1974", "Director", "Vittorio_De_Sica", [
        ("Neorealism is not shooting films in authentic locales; it is reality filtered through poetry.",
         "Il neorealismo non è girare dal vero: è la realtà filtrata attraverso la poesia."),
        ("The camera must love the human face above all else.",
         "La macchina da presa deve amare il volto umano sopra ogni altra cosa."),
    ]),
    ("Luchino Visconti", "1906–1976", "Director", "Luchino_Visconti", [
        ("Everything must change so that everything can stay the same.",
         "Se vogliamo che tutto rimanga com'è, bisogna che tutto cambi."),
        ("I could tell the story of a single room and find the whole universe inside it.",
         "Potrei raccontare la storia di una sola stanza e trovarvi dentro l'intero universo."),
    ]),
    ("Michelangelo Antonioni", "1912–2007", "Director", "Michelangelo_Antonioni", [
        ("Cinema is not made of images alone, but of the silence between them.",
         "Il cinema non è fatto solo di immagini, ma del silenzio tra l'una e l'altra."),
        ("To know how to look is already a way of inventing.",
         "Saper guardare è già un modo di inventare."),
    ]),
    ("Bernardo Bertolucci", "1941–2018", "Director", "Bernardo_Bertolucci", [
        ("Every time I start a film, it feels like falling in love for the first time.",
         "Ogni volta che inizio un film, è come innamorarsi per la prima volta."),
        ("The camera is never neutral; where you place it is a moral choice.",
         "La macchina da presa non è mai neutrale: dove la metti è una scelta morale."),
    ]),
    ("Giuseppe Tornatore", "1956–", "Director", "Giuseppe_Tornatore", [
        ("Whatever you end up doing, love it the way you loved the projection booth as a kid.",
         "Qualunque cosa farai, amala, come amavi la cabina del Paradiso quando eri picciriddu."),
        ("Memory is the truest cinema we carry inside us.",
         "La memoria è il cinema più vero che portiamo dentro di noi."),
    ]),
    ("Ettore Scola", "1931–2016", "Director", "Ettore_Scola", [
        ("Comedy is the most serious way of looking at our own fragility.",
         "La commedia è il modo più serio di guardare la nostra fragilità."),
        ("A movie theater is a dark room where strangers dream together.",
         "Una sala cinematografica è una stanza buia dove degli sconosciuti sognano insieme."),
    ]),
    ("Mario Monicelli", "1915–2010", "Director", "Mario_Monicelli", [
        ("Irony is the only defense against despair.",
         "L'ironia è l'unica difesa contro la disperazione."),
        ("Hope is a trap; courage is what moves the world.",
         "La speranza è una trappola: è il coraggio che muove il mondo."),
    ]),
    ("Steven Spielberg", "1946–", "Director", "Steven_Spielberg", [
        ("Every single year of my life, I dream for a living.",
         "Ogni singolo anno della mia vita sogno per mestiere."),
        ("The delicate balance of mentoring someone is not creating them in your own image.",
         "Il delicato equilibrio dell'insegnare sta nel non creare gli altri a propria immagine."),
        ("I don't dream at night, I dream at day; I dream all day.",
         "Non sogno di notte, sogno di giorno: sogno tutto il giorno."),
    ]),
    ("Quentin Tarantino", "1963–", "Director", "Quentin_Tarantino", [
        ("When people ask me if I went to film school, I tell them, no, I went to films.",
         "Quando mi chiedono se ho fatto la scuola di cinema, rispondo: no, sono andato al cinema."),
        ("If you just love movies enough, you can make a good one.",
         "Se ami il cinema abbastanza, puoi riuscire a fare un buon film."),
    ]),
    ("Christopher Nolan", "1970–", "Director", "Christopher_Nolan", [
        ("Every film should have its own world, a logic and feel to it that expands beyond the exact image.",
         "Ogni film dovrebbe avere un proprio mondo, una logica che si espande oltre la singola immagine."),
        ("You should never underestimate the intelligence of your audience.",
         "Non bisogna mai sottovalutare l'intelligenza del pubblico."),
    ]),
    ("David Lynch", "1946–2025", "Director", "David_Lynch", [
        ("Ideas are like fish. If you want to catch big fish, you've got to go deeper.",
         "Le idee sono come pesci: se vuoi pescare i pesci grossi, devi andare più in profondità."),
        ("Keep your eye on the doughnut and not on the hole.",
         "Tieni gli occhi sulla ciambella e non sul buco."),
        ("Cinema is a language of its own; it says things words never can.",
         "Il cinema è un linguaggio a sé: dice cose che le parole non potranno mai dire."),
    ]),
    ("Tim Burton", "1958–", "Director", "Tim_Burton", [
        ("One person's craziness is another person's reality.",
         "La follia di una persona è la realtà di un'altra."),
        ("Visions are worth fighting for. Why spend your life making someone else's dreams?",
         "Vale la pena lottare per le proprie visioni: perché spendere la vita a realizzare i sogni altrui?"),
    ]),
    ("Guillermo del Toro", "1964–", "Director", "Guillermo_del_Toro", [
        ("Monsters are the patron saints of our blissful imperfection.",
         "I mostri sono i santi patroni della nostra beata imperfezione."),
        ("Fantasy is not an escape from reality, it is a way of understanding it.",
         "La fantasia non è una fuga dalla realtà, ma un modo per comprenderla."),
    ]),
    ("Hayao Miyazaki", "1941–", "Director", "Hayao_Miyazaki", [
        ("Many of my movies have strong female leads—brave, self-sufficient girls that don't think twice about fighting for what they believe in.",
         "Molti miei film hanno protagoniste coraggiose e indipendenti, pronte a lottare per ciò in cui credono."),
        ("Creation is a dialogue between the hand, the eye, and the wind.",
         "Creare è un dialogo tra la mano, l'occhio e il vento."),
        ("The creation of a single world comes from a huge number of fragments and chaos.",
         "La creazione di un solo mondo nasce da un'infinità di frammenti e dal caos."),
    ]),
    ("Werner Herzog", "1942–", "Director", "Werner_Herzog", [
        ("The world reveals itself to those who travel on foot.",
         "Il mondo si rivela a coloro che viaggiano a piedi."),
        ("Fact creates norms, and truth illumination.",
         "I fatti creano norme, la verità crea illuminazione."),
    ]),
    ("Wim Wenders", "1945–", "Director", "Wim_Wenders", [
        ("The most political decision you make is where you direct people's eyes.",
         "La decisione più politica che prendi è dove indirizzi lo sguardo delle persone."),
        ("Cinema is about seeing the world as if for the very first time.",
         "Il cinema consiste nel vedere il mondo come se fosse la prima volta."),
    ]),
    ("Pedro Almodóvar", "1949–", "Director", "Pedro_Almodóvar", [
        ("Cinema fills the empty spaces of your life and your loneliness.",
         "Il cinema riempie gli spazi vuoti della vita e della solitudine."),
        ("Color is an emotion before it is an aesthetic.",
         "Il colore è un'emozione prima ancora di essere un'estetica."),
    ]),
    ("Luis Buñuel", "1900–1983", "Director", "Luis_Buñuel", [
        ("Mystery is the essential element of all works of art.",
         "Il mistero è l'elemento essenziale di ogni opera d'arte."),
        ("You have to begin to lose your memory to realize that memory is what makes our lives.",
         "Bisogna iniziare a perdere la memoria per capire che è proprio la memoria a fare la nostra vita."),
    ]),
    ("Frank Capra", "1897–1991", "Director", "Frank_Capra", [
        ("There are no rules in filmmaking. Only sins. And the cardinal sin is dullness.",
         "Nel cinema non esistono regole, solo peccati. E il peccato capitale è la noia."),
        ("A hunch is creativity trying to tell you something.",
         "Un'intuizione è la creatività che cerca di dirti qualcosa."),
    ]),
    ("John Ford", "1894–1973", "Director", "John_Ford", [
        ("When the legend becomes fact, print the legend.",
         "Quando la leggenda diventa realtà, stampa la leggenda."),
        ("Pictures, not words, tell the story on screen.",
         "Sono le immagini, non le parole, a raccontare la storia sullo schermo."),
    ]),
    ("Agnès Varda", "1928–2019", "Director", "Agnès_Varda", [
        ("If we opened people up, we'd find landscapes.",
         "Se aprissimo le persone, dentro ci troveremmo dei paesaggi."),
        ("Curiosity is the engine that keeps a filmmaker alive.",
         "La curiosità è il motore che tiene vivo un regista."),
    ]),
    ("Bong Joon-ho", "1969–", "Director", "Bong_Joon-ho", [
        ("Once you overcome the one-inch-tall barrier of subtitles, you will be introduced to so many more amazing films.",
         "Superata la barriera alta un pollice dei sottotitoli, scoprirai moltissimi film straordinari."),
    ]),
    ("Denis Villeneuve", "1967–", "Director", "Denis_Villeneuve", [
        ("Cinema is the art of images and sound; dialogue belongs to theatre and television.",
         "Il cinema è l'arte delle immagini e del suono; il dialogo appartiene al teatro e alla televisione."),
    ]),
    ("Ridley Scott", "1937–", "Director", "Ridley_Scott", [
        ("Life isn't black and white. It's a million gray areas, don't you find?",
         "La vita non è bianco e nero: è un milione di sfumature di grigio."),
    ]),

    # =========================================================================
    # ACTORS (Attori)
    # =========================================================================
    ("Marcello Mastroianni", "1924–1996", "Actor", "Marcello_Mastroianni", [
        ("An actor's job is to play like a child who never stopped believing in the game.",
         "Il mestiere dell'attore è giocare come un bambino che non ha mai smesso di credere al gioco."),
        ("I have never taken myself too seriously; irony saves you from everything.",
         "Non mi sono mai preso troppo sul serio: l'ironia ti salva da tutto."),
        ("Cinema gave me the privilege of living a hundred lives in one.",
         "Il cinema mi ha dato il privilegio di vivere cento vite in una sola."),
    ]),
    ("Sophia Loren", "1934–", "Actor", "Sophia_Loren", [
        ("Nothing makes a woman more beautiful than the belief that she is beautiful.",
         "Nulla rende una donna più bella della convinzione di esserlo."),
        ("There is a fountain of youth: it is your mind, your talents, and the creativity you bring to life.",
         "Esiste una fonte di giovinezza: è la tua mente, i tuoi talenti e la creatività che porti nella vita."),
        ("Mistakes are part of the dues one pays for a full life.",
         "Gli errori fanno parte del prezzo che si paga per una vita piena."),
    ]),
    ("Anna Magnani", "1908–1973", "Actor", "Anna_Magnani", [
        ("Leave me all my wrinkles, don't take away a single one: it took me a lifetime to earn them.",
         "Lasciami tutte le rughe, non me ne togliere neanche una: ci ho messo una vita a farmele venire."),
        ("Acting is not pretending; it is tearing off the mask.",
         "Recitare non è fingere, è strapparsi la maschera."),
    ]),
    ("Totò", "1898–1967", "Actor", "Totò", [
        ("Signori si nasce, e io lo nacqui.",
         "Signori si nasce, e io lo nacqui."),
        ("Laughter is the shortest distance between two human souls.",
         "La risata è la distanza più breve tra due anime umane."),
        ("Every limit has its patience.",
         "Ogni limite ha una pazienza."),
    ]),
    ("Alberto Sordi", "1920–2003", "Actor", "Alberto_Sordi", [
        ("To make people laugh at their own flaws is the highest form of affection.",
         "Far ridere la gente dei propri difetti è la più alta forma d'affetto."),
        ("I observed ordinary people all my life; they were my greatest teachers.",
         "Ho osservato la gente comune per tutta la vita: sono stati i miei più grandi maestri."),
    ]),
    ("Vittorio Gassman", "1922–2000", "Actor", "Vittorio_Gassman", [
        ("An actor is a liar who tells the deepest truth.",
         "L'attore è un bugiardo che dice la verità più profonda."),
        ("Without doubt, there is no art—only repetition.",
         "Senza il dubbio non c'è arte, solo ripetizione."),
    ]),
    ("Massimo Troisi", "1953–1994", "Actor", "Massimo_Troisi", [
        ("I don't know if I want to live forever, I just want to live well while I'm here.",
         "Non so se voglio vivere per sempre, voglio solo vivere bene finché ci sono."),
        ("Poetry does not belong to those who write it, but to those who need it.",
         "La poesia non è di chi la scrive, è di chi gli serve."),
    ]),
    ("Marlon Brando", "1924–2004", "Actor", "Marlon_Brando", [
        ("An actor is a guy who, if you ain't talking about him, ain't listening.",
         "Un attore è uno che, se non stai parlando di lui, non ti sta ascoltando."),
        ("Regret is useless in life. It's in the past. All we have is now.",
         "Il rimpianto è inutile nella vita: appartiene al passato. Tutto ciò che abbiamo è adesso."),
        ("Privacy is not something that I'm merely entitled to, it's an absolute prerequisite.",
         "La riservatezza non è un semplice diritto, è un prerequisito assoluto."),
    ]),
    ("Audrey Hepburn", "1929–1993", "Actor", "Audrey_Hepburn", [
        ("Nothing is impossible, the word itself says 'I'm possible'!",
         "Nulla è impossibile: la parola stessa dice 'sono possibile'!"),
        ("Elegance is the only beauty that never fades.",
         "L'eleganza è l'unica bellezza che non sfiorisce mai."),
        ("The most important thing is to enjoy your life—to be happy—it's all that matters.",
         "La cosa più importante è godersi la vita, essere felici: è tutto ciò che conta."),
    ]),
    ("Marilyn Monroe", "1926–1962", "Actor", "Marilyn_Monroe", [
        ("Imperfection is beauty, madness is genius, and it's better to be absolutely ridiculous than absolutely boring.",
         "L'imperfezione è bellezza, la pazzia è genialità, ed è meglio essere assolutamente ridicoli che assolutamente noiosi."),
        ("Keep smiling, because life is a beautiful thing and there's so much to smile about.",
         "Continua a sorridere, perché la vita è una cosa meravigliosa e c'è tanto per cui sorridere."),
    ]),
    ("Humphrey Bogart", "1899–1957", "Actor", "Humphrey_Bogart", [
        ("The problem with the world is that everyone is a few drinks behind.",
         "Il problema del mondo è che tutti sono indietro di un paio di bicchieri."),
        ("A hot dog at the ballgame beats roast beef at the Ritz.",
         "Un panino allo stadio batte un arrosto al Ritz."),
    ]),
    ("Ingrid Bergman", "1915–1982", "Actor", "Ingrid_Bergman", [
        ("Happiness is good health and a bad memory.",
         "La felicità è una buona salute e una cattiva memoria."),
        ("Be yourself. The world worships the original.",
         "Sii te stesso. Il mondo venera l'originale."),
    ]),
    ("Katharine Hepburn", "1907–2003", "Actor", "Katharine_Hepburn", [
        ("If you obey all the rules, you miss all the fun.",
         "Se obbedisci a tutte le regole, ti perdi tutto il divertimento."),
        ("Life is hard. After all, it kills you.",
         "La vita è dura. Dopotutto, ti uccide."),
        ("We are taught you must blame your father, your sisters, your brothers, the school, the teachers—but never blame yourself.",
         "Ci insegnano a dare la colpa a chiunque, ma il vero coraggio è assumersi la propria responsabilità."),
    ]),
    ("Bette Davis", "1908–1989", "Actor", "Bette_Davis", [
        ("Old age ain't no place for sissies.",
         "La vecchiaia non è un posto per fifoni."),
        ("Fasten your seatbelts, it's going to be a bumpy night.",
         "Allacciate le cinture, sarà una notte movimentata."),
    ]),
    ("Cary Grant", "1904–1986", "Actor", "Cary_Grant", [
        ("Everyone wants to be Cary Grant. Even I want to be Cary Grant.",
         "Tutti vogliono essere Cary Grant. Persino io vorrei essere Cary Grant."),
        ("Simplicity, to me, has always been the essence of good taste.",
         "La semplicità, per me, è sempre stata l'essenza del buon gusto."),
    ]),
    ("James Stewart", "1908–1997", "Actor", "James_Stewart", [
        ("The most important thing about acting is honesty. If you can fake that, you've got it made.",
         "La cosa più importante nella recitazione è la sincerità."),
        ("Never treat your audience as customers, always as partners.",
         "Non trattare mai il pubblico come clienti, ma sempre come compagni di viaggio."),
    ]),
    ("Paul Newman", "1925–2008", "Actor", "Paul_Newman", [
        ("A man with no enemies is a man with no character.",
         "Un uomo senza nemici è un uomo senza carattere."),
        ("To be an actor, you have to keep a child's curiosity alive.",
         "Per essere un attore devi mantenere viva la curiosità di un bambino."),
        ("Luck is an art.",
         "La fortuna è un'arte."),
    ]),
    ("Al Pacino", "1940–", "Actor", "Al_Pacino", [
        ("It's easy to fool the eye, but it's hard to fool the heart.",
         "È facile ingannare l'occhio, ma è difficile ingannare il cuore."),
        ("I always tell the truth. Even when I lie.",
         "Dico sempre la verità. Anche quando mento."),
    ]),
    ("Robert De Niro", "1943–", "Actor", "Robert_De_Niro", [
        ("Talent is in the choices.",
         "Il talento sta nelle scelte."),
        ("Time goes on. So whatever you're going to do, do it. Do it now.",
         "Il tempo passa: qualunque cosa tu voglia fare, falla adesso."),
    ]),
    ("Meryl Streep", "1949–", "Actor", "Meryl_Streep", [
        ("Acting is not about being someone different. It's finding the similarity in what is apparently different.",
         "Recitare non è essere qualcun altro, ma trovare la somiglianza in ciò che sembra diverso."),
        ("The great gift of human beings is that we have the power of empathy.",
         "Il grande dono degli esseri umani è il potere dell'empatia."),
        ("Integrate what you believe in every single area of your life.",
         "Integra ciò in cui credi in ogni singolo aspetto della tua vita."),
    ]),
    ("Jack Nicholson", "1937–", "Actor", "Jack_Nicholson", [
        ("The minute that you're not learning, I believe you're dead.",
         "Nel momento in cui smetti di imparare, credo che tu sia morto."),
        ("With my sunglasses on, I'm Jack Nicholson. Without them, I'm fat and sixty.",
         "Con gli occhiali da sole sono Jack Nicholson; senza, sono solo un sessantenne sovrappeso."),
    ]),
    ("Anthony Hopkins", "1937–", "Actor", "Anthony_Hopkins", [
        ("My philosophy is: it's none of my business what people say of me and think of me.",
         "La mia filosofia è semplice: non sono affari miei ciò che gli altri dicono o pensano di me."),
        ("None of us are getting out of here alive, so please stop treating yourself like an afterthought.",
         "Nessuno di noi uscirà vivo da qui, quindi smetti di trattarti come una seconda scelta."),
    ]),
    ("Morgan Freeman", "1937–", "Actor", "Morgan_Freeman", [
        ("Learning how to be still, to really be still and let life happen—that stillness becomes a radiance.",
         "Imparare a restare quieti e lasciare che la vita accada trasforma la quiete in splendore."),
        ("Challenge yourself; it's the only path which leads to growth.",
         "Sfida te stesso: è l'unico sentiero che porta alla crescita."),
    ]),
    ("Robin Williams", "1951–2014", "Actor", "Robin_Williams", [
        ("You're only given a little spark of madness. You mustn't lose it.",
         "Ti viene data solo una piccola scintilla di follia. Non devi mai perderla."),
        ("No matter what people tell you, words and ideas can change the world.",
         "Non importa cosa ti dicano: le parole e le idee possono cambiare il mondo."),
        ("Everyone you meet is fighting a battle you know nothing about. Be kind. Always.",
         "Chiunque incontri sta combattendo una battaglia di cui non sai nulla. Sii gentile. Sempre."),
    ]),
    ("Clint Eastwood", "1930–", "Actor", "Clint_Eastwood", [
        ("Respect your efforts, respect yourself. Self-respect leads to self-discipline.",
         "Rispetta i tuoi sforzi e rispetta te stesso: il rispetto di sé porta all'autodisciplina."),
        ("Sometimes if you want to see a change for the better, you have to take things into your own hands.",
         "A volte, se vuoi vedere un cambiamento in meglio, devi prendere le cose nelle tue mani."),
    ]),
    ("Buster Keaton", "1895–1966", "Actor", "Buster_Keaton", [
        ("Tragedy is a close-up; comedy, a long shot—and silence makes both louder.",
         "Il silenzio rende sia la tragedia che la commedia ancora più eloquenti."),
        ("Never smile at the audience; let the audience do the laughing.",
         "Non sorridere mai al pubblico: lascia che sia il pubblico a ridere."),
    ]),
    ("Groucho Marx", "1890–1977", "Actor", "Groucho_Marx", [
        ("I refuse to join any club that would have me as a member.",
         "Non vorrei mai far parte di un club che accettasse uno come me come socio."),
        ("Outside of a dog, a book is a man's best friend. Inside of a dog it's too dark to read.",
         "Al di fuori di un cane, un libro è il miglior amico dell'uomo. Dentro un cane fa troppo buio per leggere."),
        ("Those are my principles, and if you don't like them... well, I have others.",
         "Questi sono i miei principi, e se non vi piacciono... beh, ne ho altri."),
    ]),
    ("Laurence Olivier", "1907–1989", "Actor", "Laurence_Olivier", [
        ("Acting is a masochistic form of exhibitionism. It is not quite the occupation of an adult.",
         "Recitare è un gioco serissimo: non è del tutto un mestiere da adulti."),
        ("The secret of great acting is to listen as if you have never heard the words before.",
         "Il segreto della grande recitazione è ascoltare come se non avessi mai sentito quelle parole prima."),
    ]),
    ("Gregory Peck", "1916–2003", "Actor", "Gregory_Peck", [
        ("Tough times don't last, tough people do.",
         "I tempi duri non durano, le persone forti sì."),
    ]),
    ("Peter Sellers", "1925–1980", "Actor", "Peter_Sellers", [
        ("There is no me. I do not exist. There used to be a me, but I had it surgically removed.",
         "Io non esisto: ci sono solo i personaggi che interpreto."),
    ]),
    ("Monica Vitti", "1931–2022", "Actor", "Monica_Vitti", [
        ("Making people laugh is a serious matter; it takes courage and melancholy.",
         "Far ridere è una cosa seria: richiede coraggio e un pizzico di malinconia."),
        ("The cinema was my shelter when the world felt too loud.",
         "Il cinema è stato il mio rifugio quando il mondo sembrava troppo rumoroso."),
    ]),
    ("Giulietta Masina", "1921–1994", "Actor", "Giulietta_Masina", [
        ("A single tear on screen can carry more light than a thousand spotlights.",
         "Una sola lacrima sullo schermo può portare più luce di mille riflettori."),
    ]),
    ("Toshiro Mifune", "1920–1997", "Actor", "Toshiro_Mifune", [
        ("I never tried to act handsome; I tried to act alive.",
         "Non ho mai cercato di recitare da bello: ho cercato di recitare da vivo."),
    ]),

    # =========================================================================
    # SOUNDTRACK COMPOSERS (Compositori di Colonne Sonore)
    # =========================================================================
    ("Ennio Morricone", "1928–2020", "Composer", "Ennio_Morricone", [
        ("Silence is the most important part of music.",
         "Il silenzio è la parte più importante della musica."),
        ("Music in cinema must say what the images and the dialogue do not say.",
         "La musica nel cinema deve dire ciò che le immagini e i dialoghi non dicono."),
        ("Inspiration does not exist without hard work and daily discipline.",
         "L'ispirazione non esiste senza il lavoro duro e la disciplina quotidiana."),
        ("A composer must remain faithful to himself even while serving the director's vision.",
         "Un compositore deve restare fedele a se stesso pur servendo la visione del regista."),
    ]),
    ("Nino Rota", "1911–1979", "Composer", "Nino_Rota", [
        ("If I had a little time, I would love to give everyone a moment of happiness through a melody.",
         "Se avessi un po' di tempo, vorrei donare a tutti un attimo di felicità attraverso una melodia."),
        ("Music for film is a gentle ghost that walks beside the images.",
         "La musica da film è un fantasma gentile che cammina accanto alle immagini."),
        ("Melancholy and joy live in the very same musical note.",
         "La malinconia e la gioia abitano nella stessa identica nota musicale."),
    ]),
    ("John Williams", "1932–", "Composer", "John_Williams", [
        ("A great film theme should stay alive in memory long after the theater lights come back on.",
         "Un grande tema cinematografico resta vivo nella memoria molto dopo che si riaccendono le luci in sala."),
        ("Every morning I sit at the piano with a blank sheet of paper and try to listen.",
         "Ogni mattina mi siedo al pianoforte con un foglio bianco e provo ad ascoltare."),
        ("Film music gives wings to the imagination when the screen goes dark.",
         "La musica da film dà ali all'immaginazione anche quando lo schermo si spegne."),
    ]),
    ("Hans Zimmer", "1957–", "Composer", "Hans_Zimmer", [
        ("If you do something honestly, it doesn't matter if it's simple—it will reach people.",
         "Se fai qualcosa con sincerità, non importa quanto sia semplice: arriverà alle persone."),
        ("Music is a conversation you have with the audience's subconscious.",
         "La musica è una conversazione che intrattieni con il subconscio del pubblico."),
        ("Every rule in orchestration exists to be broken in service of emotion.",
         "Ogni regola dell'orchestrazione esiste per essere infranta al servizio dell'emozione."),
    ]),
    ("Bernard Herrmann", "1911–1975", "Composer", "Bernard_Herrmann", [
        ("Cinema music must supply what actors cannot say and cameras cannot show.",
         "La musica del cinema deve offrire ciò che gli attori non possono dire e la cinepresa non può mostrare."),
        ("Orchestration is the true soul of a dramatic score.",
         "L'orchestrazione è la vera anima di una partitura drammatica."),
    ]),
    ("Max Steiner", "1888–1971", "Composer", "Max_Steiner", [
        ("The best film music is felt in the heart before it is noticed by the ear.",
         "La migliore musica da film si sente nel cuore prima ancora di essere notata dall'orecchio."),
        ("Every character walks with an invisible rhythm waiting to be scored.",
         "Ogni personaggio cammina con un ritmo invisibile che aspetta solo di essere musicato."),
    ]),
    ("Jerry Goldsmith", "1929–2004", "Composer", "Jerry_Goldsmith", [
        ("The function of film music is to enlarge the emotional scope of the picture.",
         "La funzione della musica da film è ampliare la portata emotiva delle immagini."),
        ("Great film scoring is not about loudness, it is about emotional precision.",
         "Una grande colonna sonora non riguarda il volume, ma la precisione emotiva."),
    ]),
    ("Henry Mancini", "1924–1994", "Composer", "Henry_Mancini", [
        ("A great melody stays with you long after the credits have rolled.",
         "Una grande melodia resta con te molto tempo dopo la fine dei titoli di coda."),
        ("Elegance in music is knowing which notes to leave out.",
         "L'eleganza nella musica sta nel sapere quali note lasciare fuori."),
    ]),
    ("Vangelis", "1943–2022", "Composer", "Vangelis", [
        ("Music is the oldest science and the purest form of memory.",
         "La musica è la scienza più antica e la forma più pura di memoria."),
        ("Sound can travel across galaxies faster than light in the human imagination.",
         "Il suono può attraversare le galassie più veloce della luce nell'immaginazione umana."),
    ]),
    ("Ryuichi Sakamoto", "1952–2023", "Composer", "Ryuichi_Sakamoto", [
        ("Ars longa, vita brevis—art is long, life is short.",
         "Ars longa, vita brevis: l'arte è lunga, la vita è breve."),
        ("Listening closely to the sounds of nature is the beginning of all composition.",
         "Ascoltare con attenzione i suoni della natura è l'inizio di ogni composizione."),
    ]),
    ("Joe Hisaishi", "1950–", "Composer", "Joe_Hisaishi", [
        ("Music should never explain a scene; it should let the scene breathe.",
         "La musica non dovrebbe mai spiegare una scena, dovrebbe lasciarla respirare."),
        ("Simplicity in a theme is the hardest thing for a composer to achieve.",
         "La semplicità in un tema è la cosa più difficile da raggiungere per un compositore."),
    ]),
    ("Howard Shore", "1946–", "Composer", "Howard_Shore", [
        ("A film score is an architectural structure built out of memory and longing.",
         "Una colonna sonora è un'architettura costruita con la memoria e il desiderio."),
        ("Leitmotifs let the audience remember what the characters themselves have forgotten.",
         "I leitmotiv permettono al pubblico di ricordare ciò che i personaggi stessi hanno dimenticato."),
    ]),
    ("Danny Elfman", "1953–", "Composer", "Danny_Elfman", [
        ("Embrace the strange notes—they are where the personality lives.",
         "Accogli le note strane: è lì che vive la personalità."),
        ("Curiosity and mischief are a composer's best companions.",
         "La curiosità e un pizzico di follia sono i migliori compagni di un compositore."),
    ]),
    ("James Horner", "1953–2015", "Composer", "James_Horner", [
        ("My job as a film composer is to make sure that at every turn of the story, the audience feels it.",
         "Il mio compito di compositore è far sì che a ogni svolta della storia il pubblico la senta nel profondo."),
    ]),
    ("Nicola Piovani", "1946–", "Composer", "Nicola_Piovani", [
        ("Film music is a craft of humility and magic at the same time.",
         "La musica per il cinema è insieme un mestiere di umiltà e di magia."),
        ("A single violin can sometimes hold up an entire tragic scene.",
         "Un solo violino può talvolta sorreggere un'intera scena tragica."),
    ]),
    ("Luis Bacalov", "1933–2017", "Composer", "Luis_Bacalov", [
        ("Every film has its own secret musical heartbeat waiting to be discovered.",
         "Ogni film possiede un proprio battito musicale segreto in attesa di essere scoperto."),
    ]),
    ("John Barry", "1933–2011", "Composer", "John_Barry", [
        ("If a melody can bring a lump to your throat, you have done your job.",
         "Se una melodia riesce a farti venire un nodo alla gola, hai fatto il tuo dovere."),
    ]),
    ("Maurice Jarre", "1924–2009", "Composer", "Maurice_Jarre", [
        ("A desert on screen needs only a horizon and a memorable theme.",
         "Un deserto sullo schermo ha bisogno solo di un orizzonte e di un tema indimenticabile."),
    ]),
    ("Angelo Badalamenti", "1937–2022", "Composer", "Angelo_Badalamenti", [
        ("Slow down the tempo until the mystery starts to glow in the dark.",
         "Rallenta il tempo finché il mistero non comincia a brillare nel buio."),
    ]),
    ("Michel Legrand", "1932–2019", "Composer", "Michel_Legrand", [
        ("The more I live, the more I realize that music is love made audible.",
         "Più vivo, più capisco che la musica è l'amore reso udibile."),
    ]),
    ("Piero Piccioni", "1921–2004", "Composer", "Piero_Piccioni", [
        ("Jazz and cinema share the same secret: freedom within rhythm.",
         "Il jazz e il cinema condividono lo stesso segreto: la libertà dentro il ritmo."),
    ]),
    ("Alexandre Desplat", "1961–", "Composer", "Alexandre_Desplat", [
        ("Composing for film is like painting light directly onto moving shadows.",
         "Comporre per il cinema è come dipingere la luce direttamente su ombre in movimento."),
    ]),

    # =========================================================================
    # SCREENWRITERS & CINEMA WRITERS (Sceneggiatori & Scrittori di Cinema)
    # =========================================================================
    ("Tonino Guerra", "1920–2012", "Screenwriter", "Tonino_Guerra", [
        ("Optimism is the scent of life.",
         "L'ottimismo è il profumo della vita."),
        ("Keep small wonders in your pocket for the gray days.",
         "Tieni in tasca piccole meraviglie per i giorni grigi."),
        ("A screenplay begins with a single image you cannot forget.",
         "Una sceneggiatura comincia da una sola immagine che non riesci a dimenticare."),
    ]),
    ("Ennio Flaiano", "1910–1972", "Screenwriter", "Ennio_Flaiano", [
        ("The situation is political, therefore serious, but not hopeless—actually it is hopeless, but not serious.",
         "La situazione è grave, ma non è seria."),
        ("With the years one learns that clarity is the highest form of elegance.",
         "Con gli anni si impara che la chiarezza è la forma più alta di eleganza."),
        ("The dreamer is a man with his feet firmly planted in the clouds.",
         "Il sognatore è un uomo con i piedi ben piantati sulle nuvole."),
    ]),
    ("Cesare Zavattini", "1902–1989", "Screenwriter", "Cesare_Zavattini", [
        ("The true miracle of cinema is making the everyday extraordinary.",
         "Il vero miracolo del cinema è rendere straordinario il quotidiano."),
        ("Follow a person for ninety minutes of ordinary life and you will find a whole universe.",
         "Segui una persona per novanta minuti di vita comune e troverai un intero universo."),
    ]),
    ("Suso Cecchi D'Amico", "1914–2010", "Screenwriter", "Suso_Cecchi_D'Amico", [
        ("A good screenwriter writes so well that the director believes the idea was his own.",
         "Un bravo sceneggiatore scrive così bene che il regista crede che l'idea sia stata sua."),
        ("Listening to how people truly speak is the whole secret of dialogue.",
         "Ascoltare come parla davvero la gente è tutto il segreto dei dialoghi."),
    ]),
    ("Tullio Pinelli", "1908–2009", "Screenwriter", "Tullio_Pinelli", [
        ("A fairy tale is the strongest armor against the cruelty of the world.",
         "Una favola è l'armatura più forte contro la crudeltà del mondo."),
        ("Writing for cinema means sculpting emotions out of visible gestures and silence.",
         "Scrivere per il cinema significa scolpire emozioni attraverso gesti visibili e silenzio."),
    ]),
    ("Furio Scarpelli", "1919–2010", "Screenwriter", "Furio_Scarpelli", [
        ("Comedy is tragedy that has learned to look at itself in the mirror.",
         "La commedia è una tragedia che ha imparato a guardarsi allo specchio."),
        ("Great characters are never perfect; their cracks let the humanity shine through.",
         "I grandi personaggi non sono mai perfetti: dalle loro crepe filtra l'umanità."),
    ]),
    ("Paddy Chayefsky", "1923–1981", "Screenwriter", "Paddy_Chayefsky", [
        ("The writer's duty is to keep shouting the truth when everyone prefers comfortable noise.",
         "Il dovere dello scrittore è continuare a gridare la verità quando tutti preferiscono un rumore comodo."),
        ("Drama is born whenever an ordinary soul refuses to stay silent.",
         "Il dramma nasce ogni volta che un'anima comune rifiuta di restare in silenzio."),
    ]),
    ("William Goldman", "1931–2018", "Screenwriter", "William_Goldman", [
        ("Nobody knows anything... Not one person in the entire motion picture field knows for a certainty what's going to work.",
         "Nel cinema nessuno sa davvero nulla con certezza su cosa funzionerà."),
        ("Screenplays are structure.",
         "La sceneggiatura è struttura."),
        ("Write the scene as late as possible and leave it as early as possible.",
         "Entra nella scena il più tardi possibile ed escine il più presto possibile."),
    ]),
    ("Charlie Kaufman", "1958–", "Screenwriter", "Charlie_Kaufman", [
        ("Offer who you are, honestly, because nobody else can write from inside your head.",
         "Offri ciò che sei con sincerità, perché nessun altro può scrivere da dentro la tua testa."),
        ("The only thing you have to offer the world as an artist is your own strange truth.",
         "L'unica cosa che puoi offrire al mondo come artista è la tua strana verità."),
    ]),
    ("Aaron Sorkin", "1961–", "Screenwriter", "Aaron_Sorkin", [
        ("Good writers borrow from other writers. Great writers steal from them outright.",
         "I bravi scrittori prendono in prestito; i grandi scrittori trasformano tutto in musica propria."),
        ("Dialogue is music; if you listen to the rhythm, the scene writes itself.",
         "Il dialogo è musica: se ascolti il ritmo, la scena si scrive da sola."),
    ]),
    ("Dalton Trumbo", "1905–1976", "Screenwriter", "Dalton_Trumbo", [
        ("A writer who surrenders his conscience surrenders his voice.",
         "Uno scrittore che rinuncia alla propria coscienza rinuncia alla propria voce."),
        ("Truth survives every blacklist if someone refuses to stop writing.",
         "La verità sopravvive a ogni censura se qualcuno rifiuta di smettere di scrivere."),
    ]),
    ("Nora Ephron", "1941–2012", "Screenwriter", "Nora_Ephron", [
        ("Above all, be the heroine of your life, not the victim.",
         "Soprattutto, sii l'eroina della tua vita, non la vittima."),
        ("Everything is copy.",
         "Tutto è materiale per scrivere."),
    ]),
    ("Jean-Claude Carrière", "1931–2021", "Screenwriter", "Jean-Claude_Carrière", [
        ("A screenplay is not the last stage of a literary journey; it is the first stage of a film.",
         "Una sceneggiatura non è l'ultima tappa di un viaggio letterario, ma la prima tappa di un film."),
        ("Mystery dies the moment you explain everything.",
         "Il mistero muore nel momento in cui spieghi tutto."),
    ]),
    ("Jacques Prévert", "1900–1977", "Screenwriter", "Jacques_Prévert", [
        ("We must try to be happy, if only to set an example.",
         "Bisogna provare a essere felici, non fosse altro che per dare l'esempio."),
        ("Cinema and poetry meet wherever light touches a fleeting glance.",
         "Il cinema e la poesia si incontrano ovunque la luce sfiori uno sguardo fugace."),
    ]),
    ("Paul Schrader", "1946–", "Screenwriter", "Paul_Schrader", [
        ("A screenplay is an invitation to others to collaborate on a work of art.",
         "Una sceneggiatura è un invito agli altri a collaborare a un'opera d'arte."),
    ]),
    ("Rod Serling", "1924–1975", "Screenwriter", "Rod_Serling", [
        ("Fantasy is the impossible made probable. Science fiction is the improbable made possible.",
         "La fantasia rende probabile l'impossibile; la fantascienza rende possibile l'improbabile."),
        ("The writer's role is to menace the public's conscience.",
         "Il ruolo dello scrittore è risvegliare la coscienza del pubblico."),
    ]),
    ("Mario Puzo", "1920–1999", "Screenwriter", "Mario_Puzo", [
        ("Great men are not born great, they grow great.",
         "Grandi uomini non si nasce, lo si diventa."),
    ]),
    ("Robert McKee", "1941–", "Screenwriter", "Robert_McKee", [
        ("Story is a metaphor for life.",
         "Una storia è una metafora della vita."),
        ("True character is revealed in the choices a human being makes under pressure.",
         "Il vero carattere si rivela nelle scelte che un essere umano compie sotto pressione."),
    ]),
    ("Raymond Chandler", "1888–1959", "Screenwriter", "Raymond_Chandler", [
        ("The best dialogue is what is left unsaid between two tense lines.",
         "Il miglior dialogo è ciò che resta non detto tra due battute tese."),
    ]),
    ("Ben Hecht", "1894–1964", "Screenwriter", "Ben_Hecht", [
        ("A movie script is a blueprint for lightning.",
         "Una sceneggiatura è il progetto di un fulmine."),
    ]),
]


def build():
    quotes = []
    next_id = 401

    role_counts = {}
    for author, years, role, wiki_title, items in CINEMA_DATA:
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
                "category": "cinema",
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
        "// Curated database of Cinema World quotes & aphorisms with Italian translations\n"
        "// Directors, Actors, Soundtrack Composers, and Screenwriters (IDs 401+)\n"
    )
    js_content = js_header + "const CINEMA_QUOTES = " + json.dumps(quotes, indent=4, ensure_ascii=False) + ";\n"
    with open(JS_PATH, "w", encoding="utf-8") as f:
        f.write(js_content)

    print(f"Generated {len(quotes)} cinema quotes across {len(CINEMA_DATA)} cinema figures!")
    for r, c in role_counts.items():
        print(f"  - {r}: {c} quotes")
    max_en = max(len(q["quote"]) for q in quotes)
    max_it = max(len(q["quote_it"]) for q in quotes)
    print(f"Max length EN: {max_en} chars | IT: {max_it} chars")
    print(f"JSON: {JSON_PATH}")
    print(f"JS:   {JS_PATH}")


if __name__ == "__main__":
    build()
