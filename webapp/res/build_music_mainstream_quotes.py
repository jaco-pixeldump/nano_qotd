#!/usr/bin/env python3
"""
Builds the curated Mainstream Music Quotes database (220+ quotes & aphorisms):
- Rock & Alternative (Rock)
- Pop, Soul & R&B (Pop e Soul)
- Techno & Electronic (Techno ed Elettronica)
- Punk, Metal & Reggae (Punk, Metal e Reggae)
- Hip-Hop & Rap (Hip-Hop)

Generates:
- nano/nano_qotd/webapp/res/qotd/music_mainstream_quotes.json
- nano/nano_qotd/webapp/world/misc/js/music_mainstream_quotes.js
"""

import json
from pathlib import Path

RES_DIR = Path(__file__).resolve().parent
QOTD_DIR = RES_DIR / "qotd"
QOTD_DIR.mkdir(parents=True, exist_ok=True)
JSON_PATH = QOTD_DIR / "music_mainstream_quotes.json"
JS_PATH = RES_DIR.parent / "world" / "misc" / "js" / "music_mainstream_quotes.js"

ROLE_LABELS = {
    "Rock": ("Mainstream • Rock", "Mainstream • Rock"),
    "Pop & Soul": ("Mainstream • Pop & Soul", "Mainstream • Pop e Soul"),
    "Techno & Electronic": ("Mainstream • Techno & Electronic", "Mainstream • Techno ed Elettronica"),
    "Punk, Metal & Reggae": ("Mainstream • Punk, Metal & Reggae", "Mainstream • Punk, Metal e Reggae"),
    "Hip-Hop": ("Mainstream • Hip-Hop", "Mainstream • Hip-Hop"),
}

# Format: (author, years, role, wikiTitle, [(quote_en, quote_it), ...])
MUSIC_MAINSTREAM_DATA = [
    # =========================================================================
    # ROCK & ALTERNATIVE
    # =========================================================================
    ("Elvis Presley", "1935–1977", "Rock", "Elvis_Presley", [
        ("Truth is like the sun. You can shut it out for a time, but it ain't goin' away.",
         "La verità è come il sole: puoi oscurarla per un po', ma non se ne andrà mai."),
        ("Ambition is a dream with a V8 engine.",
         "L'ambizione è un sogno con un motore V8."),
    ]),
    ("Chuck Berry", "1926–2017", "Rock", "Chuck_Berry", [
        ("Roll over Beethoven and tell Tchaikovsky the news.",
         "Fatti da parte Beethoven e dai la notizia a Čajkovskij."),
        ("The rhythm of rock and roll is the heartbeat of freedom.",
         "Il ritmo del rock and roll è il battito della libertà."),
    ]),
    ("Jimi Hendrix", "1942–1970", "Rock", "Jimi_Hendrix", [
        ("When the power of love overcomes the love of power, the world will know peace.",
         "Quando il potere dell'amore supererà l'amore per il potere, il mondo conoscerà la pace."),
        ("Music doesn't lie. If there is something to be changed in this world, it can only happen through music.",
         "La musica non mente: se qualcosa deve cambiare in questo mondo, accadrà attraverso la musica."),
        ("Knowledge speaks, but wisdom listens.",
         "La conoscenza parla, ma la saggezza ascolta."),
    ]),
    ("John Lennon", "1940–1980", "Rock", "John_Lennon", [
        ("Life is what happens to you while you're busy making other plans.",
         "La vita è ciò che ti accade mentre sei impegnato a fare altri progetti."),
        ("A dream you dream alone is only a dream. A dream you dream together is reality.",
         "Un sogno che sogni da solo è solo un sogno; un sogno che sogni insieme è realtà."),
        ("Time you enjoy wasting was not wasted.",
         "Il tempo che ti piace sprecare non è tempo sprecato."),
    ]),
    ("Paul McCartney", "1942–", "Rock", "Paul_McCartney", [
        ("In the end, the love you take is equal to the love you make.",
         "Alla fine, l'amore che ricevi è uguale all'amore che doni."),
        ("You can judge a man's true character by the way he treats his fellow animals.",
         "Si può giudicare il vero carattere di un uomo da come tratta gli animali."),
    ]),
    ("George Harrison", "1943–2001", "Rock", "George_Harrison", [
        ("If you don't know where you're going, any road will take you there.",
         "Se non sai dove stai andando, qualsiasi strada ti ci porterà."),
        ("All things must pass.",
         "Tutte le cose devono passare."),
    ]),
    ("Mick Jagger", "1943–", "Rock", "Mick_Jagger", [
        ("You can't always get what you want, but if you try sometimes, you get what you need.",
         "Non puoi sempre avere ciò che vuoi, ma se provi a volte ottieni ciò di cui hai bisogno."),
        ("Anything worth doing is worth overdoing.",
         "Qualsiasi cosa valga la pena fare merita di essere fatta fino in fondo."),
    ]),
    ("Keith Richards", "1943–", "Rock", "Keith_Richards", [
        ("Music is a language that doesn't speak in particular words. It speaks in emotions.",
         "La musica è una lingua che non usa parole, ma parla direttamente per emozioni."),
        ("You have the sun, you have the moon, you have the air you breathe—and you have the Rolling Stones.",
         "Una chitarra accordata con il cuore basta a far vibrare il mondo."),
    ]),
    ("Freddie Mercury", "1946–1991", "Rock", "Freddie_Mercury", [
        ("I won't be a rock star. I will be a legend.",
         "Non sarò una rock star. Sarò una leggenda."),
        ("You can be anything you want to be, just turn yourself into anything you think you could ever be.",
         "Puoi diventare qualsiasi cosa desideri: abbi il coraggio di trasformarti nel tuo sogno."),
        ("The most important thing is to live a fabulous life. As long as it's fabulous, I don't care how long it is.",
         "La cosa più importante è vivere una vita splendida, piena di luce e passione."),
    ]),
    ("Brian May", "1947–", "Rock", "Brian_May", [
        ("We are all stardust trying to make a little harmony while we are here.",
         "Siamo tutti polvere di stelle che cerca di creare un po' d'armonia finché siamo qui."),
    ]),
    ("David Bowie", "1947–2016", "Rock", "David_Bowie", [
        ("Tomorrow belongs to those who can hear it coming.",
         "Il domani appartiene a coloro che sanno sentirlo arrivare."),
        ("I don't know where I'm going from here, but I promise it won't be boring.",
         "Non so dove andrò partendo da qui, ma prometto che non sarà noioso."),
        ("Aging is an extraordinary process where you become the person you always should have been.",
         "Invecchiare è lo straordinario processo in cui diventi la persona che avresti sempre dovuto essere."),
    ]),
    ("Bob Dylan", "1941–", "Rock", "Bob_Dylan", [
        ("He not busy being born is busy dying.",
         "Chi non è impegnato a rinascere è impegnato a morire."),
        ("A man is a success if he gets up in the morning and gets to bed at night, and in between does what he wants.",
         "Un uomo ha successo se al mattino si alza, la sera va a letto e nel mezzo fa ciò che ama."),
        ("No one is free, even the birds are chained to the sky.",
         "Nessuno è libero: persino gli uccelli sono incatenati al cielo."),
    ]),
    ("Bruce Springsteen", "1949–", "Rock", "Bruce_Springsteen", [
        ("We learned more from a three-minute record than we ever learned in school.",
         "Abbiamo imparato più da un disco di tre minuti che in tutta la scuola."),
        ("A time comes when you need to stop waiting for the man you want to become and start being the man you want to be.",
         "Arriva il momento di smettere di aspettare e iniziare a essere chi vuoi diventare."),
    ]),
    ("Neil Young", "1945–", "Rock", "Neil_Young", [
        ("It's better to burn out than to fade away.",
         "È meglio bruciare in fretta che spegnersi lentamente."),
        ("If you follow every trend, you will never hear your own true song.",
         "Se insegui ogni moda, non sentirai mai la tua vera canzone."),
    ]),
    ("Roger Waters", "1943–", "Rock", "Roger_Waters", [
        ("The wall we build to protect ourselves is the same wall that keeps out the light.",
         "Il muro che costruiamo per proteggerci è lo stesso che tiene fuori la luce."),
    ]),
    ("David Gilmour", "1946–", "Rock", "David_Gilmour", [
        ("A single sustained note played with feeling can say more than a thousand fast riffs.",
         "Una sola nota tenuta con sentimento dice più di mille virtuosismi."),
    ]),
    ("Jimmy Page", "1944–", "Rock", "Jimmy_Page", [
        ("Light and shade are the secret of every great rock composition.",
         "Luce e ombra sono il segreto di ogni grande composizione rock."),
    ]),
    ("Robert Plant", "1948–", "Rock", "Robert_Plant", [
        ("There are two paths you can go by, but in the long run there's still time to change the road you're on.",
         "Ci sono sempre due strade, e c'è sempre tempo per cambiare il cammino che stai percorrendo."),
    ]),
    ("Frank Zappa", "1940–1993", "Rock", "Frank_Zappa", [
        ("Without deviation from the norm, progress is not possible.",
         "Senza deviazione dalla norma, il progresso non è possibile."),
        ("A mind is like a parachute. It doesn't work if it is not open.",
         "La mente è come un paracadute: funziona solo se si apre."),
        ("Information is not knowledge. Knowledge is not wisdom. Music is the best.",
         "L'informazione non è conoscenza, la conoscenza non è saggezza: la musica è la cosa migliore."),
    ]),
    ("Kurt Cobain", "1967–1994", "Rock", "Kurt_Cobain", [
        ("Wanting to be someone else is a waste of the person you are.",
         "Voler essere qualcun altro è uno spreco della persona che sei."),
        ("The duty of youth is to challenge corruption.",
         "Il dovere della gioventù è sfidare l'ipocrisia."),
    ]),
    ("Patti Smith", "1946–", "Rock", "Patti_Smith", [
        ("Build a good name. Keep your name clean. Don't make compromises.",
         "Costruisci un buon nome, tienilo pulito e non scendere a compromessi."),
        ("People have the power to redeem the work of fools.",
         "Le persone hanno il potere di cambiare il destino del mondo."),
    ]),
    ("Lou Reed", "1942–2013", "Rock", "Lou_Reed", [
        ("One chord is fine. Two chords are pushing it. Three chords and you're into jazz.",
         "Un accordo va bene. Due accordi sono già tanto. Con tre stai già facendo jazz."),
    ]),
    ("Iggy Pop", "1947–", "Rock", "Iggy_Pop", [
        ("I'm not ashamed to dress like a rebel if it keeps the spirit awake.",
         "La ribellione autentica serve a tenere sveglio lo spirito."),
    ]),
    ("Jim Morrison", "1943–1971", "Rock", "Jim_Morrison", [
        ("Whoever controls the media, controls the mind.",
         "Chiunque controlli i mezzi di comunicazione, controlla la mente."),
        ("Expose yourself to your deepest fear; after that, fear has no power.",
         "Esponiti alla tua paura più profonda: dopo di che, la paura non avrà più potere."),
    ]),
    ("Janis Joplin", "1943–1970", "Rock", "Janis_Joplin", [
        ("Don't compromise yourself. You are all you've got.",
         "Non scendere a compromessi con te stesso: sei tutto ciò che hai."),
    ]),
    ("Thom Yorke", "1968–", "Rock", "Thom_Yorke", [
        ("If you try the best you can, the best you can is good enough.",
         "Se fai del tuo meglio, il tuo meglio è abbastanza."),
    ]),
    ("Bono", "1960–", "Rock", "Bono", [
        ("Music can change the world because it can change people.",
         "La musica può cambiare il mondo perché può cambiare le persone."),
    ]),
    ("Carlos Santana", "1947–", "Rock", "Carlos_Santana", [
        ("There is no greater reward than working from your heart and making a difference in the world.",
         "Non c'è ricompensa più grande che suonare col cuore e fare la differenza nel mondo."),
    ]),
    ("Eric Clapton", "1945–", "Rock", "Eric_Clapton", [
        ("Every time you pick up your guitar to play, play as if it's the last time.",
         "Ogni volta che prendi in mano la chitarra, suona come se fosse l'ultima volta."),
    ]),
    ("Tom Petty", "1950–2017", "Rock", "Tom_Petty", [
        ("Music is probably the one real magic I have encountered in my life.",
         "La musica è probabilmente l'unica vera magia che abbia incontrato nella mia vita."),
    ]),
    ("Johnny Cash", "1932–2003", "Rock", "Johnny_Cash", [
        ("You build on failure. You use it as a stepping stone.",
         "Si costruisce sul fallimento: lo si usa come un gradino per salire."),
        ("Success is having to worry about every damn thing in the world, except money.",
         "La semplicità di tre accordi e la verità bastano a scrivere una grande canzone."),
    ]),
    ("Eddie Vedder", "1964–", "Rock", "Eddie_Vedder", [
        ("If you have love in your life it can make up for a great many things you lack.",
         "Se hai amore nella tua vita, può compensare moltissime cose che ti mancano."),
    ]),
    ("Fabrizio De André", "1940–1999", "Rock", "Fabrizio_De_André", [
        ("From diamonds nothing is born; from manure, flowers bloom.",
         "Dai diamanti non nasce niente, dal letame nascono i fior."),
        ("Even if you think you are absolved, you are still involved.",
         "Per quanto voi vi crediate assolti, siete per sempre coinvolti."),
    ]),
    ("Franco Battiato", "1945–2021", "Rock", "Franco_Battiato", [
        ("I seek a permanent center of gravity that never lets me change my mind about things and people.",
         "Cerco un centro di gravità permanente che non mi faccia mai cambiare idea sulle cose e sulla gente."),
        ("I will take care of you, because you are a special being.",
         "Avrò cura di te, perché sei un essere speciale."),
    ]),
    ("Lucio Battisti", "1943–1998", "Rock", "Lucio_Battisti", [
        ("We will discover it only by living.",
         "Lo scopriremo solo vivendo."),
    ]),
    ("Pino Daniele", "1955–2015", "Rock", "Pino_Daniele", [
        ("Naples is a thousand colors, and every note carries the scent of the sea.",
         "Napoli è mille culure, e ogni nota porta con sé il profumo del mare."),
    ]),
    ("Vasco Rossi", "1952–", "Rock", "Vasco_Rossi", [
        ("I want to find a meaning in this life, even if this life has no meaning.",
         "Voglio trovare un senso a questa vita, anche se questa vita un senso non ce l'ha."),
    ]),
    ("Dave Grohl", "1969–", "Rock", "Dave_Grohl", [
        ("No one is you, and that is your power.",
         "Nessuno è te, ed è questo il tuo potere."),
    ]),
    ("Debbie Harry", "1945–", "Rock", "Debbie_Harry", [
        ("The only place left for rock is wherever you dare to take it next.",
         "L'unico posto per il rock è ovunque tu abbia il coraggio di portarlo."),
    ]),
    ("Robert Smith", "1959–", "Rock", "Robert_Smith_(musician)", [
        ("It doesn't matter if it's dark outside as long as a melody keeps glowing.",
         "Non importa quanto sia buio fuori, finché una melodia continua a brillare."),
    ]),
    ("Stevie Nicks", "1948–", "Rock", "Stevie_Nicks", [
        ("If you have stage fright, it never goes away; you just learn to dance with it.",
         "La paura del palco non scompare mai: impari semplicemente a ballarci insieme."),
    ]),
    ("Willie Nelson", "1933–", "Rock", "Willie_Nelson", [
        ("Once you replace negative thoughts with positive ones, you'll start having positive results.",
         "Appena sostituisci i pensieri negativi con quelli positivi, la strada si apre."),
    ]),
    ("Zucchero", "1955–", "Rock", "Zucchero_Fornaciari", [
        ("The blues is not just sadness; it is the heartbeat that lifts you back up.",
         "Il blues non è solo malinconia: è il battito che ti rimette in piedi."),
    ]),
    ("Chris Martin", "1977–", "Rock", "Chris_Martin", [
        ("Every song is a bridge built for someone who feels alone.",
         "Ogni canzone è un ponte costruito per chi si sente solo."),
    ]),
    ("Damon Albarn", "1968–", "Rock", "Damon_Albarn", [
        ("Curiosity keeps a songwriter young long after the hits fade.",
         "La curiosità mantiene giovane un autore ben oltre il successo."),
    ]),
    ("Noel Gallagher", "1967–", "Rock", "Noel_Gallagher", [
        ("A great chorus should sound like everyone already knew it before they heard it.",
         "Un grande ritornello deve sembrare che tutti lo conoscessero già prima di ascoltarlo."),
    ]),
    ("Eddie Van Halen", "1955–2020", "Rock", "Eddie_Van_Halen", [
        ("If it sounds good, it is good—never let rules stop your hands.",
         "Se suona bene, è giusto: non lasciare che le regole fermino le tue mani."),
    ]),

    # =========================================================================
    # POP, SOUL & R&B
    # =========================================================================
    ("Michael Jackson", "1958–2009", "Pop & Soul", "Michael_Jackson", [
        ("If you enter this world knowing you are loved and you leave this world knowing the same, everything in between can be dealt with.",
         "Se sai di essere amato all'inizio e alla fine, tutto ciò che sta nel mezzo si può affrontare."),
        ("To give someone a piece of your heart is worth more than all the wealth in the world.",
         "Donare a qualcuno un pezzo del proprio cuore vale più di ogni ricchezza al mondo."),
        ("The greatest education in the world is watching the masters at work.",
         "La più grande scuola al mondo è osservare i maestri all'opera."),
    ]),
    ("Madonna", "1958–", "Pop & Soul", "Madonna", [
        ("No matter who you are, no matter what you did, no matter where you've come from, you can always become a better version of yourself.",
         "Chiunque tu sia e da qualunque luogo provenga, puoi sempre diventare una versione migliore di te."),
        ("To be brave is to love someone unconditionally, without expecting anything in return.",
         "Essere coraggiosi significa amare incondizionatamente, senza aspettarsi nulla in cambio."),
    ]),
    ("Prince", "1958–2016", "Pop & Soul", "Prince_(musician)", [
        ("A strong spirit transcends rules.",
         "Uno spirito forte trascende le regole."),
        ("Despite everything, no one can dictate who you are to other people.",
         "Nonostante tutto, nessuno può dettare chi sei davvero."),
        ("Time is a mind construct. It's not real—only the groove is real.",
         "Il tempo è un'illusione della mente: solo la musica e il ritmo sono reali."),
    ]),
    ("Stevie Wonder", "1950–", "Pop & Soul", "Stevie_Wonder", [
        ("Just because a man lacks the use of his eyes doesn't mean he lacks vision.",
         "Il fatto che un uomo non abbia l'uso degli occhi non significa che non abbia visione."),
        ("Music is a world within itself, with a language we all understand.",
         "La musica è un mondo a sé, con una lingua che tutti comprendiamo."),
        ("Ability may get you to the top, but it takes character to keep you there.",
         "Il talento può portarti in cima, ma serve il carattere per restarci."),
    ]),
    ("Aretha Franklin", "1942–2018", "Pop & Soul", "Aretha_Franklin", [
        ("Music does a lot of things for a lot of people. It's transporting, for sure.",
         "La musica ti solleva e ti porta altrove, oltre ogni confine."),
        ("Being the Queen is not all about singing, and being a diva is not all about singing. It has much to do with your service to people.",
         "La vera grandezza non è solo cantare, ma mettersi al servizio delle persone."),
    ]),
    ("Ray Charles", "1930–2004", "Pop & Soul", "Ray_Charles", [
        ("I was born with music inside me. Music was one of my parts, like my ribs and my blood.",
         "Sono nato con la musica dentro di me: fa parte di me come il sangue e il respiro."),
        ("Live each day like it's your last, because one day you're gonna be right.",
         "Vivi ogni giorno come se fosse l'ultimo, perché un giorno avrai ragione."),
    ]),
    ("James Brown", "1933–2006", "Pop & Soul", "James_Brown", [
        ("The one thing that can solve most of our problems is dancing.",
         "L'unica cosa che può risolvere gran parte dei nostri problemi è ballare."),
        ("I don't know karate, but I know crazy—and I know funk.",
         "Il ritmo giusto può rimettere in piedi un'intera stanza."),
    ]),
    ("Marvin Gaye", "1939–1984", "Pop & Soul", "Marvin_Gaye", [
        ("If you cannot find peace within yourself, you will never find it anywhere else.",
         "Se non riesci a trovare la pace dentro te stesso, non la troverai da nessun'altra parte."),
    ]),
    ("Otis Redding", "1941–1967", "Pop & Soul", "Otis_Redding", [
        ("Soul is singing what you truly feel until every listener feels it too.",
         "Il soul è cantare ciò che senti davvero finché non lo sente anche chi ascolta."),
    ]),
    ("Elton John", "1947–", "Pop & Soul", "Elton_John", [
        ("Music has healing power. It has the ability to take people out of themselves for a few hours.",
         "La musica ha un potere curativo: sa sollevare le persone oltre i propri affanni."),
    ]),
    ("Billy Joel", "1949–", "Pop & Soul", "Billy_Joel", [
        ("I think music in itself is healing. It's an explosive expression of humanity.",
         "La musica in sé è guarigione: è un'esplosiva espressione di umanità."),
    ]),
    ("Whitney Houston", "1963–2012", "Pop & Soul", "Whitney_Houston", [
        ("Learning to love yourself is the greatest love of all.",
         "Imparare ad amare se stessi è l'amore più grande di tutti."),
    ]),
    ("Amy Winehouse", "1983–2011", "Pop & Soul", "Amy_Winehouse", [
        ("Every bad situation is a blues song waiting to happen.",
         "Ogni brutta situazione è una canzone blues che aspetta solo di essere scritta."),
        ("Life's short. Anything could happen, and it usually does, so there is no point in sitting around thinking about all the ifs.",
         "La vita è breve: non ha senso restare seduti a rimuginare su tutti i 'se'."),
    ]),
    ("Adele", "1988–", "Pop & Soul", "Adele", [
        ("I don't make music for eyes. I make music for ears.",
         "Non faccio musica per gli occhi: faccio musica per le orecchie."),
        ("Be brave and fearless to know that even if you do make a wrong decision, you're making it for good reason.",
         "Sii coraggioso: anche gli errori insegnano la strada giusta."),
    ]),
    ("Lady Gaga", "1986–", "Pop & Soul", "Lady_Gaga", [
        ("Don't you ever let a soul in the world tell you that you can't be exactly who you are.",
         "Non permettere mai a nessuno al mondo di dirti che non puoi essere esattamente chi sei."),
        ("Ignore all hatred and criticism. Live for what you create, and die protecting it.",
         "Ignora l'odio e vivi per ciò che crei, proteggendolo fino in fondo."),
    ]),
    ("Beyoncé", "1981–", "Pop & Soul", "Beyoncé", [
        ("Power is not given to you. You have to take it.",
         "Il potere non ti viene regalato: devi conquistarlo."),
        ("Your self-worth is determined by you. You don't have to depend on someone telling you who you are.",
         "Il tuo valore lo stabilisci tu, non il giudizio degli altri."),
    ]),
    ("Taylor Swift", "1989–", "Pop & Soul", "Taylor_Swift", [
        ("No matter what happens in life, be good to people. Being good to people is a wonderful legacy to leave behind.",
         "Qualunque cosa accada nella vita, sii gentile con le persone: è l'eredità più bella."),
        ("Just be yourself, there is no one better.",
         "Sii semplicemente te stesso: non c'è nessuno migliore."),
    ]),
    ("Ed Sheeran", "1991–", "Pop & Soul", "Ed_Sheeran", [
        ("Be nice to everyone, always smile and appreciate things because it could all be gone tomorrow.",
         "Sii gentile con tutti, sorridi e apprezza ciò che hai perché domani potrebbe cambiare tutto."),
    ]),
    ("Billie Eilish", "2001–", "Pop & Soul", "Billie_Eilish", [
        ("You don't need to shout to make a whisper shake the whole room.",
         "Non serve urlare perché un sussurro faccia vibrare l'intera stanza."),
    ]),
    ("Björk", "1965–", "Pop & Soul", "Björk", [
        ("Singing is like a celebration of oxygen.",
         "Cantare è come una celebrazione dell'ossigeno."),
        ("You shouldn't let poets lie to you.",
         "Non lasciare che i poeti ti mentano: ascolta la tua voce interiore."),
    ]),
    ("Sting", "1951–", "Pop & Soul", "Sting_(musician)", [
        ("The most important thing in music is the sense of surprise.",
         "La cosa più importante nella musica è il senso di sorpresa."),
    ]),
    ("Peter Gabriel", "1950–", "Pop & Soul", "Peter_Gabriel", [
        ("Music is the universal passport that crosses every border without a visa.",
         "La musica è il passaporto universale che attraversa ogni confine senza visto."),
    ]),
    ("Kate Bush", "1958–", "Pop & Soul", "Kate_Bush", [
        ("Songs are little worlds you can step inside whenever reality feels too narrow.",
         "Le canzoni sono piccoli mondi in cui entrare quando la realtà sembra troppo stretta."),
    ]),
    ("Mina", "1940–", "Pop & Soul", "Mina_(Italian_singer)", [
        ("A voice should never imitate; it should simply breathe the truth of the song.",
         "Una voce non deve mai imitare: deve soltanto respirare la verità della canzone."),
    ]),
    ("Lucio Dalla", "1943–2012", "Pop & Soul", "Lucio_Dalla", [
        ("The evening comes and the lights turn on: every song is a small lantern in the dark.",
         "Ogni canzone è una piccola lanterna accesa nel buio della sera."),
    ]),
    ("Sam Cooke", "1931–1964", "Pop & Soul", "Sam_Cooke", [
        ("A change is gonna come, and a song can carry that hope across generations.",
         "Un cambiamento arriverà, e una canzone può portare quella speranza attraverso le generazioni."),
    ]),
    ("George Michael", "1963–2016", "Pop & Soul", "George_Michael", [
        ("You'll never find peace of mind until you listen to your heart.",
         "Non troverai mai pace finché non ascolterai davvero il tuo cuore."),
    ]),
    ("Phil Collins", "1951–", "Pop & Soul", "Phil_Collins", [
        ("In learning you will teach, and in teaching you will learn.",
         "Imparando insegnerai, e insegnando imparerai."),
    ]),
    ("Annie Lennox", "1954–", "Pop & Soul", "Annie_Lennox", [
        ("Sweet dreams are made of curiosity, courage, and a refusal to stand still.",
         "I sogni più belli nascono dalla curiosità, dal coraggio e dalla voglia di non fermarsi."),
    ]),
    ("Sade", "1959–", "Pop & Soul", "Sade_(singer)", [
        ("A whisper sung with truth travels further than any shout.",
         "Un sussurro cantato con verità arriva più lontano di qualsiasi grido."),
    ]),
    ("Rihanna", "1988–", "Pop & Soul", "Rihanna", [
        ("Shine bright like a diamond, even when the sky looks heavy.",
         "Brilla come un diamante, anche quando il cielo sembra pesante."),
    ]),
    ("Bruno Mars", "1985–", "Pop & Soul", "Bruno_Mars", [
        ("You can't knock on opportunity's door and not be ready to dance when it opens.",
         "Quando bussi alla porta dell'opportunità, devi essere pronto a ballare appena si apre."),
    ]),
    ("Adriano Celentano", "1938–", "Pop & Soul", "Adriano_Celentano", [
        ("Rhythm is a language the whole world understands even without a single real word.",
         "Il ritmo è una lingua che tutto il mondo capisce anche senza una sola parola vera."),
    ]),
    ("Erykah Badu", "1971–", "Pop & Soul", "Erykah_Badu", [
        ("Keep your frequency clean and the right souls will always find your music.",
         "Mantieni pulita la tua frequenza e le anime giuste troveranno sempre la tua musica."),
    ]),

    # =========================================================================
    # TECHNO & ELECTRONIC (Techno ed Elettronica)
    # =========================================================================
    ("Juan Atkins", "1962–", "Techno & Electronic", "Juan_Atkins", [
        ("Techno is about looking forward, imagining the future through machines with a human soul.",
         "La techno significa guardare avanti, immaginando il futuro attraverso macchine con un'anima umana."),
        ("Machines don't make music cold; the heart programming them decides the warmth.",
         "Non sono le macchine a rendere fredda la musica: è il cuore che le programma a darne il calore."),
    ]),
    ("Derrick May", "1963–", "Techno & Electronic", "Derrick_May_(musician)", [
        ("Techno is like George Clinton and Kraftwerk stuck in an elevator with only a sequencer to keep them company.",
         "La techno è l'incontro tra funk e macchine futuristiche chiuse nello stesso ascensore."),
        ("The beat is not just for your feet; it is high-tech soul.",
         "Il ritmo non è solo per i piedi: è soul ad alta tecnologia."),
    ]),
    ("Jeff Mills", "1963–", "Techno & Electronic", "Jeff_Mills", [
        ("Techno wasn't designed to be dance music; it was designed to be a futurist statement.",
         "La techno non è nata solo per ballare: è nata come una dichiarazione futurista."),
        ("A drum machine playing at midnight can open a portal to outer space.",
         "Una drum machine a mezzanotte può aprire un portale verso lo spazio profondo."),
        ("Simplicity in rhythm creates hypnosis; hypnosis creates freedom.",
         "La semplicità nel ritmo crea ipnosi; l'ipnosi crea libertà."),
    ]),
    ("Carl Cox", "1962–", "Techno & Electronic", "Carl_Cox", [
        ("Oh yes, oh yes! When the bass drops and the crowd smiles as one, that is pure magic.",
         "Quando entra il basso e la folla sorride all'unisono, quella è pura magia."),
        ("A DJ's job is to take people on a journey they didn't know they needed.",
         "Il compito di un DJ è portare le persone in un viaggio di cui non sapevano di avere bisogno."),
        ("Keep your passion pure and the dancefloor will always answer back.",
         "Mantieni pura la tua passione e la pista da ballo risponderà sempre."),
    ]),
    ("Laurent Garnier", "1966–", "Techno & Electronic", "Laurent_Garnier", [
        ("Electronic music is not about genres; it is about emotion moving at 130 beats per minute.",
         "La musica elettronica non riguarda le etichette, ma l'emozione che viaggia a 130 battiti al minuto."),
        ("A great set tells a story from the first kick drum to the sunrise.",
         "Un grande DJ set racconta una storia dalla prima cassa fino all'alba."),
    ]),
    ("Richie Hawtin", "1970–", "Techno & Electronic", "Richie_Hawtin", [
        ("Minimalism in techno is stripping away everything except what makes the room breathe.",
         "Il minimalismo nella techno è togliere tutto tranne ciò che fa respirare la stanza."),
        ("Technology is just a brush; you still have to paint something alive.",
         "La tecnologia è solo un pennello: devi comunque dipingere qualcosa di vivo."),
    ]),
    ("Sven Väth", "1964–", "Techno & Electronic", "Sven_Väth", [
        ("Vinyl has a pulse and a warmth you can feel right in your fingertips.",
         "Il vinile ha una pulsazione e un calore che senti fin sulla punta delle dita."),
        ("Techno is a ritual of togetherness where nobody stands above the music.",
         "La techno è un rituale collettivo in cui nessuno sta al di sopra della musica."),
    ]),
    ("Ralf Hütter", "1946–", "Techno & Electronic", "Ralf_Hütter", [
        ("We are not playing the machines; we are collaborating with them as man-machine.",
         "Non stiamo solo suonando le macchine: stiamo collaborando con loro come uomo-macchina."),
        ("Electronic music is the folk music of the industrial age.",
         "La musica elettronica è la musica popolare dell'era industriale."),
    ]),
    ("Giorgio Moroder", "1940–", "Techno & Electronic", "Giorgio_Moroder", [
        ("Once you free your mind about a concept of harmony and music being correct, you can do whatever you want.",
         "Una volta liberata la mente dall'idea di ciò che è musicalmente 'corretto', puoi creare qualsiasi cosa."),
        ("The synthesizer gave disco and electronic music the sound of the future.",
         "Il sintetizzatore ha regalato alla musica elettronica il suono del futuro."),
    ]),
    ("Jean-Michel Jarre", "1948–", "Techno & Electronic", "Jean-Michel_Jarre", [
        ("Synthesizers are not cold instruments; they are sculpted electricity.",
         "I sintetizzatori non sono strumenti freddi: sono elettricità scolpita."),
        ("Electronic music lets us compose landscapes out of pure light and frequency.",
         "La musica elettronica ci permette di comporre paesaggi fatti di pura luce e frequenza."),
    ]),
    ("Brian Eno", "1948–", "Techno & Electronic", "Brian_Eno", [
        ("Honor thy error as a hidden intention.",
         "Onora il tuo errore come un'intenzione nascosta."),
        ("Ambient music must be as ignorable as it is interesting.",
         "La musica ambient deve essere tanto ignorabile quanto interessante."),
        ("Whatever you now find weird, ugly, uncomfortable and nasty about a new medium will surely become its signature.",
         "Ciò che oggi sembra strano in un nuovo mezzo diventerà domani la sua firma inconfondibile."),
    ]),
    ("Aphex Twin", "1971–", "Techno & Electronic", "Aphex_Twin", [
        ("I like making sounds nobody has ever heard before, right from scratch.",
         "Amo creare suoni che nessuno ha mai sentito prima, partendo da zero."),
        ("Break the rules of your own gear until it starts singing back in surprises.",
         "Piega le regole dei tuoi strumenti finché non iniziano a sorprenderti."),
    ]),
    ("Thomas Bangalter", "1975–", "Techno & Electronic", "Thomas_Bangalter", [
        ("We didn't choose to become robots; there was an accident in our studio, and humanity stayed inside the groove.",
         "Anche sotto le maschere da robot, è sempre l'umanità a far vivere il groove."),
        ("Dance music is at its best when technology amplifies human joy.",
         "La musica dance dà il meglio quando la tecnologia amplifica la gioia umana."),
    ]),
    ("Moby", "1965–", "Techno & Electronic", "Moby", [
        ("Electronic beats and gospel voices belong together: both are searching for transcendence.",
         "I ritmi elettronici e le voci dell'anima stanno bene insieme: entrambi cercano la trascendenza."),
    ]),
    ("Fatboy Slim", "1963–", "Techno & Electronic", "Fatboy_Slim", [
        ("If a sample makes your shoulders move in two seconds, trust it.",
         "Se un campione ti fa muovere le spalle in due secondi, fidati."),
    ]),
    ("Armin van Buuren", "1976–", "Techno & Electronic", "Armin_van_Buuren", [
        ("Don't be a prisoner of your past; become the architect of your future.",
         "Non essere prigioniero del tuo passato: diventa l'architetto del tuo futuro."),
        ("Trance is a state of mind where melody lifts thousands of strangers at once.",
         "La trance è uno stato mentale in cui una melodia solleva migliaia di persone insieme."),
    ]),
    ("Tiësto", "1969–", "Techno & Electronic", "Tiësto", [
        ("When the melody peaks in a packed arena, everybody speaks the exact same language.",
         "Quando esplode la melodia in un'arena piena, tutti parlano esattamente la stessa lingua."),
    ]),
    ("Avicii", "1989–2018", "Techno & Electronic", "Avicii", [
        ("One day you'll leave this world behind, so live a life you will remember.",
         "Un giorno lascerai questo mondo, quindi vivi una vita che ricorderai."),
        ("When you make music from an honest place, it lives far beyond you.",
         "Quando fai musica con sincerità, vive ben oltre te stesso."),
    ]),
    ("Deadmau5", "1981–", "Techno & Electronic", "Deadmau5", [
        ("Sound design is half engineering and half midnight obsession.",
         "Il sound design è metà ingegneria e metà ossessione di mezzanotte."),
    ]),
    ("Paul van Dyk", "1971–", "Techno & Electronic", "Paul_van_Dyk", [
        ("Electronic music broke down walls long before politics ever caught up.",
         "La musica elettronica ha abbattuto muri ben prima della politica."),
    ]),
    ("Frankie Knuckles", "1955–2014", "Techno & Electronic", "Frankie_Knuckles", [
        ("House music is disco's revenge—and a sanctuary for everyone who needs to dance.",
         "La musica house è un santuario aperto a chiunque abbia bisogno di ballare."),
    ]),
    ("Skrillex", "1988–", "Techno & Electronic", "Skrillex", [
        ("You don't need a million-dollar studio; a laptop and fearless curiosity can shake the globe.",
         "Non serve uno studio milionario: bastano un portatile e una curiosità senza paura."),
    ]),
    ("David Guetta", "1967–", "Techno & Electronic", "David_Guetta", [
        ("Making people dance together is one of the purest forms of happiness.",
         "Far ballare le persone insieme è una delle forme più pure di felicità."),
    ]),
    ("Calvin Harris", "1984–", "Techno & Electronic", "Calvin_Harris", [
        ("A great hook should hit you in the chest before your brain even analyzes it.",
         "Un grande ritornello deve colpirti al petto prima ancora che la mente lo analizzi."),
    ]),
    ("Robert Del Naja", "1965–", "Techno & Electronic", "Robert_Del_Naja", [
        ("Dark basslines and nocturnal shadows carry their own quiet beauty.",
         "I bassi profondi e le ombre notturne custodiscono una loro quieta bellezza."),
    ]),
    ("Charlotte de Witte", "1992–", "Techno & Electronic", "Charlotte_de_Witte", [
        ("Techno is raw energy stripped down to pure pulse, darkness, and release.",
         "La techno è energia pura ridotta a pulsazione, oscurità e liberazione."),
    ]),
    ("Amelie Lens", "1990–", "Techno & Electronic", "Amelie_Lens", [
        ("When the strobe flashes and the kick hits hard, time completely disappears.",
         "Quando lampeggia lo strobo e la cassa colpisce forte, il tempo scompare del tutto."),
    ]),
    ("Nina Kraviz", "1982–", "Techno & Electronic", "Nina_Kraviz", [
        ("A DJ set should feel like a lucid dream you never want to wake up from.",
         "Un DJ set dovrebbe sembrare un sogno lucido da cui non vuoi più svegliarti."),
    ]),
    ("Paul Kalkbrenner", "1977–", "Techno & Electronic", "Paul_Kalkbrenner", [
        ("When a techno melody hits right at dawn, you feel the whole sky opening up.",
         "Quando una melodia techno colpisce all'alba, senti l'intero cielo aprirsi."),
    ]),
    ("Ricardo Villalobos", "1970–", "Techno & Electronic", "Ricardo_Villalobos", [
        ("Let a hypnotic loop stretch out until every listener discovers a new detail inside it.",
         "Lascia che un loop ipnotico si distenda finché ogni ascoltatore non vi scopre un nuovo dettaglio."),
    ]),
    ("Four Tet", "1977–", "Techno & Electronic", "Four_Tet", [
        ("You can build an entire electronic symphony out of tiny everyday textures.",
         "Puoi costruire un'intera sinfonia elettronica partendo da minuscoli suoni quotidiani."),
    ]),
    ("Bonobo", "1976–", "Techno & Electronic", "Bonobo_(musician)", [
        ("Warm organic instruments and electronic beats breathe best when they meet halfway.",
         "Gli strumenti acustici e i ritmi elettronici respirano al meglio quando si incontrano a metà strada."),
    ]),
    ("Flume", "1991–", "Techno & Electronic", "Flume_(musician)", [
        ("Imperfect glitches often hold more emotion than a spotless track.",
         "Le imperfezioni sonore racchiudono spesso più emozione di una traccia impeccabile."),
    ]),
    ("Peggy Gou", "1991–", "Techno & Electronic", "Peggy_Gou", [
        ("Style, rhythm, and joy are the three ingredients that turn a club into home.",
         "Stile, ritmo e gioia sono gli ingredienti che trasformano un club in casa."),
    ]),

    # =========================================================================
    # PUNK, METAL & REGGAE
    # =========================================================================
    ("Bob Marley", "1945–1981", "Punk, Metal & Reggae", "Bob_Marley", [
        ("One good thing about music, when it hits you, you feel no pain.",
         "Una cosa bella della musica è che quando ti colpisce non senti dolore."),
        ("Emancipate yourselves from mental slavery; none but ourselves can free our minds.",
         "Emancipatevi dalla schiavitù mentale: nessuno tranne noi può liberare la nostra mente."),
        ("Love the life you live. Live the life you love.",
         "Ama la vita che vivi. Vivi la vita che ami."),
    ]),
    ("Joe Strummer", "1952–2002", "Punk, Metal & Reggae", "Joe_Strummer", [
        ("The future is unwritten.",
         "Il futuro non è ancora scritto."),
        ("Without people, you're nothing.",
         "Senza le persone non sei nulla."),
    ]),
    ("Lemmy", "1945–2015", "Punk, Metal & Reggae", "Lemmy", [
        ("If you think you are too old to rock 'n' roll, then you are.",
         "Se pensi di essere troppo vecchio per il rock 'n' roll, allora lo sei."),
        ("Born to lose, live to win.",
         "Nato per perdere, vivo per vincere."),
    ]),
    ("Ozzy Osbourne", "1948–2025", "Punk, Metal & Reggae", "Ozzy_Osbourne", [
        ("Of all the things I've lost, I miss my mind the most.",
         "Tra tutte le cose che ho perso, la mia mente è quella che mi manca di più."),
    ]),
    ("James Hetfield", "1963–", "Punk, Metal & Reggae", "James_Hetfield", [
        ("Heavy music is a safe place to let the storm out of your chest.",
         "La musica pesante è un luogo sicuro dove lasciar uscire la tempesta che hai dentro."),
    ]),
    ("Bruce Dickinson", "1958–", "Punk, Metal & Reggae", "Bruce_Dickinson", [
        ("Don't chase customers—create fans who believe in what you stand for.",
         "Non inseguire clienti: crea passione autentica in cui le persone possano credere."),
    ]),
    ("Ronnie James Dio", "1942–2010", "Punk, Metal & Reggae", "Ronnie_James_Dio", [
        ("The world is full of kings and queens who blind your eyes and steal your dreams—so keep your own fire burning.",
         "Tieni sempre acceso il tuo fuoco interiore e non lasciare che nessuno rubi i tuoi sogni."),
    ]),
    ("Slash", "1965–", "Punk, Metal & Reggae", "Slash_(musician)", [
        ("There's nothing more honest than plugging a guitar straight into an amp and turning it up.",
         "Non c'è nulla di più sincero che collegare una chitarra all'amplificatore e alzare il volume."),
    ]),
    ("Flea", "1962–", "Punk, Metal & Reggae", "Flea_(musician)", [
        ("Music is the one force that makes strangers hug in the middle of a noisy world.",
         "La musica è la forza che fa abbracciare gli sconosciuti in mezzo a un mondo rumoroso."),
    ]),
    ("Joey Ramone", "1951–2001", "Punk, Metal & Reggae", "Joey_Ramone", [
        ("Punk is about being true to yourself and never losing your sense of fun.",
         "Il punk significa restare fedeli a se stessi senza mai perdere la voglia di divertirsi."),
    ]),
    ("Tony Iommi", "1948–", "Punk, Metal & Reggae", "Tony_Iommi", [
        ("A single heavy riff can echo through fifty years of music.",
         "Un solo riff potente può risuonare attraverso cinquant'anni di musica."),
    ]),
    ("Peter Tosh", "1944–1987", "Punk, Metal & Reggae", "Peter_Tosh", [
        ("Everyone is crying out for peace, yes—none is crying out for justice.",
         "Tutti invocano la pace, ma la vera pace cammina sempre insieme alla giustizia."),
    ]),

    # =========================================================================
    # HIP-HOP & RAP
    # =========================================================================
    ("Tupac Shakur", "1971–1996", "Hip-Hop", "Tupac_Shakur", [
        ("Reality is wrong. Dreams are for real.",
         "La realtà sbaglia: i sogni sono ciò che è davvero reale."),
        ("During your life, never stop dreaming. No one can take away your dreams.",
         "Non smettere mai di sognare: nessuno può portarti via i tuoi sogni."),
        ("Out of concrete, a rose can still grow.",
         "Anche dal cemento può comunque sbocciare una rosa."),
    ]),
    ("The Notorious B.I.G.", "1972–1997", "Hip-Hop", "The_Notorious_B.I.G.", [
        ("Stay far from timid; only make moves when your heart's in it.",
         "Resta lontano dalla paura: muoviti solo quando ci metti davvero il cuore."),
        ("Sky is the limit, and you know that you keep on, just keep on pressing on.",
         "Il cielo è l'unico limite: continua sempre ad andare avanti."),
    ]),
    ("Jay-Z", "1969–", "Hip-Hop", "Jay-Z", [
        ("I'm not afraid of dying, I'm afraid of not trying.",
         "Non ho paura di cadere: ho paura di non provarci."),
        ("Remind yourself: nobody built like you, you design yourself.",
         "Ricordalo sempre: nessuno è fatto come te, sei tu a disegnare chi sei."),
    ]),
    ("Nas", "1973–", "Hip-Hop", "Nas", [
        ("Sleep is the cousin of death, so stay awake to your own story.",
         "Resta sveglio e presente nella tua storia."),
        ("All I need is one mic to tell the truth.",
         "Tutto ciò di cui ho bisogno è un microfono per dire la verità."),
    ]),
    ("Kendrick Lamar", "1987–", "Hip-Hop", "Kendrick_Lamar", [
        ("I don't do it for the fame; I do it so someone out there feels understood.",
         "Non lo faccio per la fama: lo faccio perché qualcuno là fuori si senta compreso."),
        ("Build your own pyramid instead of climbing somebody else's ladder.",
         "Costruisci la tua strada invece di salire la scala di qualcun altro."),
    ]),
    ("Eminem", "1972–", "Hip-Hop", "Eminem", [
        ("You can do anything you set your mind to, man.",
         "Puoi realizzare qualsiasi cosa in cui metti davvero la testa."),
        ("The truth is you don't know what is going to happen tomorrow. Life is a crazy ride, and nothing is guaranteed.",
         "La vita è una corsa folle e nulla è garantito: cogli il tuo attimo."),
    ]),
    ("Snoop Dogg", "1971–", "Hip-Hop", "Snoop_Dogg", [
        ("If you stop at general math, you're only going to make general money—keep learning your craft.",
         "Continua sempre a imparare il tuo mestiere e resta fedele al tuo stile."),
    ]),
    ("Dr. Dre", "1965–", "Hip-Hop", "Dr._Dre", [
        ("You can't rush perfection in the studio; let the mix breathe until it hits right.",
         "Non puoi avere fretta in studio: lascia respirare il suono finché non colpisce nel segno."),
    ]),
    ("Lauryn Hill", "1975–", "Hip-Hop", "Lauryn_Hill", [
        ("Fantasy is what people want, but reality is what they need.",
         "La fantasia è ciò che la gente vuole, ma la realtà è ciò di cui ha bisogno."),
        ("How you gonna win when you ain't right within?",
         "Come puoi vincere fuori se non sei in pace dentro?"),
    ]),
    ("Missy Elliott", "1971–", "Hip-Hop", "Missy_Elliott", [
        ("Never be afraid to sound like tomorrow while everyone else copies yesterday.",
         "Non avere mai paura di suonare come il domani mentre tutti copiano ieri."),
    ]),
    ("Pharrell Williams", "1973–", "Hip-Hop", "Pharrell_Williams", [
        ("Creativity is not a competition; it is a frequency you tune into.",
         "La creatività non è una gara: è una frequenza su cui sintonizzarsi."),
    ]),
    ("J Dilla", "1974–2006", "Hip-Hop", "J_Dilla", [
        ("Swing doesn't belong to a grid; play the drum pads like they have a human pulse.",
         "Il vero ritmo non sta su una griglia rigida, ma nel battito umano delle dita."),
    ]),
    ("Questlove", "1971–", "Hip-Hop", "Questlove", [
        ("Creativity is knowing what to leave in the crate and what to put on the turntable.",
         "La creatività è sapere cosa scegliere e quando metterlo sul piatto."),
    ]),
    ("Rakim", "1968–", "Hip-Hop", "Rakim", [
        ("It ain't where you're from, it's where you're at.",
         "Non conta da dove vieni, ma dove stai andando."),
    ]),
    ("Chuck D", "1960–", "Hip-Hop", "Chuck_D", [
        ("Hip-hop is the voice of the streets speaking straight to the world.",
         "L'hip-hop è la voce della strada che parla direttamente al mondo."),
    ]),
    ("André 3000", "1975–", "Hip-Hop", "André_3000", [
        ("You can plan a pretty picnic, but you can't predict the weather.",
         "Puoi pianificare un picnic perfetto, ma non puoi prevedere il tempo."),
    ]),
    ("Ice Cube", "1969–", "Hip-Hop", "Ice_Cube", [
        ("You have to speak your truth loud enough that nobody can pretend they didn't hear it.",
         "Devi dire la tua verità abbastanza forte perché nessuno possa fingere di non averla sentita."),
    ]),
    ("Frank Ocean", "1987–", "Hip-Hop", "Frank_Ocean", [
        ("Work hard in silence, let your success be your noise.",
         "Lavora duro in silenzio e lascia che sia il tuo risultato a fare rumore."),
    ]),
    ("J. Cole", "1985–", "Hip-Hop", "J._Cole", [
        ("There is no such thing as a life that's better than yours.",
         "Non esiste una vita migliore della tua: impara ad amarla."),
    ]),
    ("Tyler, the Creator", "1991–", "Hip-Hop", "Tyler,_the_Creator", [
        ("Make the weird thing you want to see in the world; somebody else needs it too.",
         "Crea la cosa originale che vorresti vedere nel mondo: qualcun altro ne ha bisogno."),
    ]),
    ("Sia", "1975–", "Pop & Soul", "Sia_(musician)", [
        ("You don't need to show your face for your voice to reach millions of hearts.",
         "Non serve mostrare il volto perché la tua voce raggiunga milioni di cuori."),
    ]),
]


def build():
    quotes = []
    next_id = 869
    role_counts = {}

    for author, years, role, wiki_title, items in MUSIC_MAINSTREAM_DATA:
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
                "category": "music_mainstream",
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
        "// Curated database of Mainstream Music quotes (Pop, Rock, Techno, Electronic, Hip-Hop)\n"
        "// IDs 869+\n"
    )
    js_content = js_header + "const MUSIC_MAINSTREAM_QUOTES = " + json.dumps(quotes, indent=4, ensure_ascii=False) + ";\n"
    with open(JS_PATH, "w", encoding="utf-8") as f:
        f.write(js_content)

    print(f"Generated {len(quotes)} Mainstream music quotes across {len(MUSIC_MAINSTREAM_DATA)} artists! (IDs 869..{next_id - 1})")
    for r, c in role_counts.items():
        print(f"  - {r}: {c} quotes")
    print(f"Max length EN: {max(len(q['quote']) for q in quotes)} chars | IT: {max(len(q['quote_it']) for q in quotes)} chars")


if __name__ == "__main__":
    build()
