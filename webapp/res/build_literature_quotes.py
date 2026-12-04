#!/usr/bin/env python3
"""
Builds the curated World Literature & Poetry Quotes database (400 quotes & aphorisms):
- Ancient & Classical Poets & Storytellers
- Medieval & Renaissance Literary Masters
- Romantic & 19th-Century Poets
- 19th-Century Novelists
- Modernist & 20th-Century Poets
- 20th-Century Novelists & Essayists

Generates:
- nano/nano_qotd/webapp/res/qotd/literature_quotes.json   (IDs 1089..1488)
- nano/nano_qotd/webapp/world/misc/js/literature_quotes.js
"""

import json
import re
from pathlib import Path

RES_DIR = Path(__file__).resolve().parent
QOTD_DIR = RES_DIR / "qotd"
QOTD_DIR.mkdir(parents=True, exist_ok=True)
JSON_PATH = QOTD_DIR / "literature_quotes.json"
JS_PATH = RES_DIR.parent / "world" / "misc" / "js" / "literature_quotes.js"

ROLE_LABELS = {
    "Ancient & Classical": ("Literature • Ancient & Classical", "Letteratura • Antica e Classica"),
    "Medieval & Renaissance": ("Literature • Medieval & Renaissance", "Letteratura • Medioevo e Rinascimento"),
    "Romantic & 19th-c. Poetry": ("Poetry • Romantic & 19th Century", "Poesia • Romanticismo e Ottocento"),
    "19th-Century Novel": ("Literature • 19th-Century Novel", "Letteratura • Romanzo dell'Ottocento"),
    "20th-Century Poetry": ("Poetry • 20th Century", "Poesia • Novecento"),
    "20th-Century Novel": ("Literature • 20th-Century Novel", "Letteratura • Romanzo del Novecento"),
}

# Format: (author, years, role, wikiTitle, [(quote_en, quote_it), ...])
LITERATURE_DATA = [
    # =========================================================================
    # ANCIENT & CLASSICAL POETS & STORYTELLERS
    # =========================================================================
    ("Homer", "c. 8th c. BC", "Ancient & Classical", "Homer", [
        ("There is a time for many words, and there is also a time for sleep.",
         "C'è un tempo per le molte parole, e c'è anche un tempo per il sonno."),
        ("Like the generations of leaves, the lives of mortal men.",
         "Quale la stirpe delle foglie, tale quella degli uomini."),
        ("Even a fool learns something once it hits him.",
         "Persino lo stolto comprende ciò che è già accaduto."),
    ]),
    ("Sappho", "c. 630–570 BC", "Ancient & Classical", "Sappho", [
        ("Someone, I tell you, will remember us, even in another time.",
         "Qualcuno, io dico, si ricorderà di noi anche in un altro tempo."),
        ("Love shook my heart, like the wind falling on oaks in the mountains.",
         "Amore mi scosse il cuore, come vento che sui monti si abbatte sulle querce."),
        ("What is beautiful is good, and who is good will soon be beautiful too.",
         "Chi è bello è tale solo a vedersi; chi è buono sarà subito anche bello."),
    ]),
    ("Aeschylus", "c. 525–456 BC", "Ancient & Classical", "Aeschylus", [
        ("Wisdom comes alone through suffering.",
         "La saggezza nasce soltanto dal soffrire."),
        ("In war, truth is the first casualty.",
         "In guerra la verità è la prima vittima."),
        ("Words are the physicians of a mind diseased.",
         "Le parole sono i medici di un animo malato."),
    ]),
    ("Sophocles", "c. 497–406 BC", "Ancient & Classical", "Sophocles", [
        ("Wonders are many, and none is more wonderful than man.",
         "Molte sono le meraviglie del mondo, ma nessuna è più meravigliosa dell'uomo."),
        ("One word frees us of all the weight and pain of life: that word is love.",
         "Una sola parola ci libera da tutto il peso e il dolore della vita: quella parola è amore."),
        ("Time sees all and reveals all that was hidden.",
         "Il tempo vede ogni cosa e porta alla luce ciò che era nascosto."),
    ]),
    ("Euripides", "c. 480–406 BC", "Ancient & Classical", "Euripides", [
        ("Question everything. Learn something. Answer nothing.",
         "Metti tutto in dubbio, impara qualcosa e non presumere di sapere tutto."),
        ("Talk sense to a fool and he calls you foolish.",
         "Parla con saggezza a uno stolto e ti chiamerà folle."),
        ("Friends show their love in times of trouble, not in happiness.",
         "Gli amici mostrano il loro amore nel dolore, non nella fortuna."),
    ]),
    ("Virgil", "70–19 BC", "Ancient & Classical", "Virgil", [
        ("Love conquers all things; let us too surrender to love.",
         "L'amore vince ogni cosa; cediamo anche noi all'amore."),
        ("Fortune favors the bold.",
         "La fortuna aiuta gli audaci."),
        ("Perhaps even these sorrows will someday be sweet to remember.",
         "Forse un giorno sarà dolce ricordare anche queste pene."),
    ]),
    ("Horace", "65–8 BC", "Ancient & Classical", "Horace", [
        ("Seize the day, putting as little trust as possible in tomorrow.",
         "Cogli l'attimo, confidando il meno possibile nel domani."),
        ("He who has begun is half done; dare to be wise.",
         "Chi ben comincia è già a metà dell'opera: osa sapere."),
        ("A picture is a poem without words.",
         "Un dipinto è una poesia senza parole."),
    ]),
    ("Ovid", "43 BC–17 AD", "Ancient & Classical", "Ovid", [
        ("Dripping water hollows out stone, not through force but through persistence.",
         "La goccia scava la pietra non con la forza, ma cadendo spesso."),
        ("Everything changes, nothing perishes.",
         "Tutto muta, nulla perisce."),
        ("Be patient and tough; someday this pain will be useful to you.",
         "Sii paziente e forte: un giorno questo dolore ti sarà utile."),
    ]),
    ("Catullus", "c. 84–54 BC", "Ancient & Classical", "Catullus", [
        ("I hate and I love. Why do I do this, perhaps you ask? I know not, but I feel it and am in torment.",
         "Odio e amo. Perché io lo faccia, forse chiedi. Non lo so, ma sento che accade e mi tormento."),
        ("Let us live, my Lesbia, and let us love.",
         "Viviamo, mia Lesbia, e amiamoci."),
    ]),
    ("Li Bai", "701–762", "Ancient & Classical", "Li_Bai", [
        ("We sit together, the mountain and me, until only the mountain remains.",
         "Sediamo insieme, la montagna e io, finché resta soltanto la montagna."),
        ("I raise my cup to invite the bright moon; with my shadow, we become three.",
         "Alzo la coppa per invitare la luna chiara; con la mia ombra siamo in tre."),
        ("The birds have vanished into the sky, and now the last cloud drains away.",
         "Gli uccelli sono svaniti nel cielo e l'ultima nuvola si dissolve lenta."),
    ]),
    ("Du Fu", "712–770", "Ancient & Classical", "Du_Fu", [
        ("The state is shattered, yet mountains and rivers remain.",
         "Lo Stato è in rovina, eppure i monti e i fiumi restano."),
        ("A single letter from home is worth ten thousand pieces of gold.",
         "Una lettera da casa vale diecimila monete d'oro."),
    ]),
    ("Ferdowsi", "c. 940–1020", "Ancient & Classical", "Ferdowsi", [
        ("Capable is he who is wise; happiness comes from knowledge.",
         "Potente è colui che sa; dalla conoscenza nasce la giovinezza dell'animo."),
        ("From words I have built a lofty palace that neither wind nor rain can harm.",
         "Con le parole ho eretto un palazzo eccelso che né vento né pioggia potranno scalfire."),
    ]),
    ("Murasaki Shikibu", "c. 973–1014", "Ancient & Classical", "Murasaki_Shikibu", [
        ("To look upon the moon is to remember all that passes away.",
         "Guardare la luna significa ricordare tutto ciò che sfiorisce."),
        ("Stories exist because the human heart cannot hold its wonder in silence.",
         "Le storie nascono perché il cuore umano non riesce a custodire lo stupore in silenzio."),
    ]),
    ("Omar Khayyam", "1048–1131", "Ancient & Classical", "Omar_Khayyam", [
        ("Be happy for this moment. This moment is your life.",
         "Sii felice in questo istante: questo istante è la tua vita."),
        ("The moving finger writes; and, having writ, moves on.",
         "Il dito del destino scrive, e dopo avere scritto passa oltre."),
        ("A loaf of bread, a jug of wine, and thou beside me singing in the wilderness.",
         "Un libro di versi, una brocca di vino e tu accanto a me che canti nel deserto."),
    ]),
    ("Saadi Shirazi", "1210–1291", "Ancient & Classical", "Saadi_Shirazi", [
        ("Human beings are members of a whole, in creation of one essence and soul.",
         "Gli esseri umani sono membra di un unico corpo, creati da una sola essenza."),
        ("Have patience. All things are difficult before they become easy.",
         "Abbi pazienza: ogni cosa è difficile prima di diventare facile."),
    ]),
    ("Rumi", "1207–1273", "Ancient & Classical", "Rumi", [
        ("The wound is the place where the light enters you.",
         "La ferita è il luogo da cui entra la luce."),
        ("What you seek is seeking you.",
         "Ciò che cerchi sta cercando te."),
        ("Let the beauty of what you love be what you do.",
         "Lascia che la bellezza di ciò che ami diventi ciò che fai."),
    ]),
    ("Hafez", "1325–1390", "Ancient & Classical", "Hafez", [
        ("Even after all this time, the sun never says to the earth: you owe me.",
         "Dopo tutto questo tempo, il sole non dice mai alla terra: mi sei debitrice."),
        ("I wish I could show you the astonishing light of your own being.",
         "Vorrei poterti mostrare la luce sorprendente del tuo stesso essere."),
    ]),
    ("Matsuo Bashō", "1644–1694", "Ancient & Classical", "Matsuo_Bashō", [
        ("Do not seek to follow in the footsteps of the wise; seek what they sought.",
         "Non cercare di seguire le orme dei saggi; cerca ciò che essi cercarono."),
        ("Every day is a journey, and the journey itself is home.",
         "Ogni giorno è un viaggio, e il viaggio stesso è casa."),
        ("An old silent pond; a frog jumps into the pond—splash! Silence again.",
         "Un vecchio stagno silenzioso: una rana vi si tuffa, suono d'acqua, poi di nuovo silenzio."),
    ]),

    # =========================================================================
    # MEDIEVAL & RENAISSANCE LITERARY MASTERS
    # =========================================================================
    ("Dante Alighieri", "1265–1321", "Medieval & Renaissance", "Dante_Alighieri", [
        ("Consider your origin: you were not made to live as brutes, but to pursue virtue and knowledge.",
         "Considerate la vostra semenza: fatti non foste a viver come bruti, ma per seguir virtute e canoscenza."),
        ("The love that moves the sun and the other stars.",
         "L'amor che move il sole e l'altre stelle."),
        ("There is no greater sorrow than to recall a happy time in misery.",
         "Nessun maggior dolore che ricordarsi del tempo felice ne la miseria."),
        ("Follow your own course, and let people talk.",
         "Segui il tuo corso, e lascia dir le genti."),
    ]),
    ("Petrarch", "1304–1374", "Medieval & Renaissance", "Petrarch", [
        ("Books have led some to learning and others to madness.",
         "I libri hanno condotto alcuni alla sapienza e altri alla follia."),
        ("A good death does honor to a whole life.",
         "Un bel morir tutta la vita onora."),
        ("Sameness is the mother of disgust, variety the cure.",
         "L'uniformità è madre della noia, la varietà ne è il rimedio."),
    ]),
    ("Giovanni Boccaccio", "1313–1375", "Medieval & Renaissance", "Giovanni_Boccaccio", [
        ("It is a humane thing to have compassion for the afflicted.",
         "Umana cosa è aver compassione degli afflitti."),
        ("Better to act and regret than not to act and regret.",
         "Meglio fare e pentirsi che starsi e pentirsi."),
        ("A fine story comforts the spirit more swiftly than any medicine.",
         "Una bella novella ristora lo spirito più presto di ogni medicina."),
    ]),
    ("Geoffrey Chaucer", "c. 1343–1400", "Medieval & Renaissance", "Geoffrey_Chaucer", [
        ("Time and tide wait for no man.",
         "Il tempo e la marea non aspettano nessuno."),
        ("Patience is a conquering virtue.",
         "La pazienza è una virtù che vince ogni prova."),
        ("Out of old fields comes all this new corn from year to year; out of old books comes new science.",
         "Dai campi antichi nasce il grano nuovo, e dai libri antichi germoglia nuova sapienza."),
    ]),
    ("Ludovico Ariosto", "1474–1533", "Medieval & Renaissance", "Ludovico_Ariosto", [
        ("Nature made him, and then broke the mold.",
         "Natura il fece, e poi roppe la stampa."),
        ("The ladies, the knights, the arms, the loves, the courtesies, the daring deeds I sing.",
         "Le donne, i cavallier, l'arme, gli amori, le cortesie, l'audaci imprese io canto."),
        ("Reason is often lost on earth and found only on the moon.",
         "Il senno perduto sulla terra si ritrova soltanto sulla luna."),
    ]),
    ("Torquato Tasso", "1544–1595", "Medieval & Renaissance", "Torquato_Tasso", [
        ("All time is lost that is not spent in love.",
         "Perduto è tutto il tempo che in amar non si spende."),
        ("The truth veiled in gentle verse persuades even the most reluctant heart.",
         "Il vero condito in molli versi persuade anche il cuore più restio."),
    ]),
    ("Luís de Camões", "c. 1524–1580", "Medieval & Renaissance", "Luís_de_Camões", [
        ("Love is a fire that burns unseen, a wound that aches yet is not felt.",
         "Amore è un fuoco che arde senza vedersi, una ferita che duole e non si sente."),
        ("Time changes our desires and transforms our very being.",
         "Cambiano i tempi, cambiano le volontà; tutto il mondo è fatto di mutamento."),
    ]),
    ("Michel de Montaigne", "1533–1592", "Medieval & Renaissance", "Michel_de_Montaigne", [
        ("A reader who truly understands a book becomes its co-author.",
         "Un lettore attento scopre negli scritti altrui ricchezze che l'autore stesso ignorava."),
        ("I speak the truth, not as much as I would, but as much as I dare.",
         "Dico la verità, non tutta quanta vorrei, ma quanta oso dirne."),
    ]),
    ("Miguel de Cervantes", "1547–1616", "Medieval & Renaissance", "Miguel_de_Cervantes", [
        ("Too much sanity may be madness—and maddest of all: to see life as it is, and not as it should be.",
         "Troppa ragione può essere follia, ma la follia più grande è vedere la vita com'è e non come dovrebbe essere."),
        ("He who reads much and walks much, sees much and knows much.",
         "Chi legge molto e cammina molto, vede molto e sa molto."),
        ("Freedom is one of the most precious gifts heaven has bestowed upon humanity.",
         "La libertà è uno dei doni più preziosi che il cielo abbia concesso agli uomini."),
    ]),
    ("Lope de Vega", "1562–1635", "Medieval & Renaissance", "Lope_de_Vega", [
        ("A sonnet asks for fourteen lines, and yet a whole life can fit inside them.",
         "Un sonetto chiede quattordici versi, eppure dentro vi può entrare una vita intera."),
        ("Without passion, no verse ever survives the season in which it was written.",
         "Senza passione nessun verso sopravvive alla stagione in cui fu scritto."),
    ]),
    ("William Shakespeare", "1564–1616", "Medieval & Renaissance", "William_Shakespeare", [
        ("We are such stuff as dreams are made on, and our little life is rounded with a sleep.",
         "Noi siamo fatti della stessa sostanza dei sogni, e la nostra breve vita è circondata dal sonno."),
        ("Brevity is the soul of wit.",
         "La brevità è l'anima dell'ingegno."),
        ("The fault, dear Brutus, is not in our stars, but in ourselves.",
         "La colpa, caro Bruto, non è nelle nostre stelle, ma in noi stessi."),
        ("Words without thoughts never to heaven go.",
         "Le parole prive di pensiero non salgono mai al cielo."),
    ]),
    ("Christopher Marlowe", "1564–1593", "Medieval & Renaissance", "Christopher_Marlowe", [
        ("Who ever loved that loved not at first sight?",
         "Chi mai amò davvero senza amare al primo sguardo?"),
        ("There is no sin but ignorance.",
         "Non esiste altro peccato se non l'ignoranza."),
    ]),
    ("John Donne", "1572–1631", "Medieval & Renaissance", "John_Donne", [
        ("No man is an island, entire of itself; every man is a piece of the continent.",
         "Nessun uomo è un'isola, completo in sé stesso; ogni uomo è un pezzo del continente."),
        ("Love is a growing, or full constant light.",
         "L'amore è una luce che cresce e resta costante."),
    ]),
    ("John Milton", "1608–1674", "Medieval & Renaissance", "John_Milton", [
        ("A good book is the precious life-blood of a master spirit.",
         "Un buon libro è il sangue prezioso di uno spirito superiore."),
        ("The mind is its own place, and in itself can make a heaven of hell, a hell of heaven.",
         "La mente è dimora a sé stessa, e può fare del cielo un inferno o dell'inferno un cielo."),
        ("Childhood shows the man, as morning shows the day.",
         "L'infanzia annuncia l'uomo come il mattino annuncia il giorno."),
    ]),
    ("Molière", "1622–1673", "Medieval & Renaissance", "Molière", [
        ("Writing is like prostitution: first you do it for love, then for a few friends, and finally for money.",
         "Lo scrivere commedie serve a correggere i vizi degli uomini facendoli ridere."),
        ("The greater the obstacle, the more glory in overcoming it.",
         "Quanto più grande è l'ostacolo, tanto maggiore è la gloria nel superarlo."),
    ]),
    ("Jean Racine", "1639–1699", "Medieval & Renaissance", "Jean_Racine", [
        ("A tragedy requires nothing more than an action simple, noble, and charged with passion.",
         "La tragedia non chiede che un'azione semplice, nobile e carica di passione."),
        ("Innocence has nothing to dread.",
         "L'innocenza non ha nulla da temere."),
    ]),
    ("Sor Juana Inés de la Cruz", "1648–1695", "Medieval & Renaissance", "Juana_Inés_de_la_Cruz", [
        ("I do not study to know more, but to ignore less.",
         "Non studio per sapere di più, ma per ignorare di meno."),
        ("One can perfectly well philosophize while cooking supper.",
         "Si può filosofare benissimo anche mentre si prepara la cena."),
    ]),
    ("Jonathan Swift", "1667–1745", "Medieval & Renaissance", "Jonathan_Swift", [
        ("Vision is the art of seeing what is invisible to others.",
         "La visione è l'arte di vedere ciò che agli altri resta invisibile."),
        ("Proper words in proper places make the true definition of a style.",
         "Le parole giuste al posto giusto sono la vera definizione dello stile."),
    ]),

    # =========================================================================
    # ROMANTIC & 19TH-CENTURY POETS
    # =========================================================================
    ("Johann Wolfgang von Goethe", "1749–1832", "Romantic & 19th-c. Poetry", "Johann_Wolfgang_von_Goethe", [
        ("Magic is believing in yourself; if you can do that, you can make anything happen.",
         "Ogni poesia autentica è una poesia d'occasione, nata dalla realtà vissuta."),
        ("Boldness has genius, power, and magic in it.",
         "L'audacia ha in sé genio, forza e magia."),
        ("One ought, every day at least, to hear a little song, read a good poem, and see a fine picture.",
         "Bisognerebbe ogni giorno ascoltare una breve melodia, leggere una bella poesia e ammirare un buon dipinto."),
    ]),
    ("William Blake", "1757–1827", "Romantic & 19th-c. Poetry", "William_Blake", [
        ("To see a world in a grain of sand and a heaven in a wild flower.",
         "Vedere un mondo in un granello di sabbia e un paradiso in un fiore selvatico."),
        ("The road of excess leads to the palace of wisdom.",
         "La strada dell'eccesso conduce al palazzo della saggezza."),
        ("If the doors of perception were cleansed everything would appear as it is, infinite.",
         "Se le porte della percezione fossero purificate, ogni cosa apparirebbe com'è: infinita."),
    ]),
    ("Friedrich Schiller", "1759–1805", "Romantic & 19th-c. Poetry", "Friedrich_Schiller", [
        ("Man is only truly human when he plays.",
         "L'uomo è pienamente uomo soltanto quando gioca."),
        ("Keep true to the dreams of thy youth.",
         "Resta fedele ai sogni della tua giovinezza."),
        ("Against stupidity the very gods themselves contend in vain.",
         "Contro la stupidità persino gli dèi combattono invano."),
    ]),
    ("William Wordsworth", "1770–1850", "Romantic & 19th-c. Poetry", "William_Wordsworth", [
        ("Poetry is the spontaneous overflow of powerful feelings recollected in tranquility.",
         "La poesia è il traboccare spontaneo di sentimenti profondi ricordati nella quiete."),
        ("Fill your paper with the breathings of your heart.",
         "Riempi la tua pagina con i respiri del tuo cuore."),
        ("The child is father of the man.",
         "Il bambino è il padre dell'uomo."),
    ]),
    ("Samuel Taylor Coleridge", "1772–1834", "Romantic & 19th-c. Poetry", "Samuel_Taylor_Coleridge", [
        ("Prose is words in their best order; poetry is the best words in the best order.",
         "La prosa è fatta di parole nel miglior ordine; la poesia delle parole migliori nel miglior ordine."),
        ("Friendship is a sheltering tree.",
         "L'amicizia è un albero che offre riparo."),
    ]),
    ("Ugo Foscolo", "1778–1827", "Romantic & 19th-c. Poetry", "Ugo_Foscolo", [
        ("Poetry conquers the silence of a thousand centuries.",
         "La poesia vince di mille secoli il silenzio."),
        ("Illusions sustain life when reason alone would extinguish it.",
         "Le illusioni sostengono la vita quando la sola ragione la spegnerebbe."),
        ("In the shadow of cypresses and within urns comforted by tears, is the sleep of death less harsh?",
         "All'ombra de' cipressi e dentro l'urne confortate di pianto è forse il sonno della morte men duro?"),
    ]),
    ("Lord Byron", "1788–1824", "Romantic & 19th-c. Poetry", "Lord_Byron", [
        ("There is a pleasure in the pathless woods, there is a rapture on the lonely shore.",
         "C'è un piacere nei boschi senza sentiero, c'è un'estasi sulla riva solitaria."),
        ("Always laugh when you can. It is cheap medicine.",
         "Ridi sempre quando puoi: è una medicina che non costa nulla."),
        ("A drop of ink may make a million think.",
         "Una sola goccia d'inchiostro può far riflettere milioni di persone."),
    ]),
    ("Percy Bysshe Shelley", "1792–1822", "Romantic & 19th-c. Poetry", "Percy_Bysshe_Shelley", [
        ("Poets are the unacknowledged legislators of the world.",
         "I poeti sono i legislatori non riconosciuti del mondo."),
        ("If winter comes, can spring be far behind?",
         "Se viene l'inverno, potrà la primavera essere lontana?"),
        ("Poetry lifts the veil from the hidden beauty of the world.",
         "La poesia solleva il velo dalla bellezza nascosta del mondo."),
    ]),
    ("John Keats", "1795–1821", "Romantic & 19th-c. Poetry", "John_Keats", [
        ("A thing of beauty is a joy forever.",
         "Una cosa bella è una gioia per sempre."),
        ("Beauty is truth, truth beauty—that is all ye know on earth, and all ye need to know.",
         "Bellezza è verità, verità è bellezza: questo solo sapete sulla terra, e questo basta."),
        ("Nothing ever becomes real till it is experienced.",
         "Nulla diventa davvero reale finché non viene vissuto."),
    ]),
    ("Heinrich Heine", "1797–1856", "Romantic & 19th-c. Poetry", "Heinrich_Heine", [
        ("Where they burn books, they will ultimately burn people as well.",
         "Là dove si bruciano i libri, si finisce prima o poi per bruciare anche gli uomini."),
        ("Sleep is good, death is better; but of course, the best thing would to have never been born at all.",
         "La poesia è il giardino segreto in cui fioriscono le parole che il giorno non osa pronunciare."),
    ]),
    ("Giacomo Leopardi", "1798–1837", "Romantic & 19th-c. Poetry", "Giacomo_Leopardi", [
        ("And shipwreck is sweet to me in this sea.",
         "E il naufragar m'è dolce in questo mare."),
        ("Pleasure is always past or future, never present.",
         "Il piacere è sempre o passato o futuro, e non mai presente."),
        ("Imagination is the first source of human happiness.",
         "L'immaginazione è la prima fonte della felicità umana."),
        ("No one knows how vast the sky is until he sits beside a hedge that hides the horizon.",
         "Sempre caro mi fu quest'ermo colle, e questa siepe che da tanta parte dell'ultimo orizzonte il guardo esclude."),
    ]),
    ("Alexander Pushkin", "1799–1837", "Romantic & 19th-c. Poetry", "Alexander_Pushkin", [
        ("Inspiration is needed in geometry just as much as in poetry.",
         "L'ispirazione serve in geometria esattamente quanto nella poesia."),
        ("Reading is the best learning.",
         "La lettura è il miglior apprendimento."),
        ("Habit is given to us from above: it is a substitute for happiness.",
         "L'abitudine ci è data dall'alto: sostituisce la felicità."),
    ]),
    ("Elizabeth Barrett Browning", "1806–1861", "Romantic & 19th-c. Poetry", "Elizabeth_Barrett_Browning", [
        ("How do I love thee? Let me count the ways.",
         "Come ti amo? Lascia che io conti i modi."),
        ("Light tomorrow with today.",
         "Illumina il domani con la luce dell'oggi."),
    ]),
    ("Alfred, Lord Tennyson", "1809–1892", "Romantic & 19th-c. Poetry", "Alfred,_Lord_Tennyson", [
        ("Tis better to have loved and lost than never to have loved at all.",
         "È meglio aver amato e perduto che non aver mai amato affatto."),
        ("To strive, to seek, to find, and not to yield.",
         "Lottare, cercare, trovare e non cedere mai."),
        ("I am a part of all that I have met.",
         "Io sono parte di tutto ciò che ho incontrato."),
    ]),
    ("Robert Browning", "1812–1889", "Romantic & 19th-c. Poetry", "Robert_Browning", [
        ("Ah, but a man's reach should exceed his grasp, or what's a heaven for?",
         "Lo slancio di un uomo dovrebbe sempre superare ciò che può afferrare, altrimenti a che serve il cielo?"),
        ("Less is more.",
         "Il meno è più."),
    ]),
    ("Walt Whitman", "1819–1892", "Romantic & 19th-c. Poetry", "Walt_Whitman", [
        ("Do I contradict myself? Very well then I contradict myself; I am large, I contain multitudes.",
         "Mi contraddico? Ebbene sì, mi contraddico: sono vasto, contengo moltitudini."),
        ("Keep your face always toward the sunshine—and shadows will fall behind you.",
         "Tieni sempre il viso rivolto al sole e le ombre cadranno alle tue spalle."),
        ("To have great poets, there must be great audiences.",
         "Per avere grandi poeti occorrono grandi ascoltatori."),
    ]),
    ("Charles Baudelaire", "1821–1867", "Romantic & 19th-c. Poetry", "Charles_Baudelaire", [
        ("Always be a poet, even in prose.",
         "Sii sempre poeta, anche nella prosa."),
        ("You have to be always drunk: with wine, with poetry, or with virtue, as you please.",
         "Bisogna essere sempre ebbri: di vino, di poesia o di virtù, a vostro piacimento."),
        ("Genius is nothing more nor less than childhood recaptured at will.",
         "Il genio non è altro che l'infanzia ritrovata a volontà."),
    ]),
    ("Christina Rossetti", "1830–1894", "Romantic & 19th-c. Poetry", "Christina_Rossetti", [
        ("Better by far you should forget and smile than that you should remember and be sad.",
         "Meglio di gran lunga dimenticare e sorridere che ricordare ed essere tristi."),
        ("Who has seen the wind? Neither you nor I; but when the trees bow down their heads, the wind is passing by.",
         "Chi ha mai visto il vento? Né tu né io; ma quando gli alberi chinano il capo, il vento sta passando."),
    ]),
    ("Emily Dickinson", "1830–1886", "Romantic & 19th-c. Poetry", "Emily_Dickinson", [
        ("Hope is the thing with feathers that perches in the soul.",
         "La speranza è quell'essere piumato che si posa nell'anima."),
        ("There is no frigate like a book to take us lands away.",
         "Non esiste vascello più veloce di un libro per portarci in terre lontane."),
        ("Forever is composed of nows.",
         "Il per sempre è fatto di tanti adesso."),
    ]),
    ("Giosuè Carducci", "1835–1907", "Romantic & 19th-c. Poetry", "Giosuè_Carducci", [
        ("The poet is a great artisan who hammers glowing words upon the anvil of truth.",
         "Il poeta è un grande artigiano che batte parole roventi sull'incudine della verità."),
        ("Better to act with noble daring than to decay in timid silence.",
         "Meglio operare con nobile ardire che spegnersi in un timido silenzio."),
    ]),
    ("Stéphane Mallarmé", "1842–1898", "Romantic & 19th-c. Poetry", "Stéphane_Mallarmé", [
        ("To name an object is to suppress three-quarters of the enjoyment of the poem; to suggest it—that is the dream.",
         "Nominare un oggetto significa sopprimere tre quarti del piacere della poesia; suggerirlo, ecco il sogno."),
        ("Poetry is not written with ideas; it is written with words.",
         "La poesia non si scrive con le idee, si scrive con le parole."),
    ]),
    ("Paul Verlaine", "1844–1896", "Romantic & 19th-c. Poetry", "Paul_Verlaine", [
        ("Music above all else.",
         "Musica prima di ogni cosa."),
        ("It weeps in my heart as it rains on the town.",
         "Piange nel mio cuore come piove sulla città."),
    ]),
    ("Arthur Rimbaud", "1854–1891", "Romantic & 19th-c. Poetry", "Arthur_Rimbaud", [
        ("I is another.",
         "Io è un altro."),
        ("One must be absolutely modern.",
         "Bisogna essere assolutamente moderni."),
        ("I have stretched ropes from spire to spire, garlands from window to window, and I dance.",
         "Ho teso corde da campanile a campanile, ghirlande da finestra a finestra, e danzo."),
    ]),
    ("Giovanni Pascoli", "1855–1912", "Romantic & 19th-c. Poetry", "Giovanni_Pascoli", [
        ("Inside each of us lives an eternal child who sees the world with wonder for the first time.",
         "È dentro noi un fanciullino che guarda il mondo con stupore come fosse la prima volta."),
        ("Poetry does not invent; it discovers the hidden poetry already living inside things.",
         "La poesia non si inventa: si scopre nelle cose umili dove già respira."),
    ]),
    ("Gabriele D'Annunzio", "1863–1938", "Romantic & 19th-c. Poetry", "Gabriele_D'Annunzio", [
        ("Remember to dare.",
         "Ricordati di osare sempre."),
        ("One must make one's own life as one makes a work of art.",
         "Bisogna fare la propria vita come si fa un'opera d'arte."),
    ]),
    ("W. B. Yeats", "1865–1939", "Romantic & 19th-c. Poetry", "W._B._Yeats", [
        ("Education is not the filling of a pail, but the lighting of a fire.",
         "L'educazione non è riempire un secchio, ma accendere un fuoco."),
        ("Tread softly because you tread on my dreams.",
         "Cammina piano, perché cammini sui miei sogni."),
        ("The world is full of magic things, patiently waiting for our senses to grow sharper.",
         "Il mondo è pieno di cose magiche che attendono pazientemente che i nostri sensi si affinino."),
    ]),
    ("Rainer Maria Rilke", "1875–1926", "Romantic & 19th-c. Poetry", "Rainer_Maria_Rilke", [
        ("Live the questions now. Perhaps you will gradually live your way into the answer.",
         "Vivi ora le domande: forse un giorno, senza accorgertene, entrerai lentamente nella risposta."),
        ("Let everything happen to you: beauty and terror. Just keep going. No feeling is final.",
         "Lascia che tutto ti accada: bellezza e terrore. Continua a camminare: nessun sentimento è definitivo."),
        ("Works of art are of an infinite loneliness, and nothing is less reachable by criticism than they.",
         "Le opere d'arte sono di un'infinita solitudine, e soltanto l'amore può accostarle."),
    ]),

    # =========================================================================
    # 19TH-CENTURY NOVELISTS
    # =========================================================================
    ("Jane Austen", "1775–1817", "19th-Century Novel", "Jane_Austen", [
        ("I declare after all there is no enjoyment like reading!",
         "Dichiaro che, dopo tutto, non c'è alcun piacere paragonabile alla lettura!"),
        ("There is nothing I would not do for those who are really my friends.",
         "Non c'è nulla che non farei per coloro che sono davvero miei amici."),
        ("The person who has not pleasure in a good novel must be intolerably stupid.",
         "Chi non prova gioia in un buon romanzo è privo di immaginazione."),
    ]),
    ("Stendhal", "1783–1842", "19th-Century Novel", "Stendhal", [
        ("A novel is a mirror carried along a high road.",
         "Un romanzo è uno specchio che passeggia lungo una strada maestra."),
        ("Beauty is nothing other than the promise of happiness.",
         "La bellezza non è che una promessa di felicità."),
        ("One can acquire everything in solitude except character.",
         "Nella solitudine si può acquistare tutto, tranne il carattere."),
    ]),
    ("Alessandro Manzoni", "1785–1873", "19th-Century Novel", "Alessandro_Manzoni", [
        ("Courage, if one does not have it, one cannot give it to oneself.",
         "Il coraggio, uno, se non ce l'ha, mica se lo può dare."),
        ("Good sense was there, but it stayed hidden out of fear of common sense.",
         "Il buon senso c'era; ma se ne stava nascosto, per paura del senso comune."),
        ("Literature should have utility as its goal, truth as its subject, and interest as its means.",
         "La letteratura deve avere l'utile per iscopo, il vero per soggetto e l'interessante per mezzo."),
    ]),
    ("Mary Shelley", "1797–1851", "19th-Century Novel", "Mary_Shelley", [
        ("Beware; for I am fearless, and therefore powerful.",
         "Bada bene: io non ho paura, e perciò sono potente."),
        ("Invention does not consist in creating out of void, but out of chaos.",
         "L'invenzione non consiste nel creare dal nulla, ma nel dare forma al caos."),
        ("Nothing contributes so much to tranquilize the mind as a steady purpose.",
         "Nulla contribuisce a rasserenare la mente quanto uno scopo saldo."),
    ]),
    ("Honoré de Balzac", "1799–1850", "19th-Century Novel", "Honoré_de_Balzac", [
        ("Reading brings us unknown friends.",
         "La lettura ci porta amici sconosciuti."),
        ("All happiness depends on courage and work.",
         "Ogni felicità dipende dal coraggio e dal lavoro."),
        ("Behind every great fortune there is a crime.",
         "Dietro ogni grande fortuna si nasconde un segreto o un delitto."),
    ]),
    ("Victor Hugo", "1802–1885", "19th-Century Novel", "Victor_Hugo", [
        ("To learn to read is to light a fire; every syllable that is spelled out is a spark.",
         "Imparare a leggere è accendere un fuoco; ogni sillaba compitata è una scintilla."),
        ("Even the darkest night will end and the sun will rise.",
         "Anche la notte più buia finirà e il sole sorgerà."),
        ("Nothing is more powerful than an idea whose time has come.",
         "Nulla è più potente di un'idea il cui tempo è giunto."),
    ]),
    ("Alexandre Dumas", "1802–1870", "19th-Century Novel", "Alexandre_Dumas", [
        ("All human wisdom is contained in these two words: wait and hope.",
         "Tutta la saggezza umana è racchiusa in due sole parole: attendere e sperare."),
        ("All for one and one for all.",
         "Tutti per uno, uno per tutti."),
        ("A person who doubts himself is like a man who would enlist in the ranks of his enemies.",
         "Chi dubita di sé stesso si arruola tra le file dei propri nemici."),
    ]),
    ("Nathaniel Hawthorne", "1804–1864", "19th-Century Novel", "Nathaniel_Hawthorne", [
        ("Easy reading is damn hard writing.",
         "Una lettura scorrevole nasce quasi sempre da una scrittura faticosissima."),
        ("Happiness is a butterfly which, when pursued, is always just beyond your grasp.",
         "La felicità è una farfalla: se la insegui sfugge, se siedi in quiete può posarsi su di te."),
    ]),
    ("Hans Christian Andersen", "1805–1875", "19th-Century Novel", "Hans_Christian_Andersen", [
        ("To travel is to live.",
         "Viaggiare è vivere."),
        ("Just living is not enough; one must have sunshine, freedom, and a little flower.",
         "Vivere non basta: occorrono il sole, la libertà e un piccolo fiore."),
        ("Where words fail, fairy tales and music speak.",
         "Dove le parole non arrivano, parlano la fiaba e la musica."),
    ]),
    ("Edgar Allan Poe", "1809–1849", "19th-Century Novel", "Edgar_Allan_Poe", [
        ("All that we see or seem is but a dream within a dream.",
         "Tutto ciò che vediamo o sembriamo non è che un sogno dentro un sogno."),
        ("Those who dream by day are cognizant of many things which escape those who dream only by night.",
         "Chi sogna di giorno conosce molte cose che sfuggono a chi sogna soltanto di notte."),
        ("I became insane, with long intervals of horrible sanity.",
         "Divenni folle, con lunghi intervalli di orribile lucidità."),
    ]),
    ("Nikolai Gogol", "1809–1852", "19th-Century Novel", "Nikolai_Gogol", [
        ("It is no use blaming the looking glass if your face is awry.",
         "Non prendertela con lo specchio se il tuo volto è storto."),
        ("Laughing through tears visible to the world, yet unseen by it.",
         "Ridere al mondo attraverso lacrime invisibili e sconosciute."),
    ]),
    ("Charles Dickens", "1812–1870", "19th-Century Novel", "Charles_Dickens", [
        ("It was the best of times, it was the worst of times.",
         "Era il migliore dei tempi, era il peggiore dei tempi."),
        ("No one is useless in this world who lightens the burdens of another.",
         "Nessuno è inutile in questo mondo se allevia il peso di un altro."),
        ("Have a heart that never hardens, and a temper that never tires, and a touch that never hurts.",
         "Abbi un cuore che non s'indurisce mai, un animo che non si stanca e un tocco che non ferisce."),
    ]),
    ("Charlotte Brontë", "1816–1855", "19th-Century Novel", "Charlotte_Brontë", [
        ("I am no bird; and no net ensnares me: I am a free human being with an independent will.",
         "Non sono un uccello e nessuna rete m'intrappola: sono un essere umano libero con volontà indipendente."),
        ("I would always rather be happy than dignified.",
         "Preferirei sempre essere felice piuttosto che solenne."),
    ]),
    ("Emily Brontë", "1818–1848", "19th-Century Novel", "Emily_Brontë", [
        ("Whatever our souls are made of, his and mine are the same.",
         "Di qualunque cosa siano fatte le nostre anime, la sua e la mia sono identiche."),
        ("Every leaf speaks bliss to me, fluttering from the autumn tree.",
         "Ogni foglia mi parla di beatitudine mentre volteggia dall'albero d'autunno."),
    ]),
    ("Ivan Turgenev", "1818–1883", "19th-Century Novel", "Ivan_Turgenev", [
        ("If we wait for the moment when everything is ready, we shall never begin.",
         "Se aspettiamo il momento in cui tutto sia pronto, non cominceremo mai."),
        ("Words alone do not make a writer; it is the silence between them that reveals the heart.",
         "Non bastano le parole per fare uno scrittore: è il silenzio tra esse che rivela il cuore."),
    ]),
    ("Herman Melville", "1819–1891", "19th-Century Novel", "Herman_Melville", [
        ("It is not down on any map; true places never are.",
         "Non è segnato su alcuna carta: i luoghi veri non lo sono mai."),
        ("To produce a mighty book, you must choose a mighty theme.",
         "Per scrivere un libro potente bisogna scegliere un tema potente."),
        ("We cannot live only for ourselves; a thousand fibers connect us with our fellow men.",
         "Non possiamo vivere solo per noi stessi: mille fili invisibili ci legano agli altri."),
    ]),
    ("George Eliot", "1819–1880", "19th-Century Novel", "George_Eliot", [
        ("It is never too late to be what you might have been.",
         "Non è mai troppo tardi per essere ciò che avresti potuto essere."),
        ("What do we live for, if it is not to make life less difficult to each other?",
         "A che scopo viviamo, se non per renderci la vita meno difficile l'un l'altro?"),
        ("Animals are such agreeable friends—they ask no questions; they pass no criticisms.",
         "Gli animali sono amici meravigliosi: non fanno domande e non pronunciano critiche."),
    ]),
    ("Gustave Flaubert", "1821–1880", "19th-Century Novel", "Gustave_Flaubert", [
        ("Do not read, as children do, to amuse yourself, or like the ambitious, for instruction. Read in order to live.",
         "Non leggere per svago o per ambizione: leggi per vivere."),
        ("Be regular and orderly in your life, so that you may be violent and original in your work.",
         "Sii regolare e ordinato nella vita, per poter essere impetuoso e originale nell'opera."),
        ("The artist in his work must be like God in creation: invisible and all-powerful.",
         "L'artista nella sua opera deve essere come Dio nella creazione: invisibile e onnipotente."),
    ]),
    ("Fyodor Dostoevsky", "1821–1881", "19th-Century Novel", "Fyodor_Dostoevsky", [
        ("Beauty will save the world.",
         "La bellezza salverà il mondo."),
        ("The mystery of human existence lies not in just staying alive, but in finding something to live for.",
         "Il mistero dell'esistenza umana non sta soltanto nel vivere, ma nel sapere per che cosa si vive."),
        ("The soul is healed by being with children.",
         "L'anima guarisce stando insieme ai bambini."),
    ]),
    ("Leo Tolstoy", "1828–1910", "19th-Century Novel", "Leo_Tolstoy", [
        ("All happy families are alike; each unhappy family is unhappy in its own way.",
         "Tutte le famiglie felici si somigliano; ogni famiglia infelice è infelice a modo suo."),
        ("The two most powerful warriors are patience and time.",
         "I due guerrieri più potenti sono la pazienza e il tempo."),
        ("Everyone thinks of changing the world, but no one thinks of changing himself.",
         "Tutti pensano a cambiare il mondo, ma nessuno pensa a cambiare sé stesso."),
    ]),
    ("Jules Verne", "1828–1905", "19th-Century Novel", "Jules_Verne", [
        ("Anything one man can imagine, other men can make real.",
         "Tutto ciò che un uomo è capace di immaginare, altri uomini sapranno realizzarlo."),
        ("Reality provides us with facts so romantic that imagination itself could add nothing to them.",
         "La realtà offre fatti così straordinari che la fantasia stessa non saprebbe aggiungervi nulla."),
        ("Science is made up of mistakes, but they are mistakes which it is useful to make.",
         "La scienza è fatta di errori, ma di errori utili perché conducono passo dopo passo alla verità."),
    ]),
    ("Lewis Carroll", "1832–1898", "19th-Century Novel", "Lewis_Carroll", [
        ("If you don't know where you are going, any road will get you there.",
         "Se non sai dove stai andando, qualsiasi strada ti ci porterà."),
        ("Why, sometimes I've believed as many as six impossible things before breakfast.",
         "A volte riesco a credere persino a sei cose impossibili prima di colazione."),
        ("Begin at the beginning and go on till you come to the end: then stop.",
         "Comincia dal principio, vai avanti fino alla fine, e poi fermati."),
    ]),
    ("Louisa May Alcott", "1832–1888", "19th-Century Novel", "Louisa_May_Alcott", [
        ("I am not afraid of storms, for I am learning how to sail my ship.",
         "Non temo le tempeste, perché sto imparando a governare la mia nave."),
        ("She is too fond of books, and it has turned her brain.",
         "Ama troppo i libri, e i libri le hanno acceso la mente di libertà."),
    ]),
    ("Mark Twain", "1835–1910", "19th-Century Novel", "Mark_Twain", [
        ("The two most important days in your life are the day you are born and the day you find out why.",
         "I due giorni più importanti della tua vita sono quello in cui nasci e quello in cui scopri perché."),
        ("The difference between the almost right word and the right word is the difference between the lightning bug and the lightning.",
         "La differenza tra la parola quasi giusta e la parola giusta è la stessa che passa tra una lucciola e un fulmine."),
        ("A classic is a book which people praise and don't read.",
         "Un classico è un libro che tutti lodano ma che pochi leggono."),
    ]),
    ("Machado de Assis", "1839–1908", "19th-Century Novel", "Machado_de_Assis", [
        ("Time is an invisible fabric on which we can embroider anything.",
         "Il tempo è un tessuto invisibile su cui possiamo ricamare qualunque cosa."),
        ("Each season of life is an edition that corrects the previous one.",
         "Ogni stagione della vita è un'edizione che corregge la precedente."),
    ]),
    ("Giovanni Verga", "1840–1922", "19th-Century Novel", "Giovanni_Verga", [
        ("The work of art must seem to have made itself.",
         "L'opera d'arte dovrà sembrare essersi fatta da sé."),
        ("The hand of the artist must remain completely invisible behind the truth of the story.",
         "La mano dell'artista deve rimanere assolutamente invisibile dietro la verità del racconto."),
    ]),
    ("Émile Zola", "1840–1902", "19th-Century Novel", "Émile_Zola", [
        ("If you ask me what I came to do in this world, I, an artist, will answer you: I am here to live out loud.",
         "Se mi chiedi cosa sono venuto a fare al mondo, io artista rispondo: sono qui per vivere a voce alta."),
        ("The truth is on the march, and nothing will stop it.",
         "La verità è in cammino e nulla potrà fermarla."),
    ]),
    ("Thomas Hardy", "1840–1928", "19th-Century Novel", "Thomas_Hardy", [
        ("A writer's duty is to record the unrecorded sorrows and quiet endurance of ordinary lives.",
         "Il compito dello scrittore è custodire i dolori silenziosi e la forza discreta delle vite comuni."),
        ("Time changes everything except something within us which is always surprised by change.",
         "Il tempo cambia tutto, tranne quella parte di noi che resta sempre sorpresa dal cambiamento."),
    ]),
    ("Henry James", "1843–1916", "19th-Century Novel", "Henry_James", [
        ("Three things in human life are important: the first is to be kind; the second is to be kind; and the third is to be kind.",
         "Tre cose contano nella vita: la prima è essere gentili, la seconda è essere gentili, la terza è essere gentili."),
        ("Try to be one of the people on whom nothing is lost.",
         "Cerca di essere una di quelle persone per cui nulla va perduto."),
        ("Summer afternoon—to me those have always been the two most beautiful words in the English language.",
         "Pomeriggio d'estate: per me queste sono sempre state le parole più belle della lingua."),
    ]),
    ("Bram Stoker", "1847–1912", "19th-Century Novel", "Bram_Stoker", [
        ("We learn from failure, not from success.",
         "Si impara dal fallimento, non dal successo."),
        ("There are darknesses in life and there are lights, and you are one of the lights.",
         "Ci sono oscurità nella vita e ci sono luci, e tu sei una di quelle luci."),
    ]),
    ("Robert Louis Stevenson", "1850–1894", "19th-Century Novel", "Robert_Louis_Stevenson", [
        ("Don't judge each day by the harvest you reap, but by the seeds that you plant.",
         "Non giudicare ogni giorno dal raccolto che mieti, ma dai semi che pianti."),
        ("To travel hopefully is a better thing than to arrive.",
         "Viaggiare con speranza vale più dell'arrivare."),
        ("Keep your fears to yourself, but share your courage with others.",
         "Tieni per te le tue paure, ma condividi il tuo coraggio con gli altri."),
    ]),
    ("Oscar Wilde", "1854–1900", "19th-Century Novel", "Oscar_Wilde", [
        ("Be yourself; everyone else is already taken.",
         "Sii te stesso: tutti gli altri sono già presi."),
        ("We are all in the gutter, but some of us are looking at the stars.",
         "Siamo tutti nel fango, ma alcuni di noi guardano le stelle."),
        ("There is no such thing as a moral or an immoral book; books are well written, or badly written.",
         "Non esistono libri morali o immorali: esistono libri scritti bene o scritti male."),
    ]),
    ("Arthur Conan Doyle", "1859–1930", "19th-Century Novel", "Arthur_Conan_Doyle", [
        ("When you have eliminated the impossible, whatever remains, however improbable, must be the truth.",
         "Eliminato l'impossibile, ciò che resta, per quanto improbabile, deve essere la verità."),
        ("You see, but you do not observe. The distinction is clear.",
         "Tu vedi, ma non osservi: la differenza è netta."),
    ]),
    ("Anton Chekhov", "1860–1904", "19th-Century Novel", "Anton_Chekhov", [
        ("Don't tell me the moon is shining; show me the glint of light on broken glass.",
         "Non dirmi che la luna splende: mostrami il bagliore della luce su un vetro rotto."),
        ("Brevity is the sister of talent.",
         "La brevità è sorella del talento."),
        ("Knowledge is of no value unless you put it into practice.",
         "La conoscenza non ha valore se non la metti in pratica."),
    ]),

    # =========================================================================
    # MODERNIST & 20TH-CENTURY POETS
    # =========================================================================
    ("Rabindranath Tagore", "1861–1941", "20th-Century Poetry", "Rabindranath_Tagore", [
        ("You can't cross the sea merely by standing and staring at the water.",
         "Non si attraversa il mare restando semplicemente sulla riva a fissare l'acqua."),
        ("Faith is the bird that feels the light when the dawn is still dark.",
         "La fede è l'uccello che sente la luce quando l'alba è ancora buia."),
        ("Clouds come floating into my life, no longer to carry rain, but to add color to my sunset sky.",
         "Le nuvole entrano nella mia vita non più per portare pioggia, ma per dare colore al mio tramonto."),
    ]),
    ("Constantine P. Cavafy", "1863–1933", "20th-Century Poetry", "Constantine_P._Cavafy", [
        ("As you set out for Ithaka, hope your road is a long one, full of adventure, full of discovery.",
         "Quando ti metterai in viaggio per Itaca, augurati che la strada sia lunga, ricca di avventure e di scoperte."),
        ("Ithaka gave you the marvelous journey; without her you would not have set out.",
         "Itaca ti ha donato il bel viaggio: senza di lei non ti saresti mai messo in cammino."),
    ]),
    ("Robert Frost", "1874–1963", "20th-Century Poetry", "Robert_Frost", [
        ("In three words I can sum up everything I've learned about life: it goes on.",
         "In tre parole posso riassumere tutto ciò che ho imparato dalla vita: va avanti."),
        ("Two roads diverged in a wood, and I—I took the one less traveled by.",
         "Due strade divergevano in un bosco, e io presi quella meno battuta."),
        ("Poetry is when an emotion has found its thought and the thought has found words.",
         "La poesia nasce quando un'emozione trova il suo pensiero e il pensiero trova le parole."),
    ]),
    ("Guillaume Apollinaire", "1880–1918", "20th-Century Poetry", "Guillaume_Apollinaire", [
        ("Come to the edge, he said. They came, he pushed them, and they flew.",
         "Venite sull'orlo, disse. Vennero, li spinse, e volarono."),
        ("Now and then it's good to pause in our pursuit of happiness and just be happy.",
         "Ogni tanto fa bene fermarsi nella ricerca della felicità e semplicemente essere felici."),
    ]),
    ("Kahlil Gibran", "1883–1931", "20th-Century Poetry", "Kahlil_Gibran", [
        ("Out of suffering have emerged the strongest souls; the most massive characters are seared with scars.",
         "Dalla sofferenza sono nate le anime più forti: i caratteri più saldi portano cicatrici."),
        ("Your children are not your children; they are the sons and daughters of life's longing for itself.",
         "I vostri figli non sono figli vostri: sono figli e figlie del desiderio che la vita ha di sé stessa."),
        ("Poetry is a deal of joy and pain and wonder, with a dash of the dictionary.",
         "La poesia è fatta di gioia, dolore e meraviglia, con un pizzico di dizionario."),
    ]),
    ("Umberto Saba", "1883–1957", "20th-Century Poetry", "Umberto_Saba", [
        ("What remains for poets is to write honest poetry.",
         "Ai poeti resta da fare la poesia onesta."),
        ("A true verse needs no ornament when it carries the warmth of everyday life.",
         "Un verso vero non ha bisogno di ornamenti quando custodisce il calore della vita quotidiana."),
    ]),
    ("Fernando Pessoa", "1888–1935", "20th-Century Poetry", "Fernando_Pessoa", [
        ("Literature is the most agreeable way of ignoring life.",
         "La letteratura è il modo più gradevole di ignorare la vita."),
        ("I carry within me all the dreams of the world.",
         "Porto dentro di me tutti i sogni del mondo."),
        ("To be great, be whole: exclude nothing, exaggerate nothing that is not you.",
         "Per essere grande, sii intero: nulla di tuo esagera o escludi."),
    ]),
    ("T. S. Eliot", "1888–1965", "20th-Century Poetry", "T._S._Eliot", [
        ("We shall not cease from exploration, and the end of all our exploring will be to arrive where we started.",
         "Non smetteremo di esplorare, e alla fine arriveremo dove siamo partiti riconoscendo il luogo per la prima volta."),
        ("Only those who will risk going too far can possibly find out how far one can go.",
         "Solo chi rischia di andare troppo lontano può scoprire quanto lontano si può arrivare."),
        ("Genuine poetry can communicate before it is understood.",
         "La vera poesia riesce a comunicare ancora prima di essere compresa."),
    ]),
    ("Giuseppe Ungaretti", "1888–1970", "20th-Century Poetry", "Giuseppe_Ungaretti", [
        ("I illuminate myself with immensity.",
         "M'illumino d'immenso."),
        ("We stand as leaves on trees in autumn.",
         "Si sta come d'autunno sugli alberi le foglie."),
        ("When I find in this silence of mine a word, it is carved into my life like an abyss.",
         "Quando trovo in questo mio silenzio una parola, scavata è nella mia vita come un abisso."),
    ]),
    ("Anna Akhmatova", "1889–1966", "20th-Century Poetry", "Anna_Akhmatova", [
        ("You will hear thunder and remember me, and think: she wanted storms.",
         "Udirai il tuono e ti ricorderai di me, pensando: lei amava le tempeste."),
        ("If only you knew from what rubbish verses grow, knowing no shame.",
         "Se solo sapeste da quale umile materia nascono i versi, senza vergogna."),
    ]),
    ("Boris Pasternak", "1890–1960", "20th-Century Poetry", "Boris_Pasternak", [
        ("Literature is the art of discovering something extraordinary about ordinary people.",
         "La letteratura è l'arte di scoprire qualcosa di straordinario nelle persone comuni."),
        ("To live a life is not as simple as crossing a field.",
         "Vivere una vita non è semplice come attraversare un campo."),
    ]),
    ("Marina Tsvetaeva", "1892–1941", "20th-Century Poetry", "Marina_Tsvetaeva", [
        ("My verses will have their turn, just like precious wines.",
         "Anche ai miei versi, come ai vini preziosi, verrà il loro tempo."),
        ("A poet begins where speech runs out of breath.",
         "Il poeta comincia là dove il linguaggio comune rimane senza fiato."),
    ]),
    ("Eugenio Montale", "1896–1981", "20th-Century Poetry", "Eugenio_Montale", [
        ("Ask us not for the word that squares from every side our shapeless soul.",
         "Non chiederci la parola che squadri da ogni lato l'animo nostro informe."),
        ("Often I have met the evil of living: it was the strangled brook that gurgles.",
         "Spesso il male di vivere ho incontrato: era il rivo strozzato che gorgoglia."),
        ("Poetry is one of the few forms of resistance against the noise of conformity.",
         "La poesia resta una delle poche resistenze possibili al rumore del conformismo."),
    ]),
    ("Federico García Lorca", "1898–1936", "20th-Century Poetry", "Federico_García_Lorca", [
        ("A book is a voice that refuses to die.",
         "Se avessi fame e fossi solo per strada, non chiederei un pane, ma mezzo pane e un libro."),
        ("Poetry is the union of two words that one never supposed could be united.",
         "La poesia è l'unione di due parole che nessuno aveva mai supposto potessero incontrarsi."),
        ("Green, how I want you green. Green wind. Green branches.",
         "Verde, che ti voglio verde. Verde vento. Verdi rami."),
    ]),
    ("Jacques Prévert", "1900–1977", "20th-Century Poetry", "Jacques_Prévert", [
        ("Even if happiness forgets you a little bit, never completely forget about it.",
         "Anche se la felicità si dimentica un po' di te, tu non dimenticarti mai del tutto di lei."),
        ("To paint the portrait of a bird, first paint a cage with an open door.",
         "Per fare il ritratto di un uccello, dipingi prima una gabbia con la porta aperta."),
    ]),
    ("Salvatore Quasimodo", "1901–1968", "20th-Century Poetry", "Salvatore_Quasimodo", [
        ("Everyone stands alone at the heart of the earth, pierced by a ray of sun: and suddenly it is evening.",
         "Ognuno sta solo sul cuor della terra trafitto da un raggio di sole: ed è subito sera."),
        ("Poetry is the revelation of a feeling that the poet believes to be interior and personal, which the reader recognizes as his own.",
         "La poesia rivela un sentimento intimo che il lettore riconosce subito come proprio."),
    ]),
    ("Langston Hughes", "1901–1967", "20th-Century Poetry", "Langston_Hughes", [
        ("Hold fast to dreams, for if dreams die, life is a broken-winged bird that cannot fly.",
         "Stringi forte i sogni, perché se i sogni muoiono la vita è un uccello dalle ali spezzate."),
        ("What happens to a dream deferred? Does it dry up like a raisin in the sun?",
         "Che cosa accade a un sogno rimandato? Si secca come un acino d'uva al sole?"),
    ]),
    ("Pablo Neruda", "1904–1973", "20th-Century Poetry", "Pablo_Neruda", [
        ("You can cut all the flowers, but you cannot keep spring from coming.",
         "Potranno tagliare tutti i fiori, ma non fermeranno mai la primavera."),
        ("Poetry is an act of peace.",
         "La poesia è un atto di pace."),
        ("Laughter is the language of the soul.",
         "Il riso è il linguaggio dell'anima."),
    ]),
    ("Octavio Paz", "1914–1998", "20th-Century Poetry", "Octavio_Paz", [
        ("Poetry is in love with the instant and seeks to relive it in the poem.",
         "La poesia è innamorata dell'istante e cerca di farlo rivivere nel verso."),
        ("Wisdom lies neither in fixity nor in change, but in the dialectic between the two.",
         "La saggezza non sta nell'immobilità né nel mutamento, ma nel dialogo tra i due."),
    ]),
    ("Dylan Thomas", "1914–1953", "20th-Century Poetry", "Dylan_Thomas", [
        ("Do not go gentle into that good night. Rage, rage against the dying of the light.",
         "Non andartene docile in quella buona notte: infuria contro il morire della luce."),
        ("A good poem is a contribution to reality.",
         "Una buona poesia è un contributo alla realtà."),
    ]),
    ("Paul Celan", "1920–1970", "20th-Century Poetry", "Paul_Celan", [
        ("A poem can be a message in a bottle, sent out in the belief it may somewhere wash up on shore.",
         "Una poesia può essere un messaggio in bottiglia, affidato al mare nella speranza di una riva."),
        ("Speak—but keep yes and no unsplit.",
         "Parla anche tu, ma non separare il sì dal no."),
    ]),
    ("Charles Bukowski", "1920–1994", "20th-Century Poetry", "Charles_Bukowski", [
        ("Find what you love and let it kill you.",
         "Trova ciò che ami e lascia che ti travolga."),
        ("Poetry is what happens when nothing else can.",
         "La poesia è ciò che accade quando nient'altro può accadere."),
    ]),
    ("Wisława Szymborska", "1923–2012", "20th-Century Poetry", "Wisława_Szymborska", [
        ("Reading books is the most glorious pastime that humankind has yet devised.",
         "Leggere libri è il gioco più bello che l'umanità abbia inventato."),
        ("Nothing twice, nothing quite like this; no two nights will be alike.",
         "Nulla due volte accade né accadrà: nessuna notte sarà uguale a un'altra."),
        ("Inspiration is born from a continuous 'I don't know.'",
         "L'ispirazione nasce da un ostinato 'non lo so'."),
    ]),
    ("Maya Angelou", "1928–2014", "20th-Century Poetry", "Maya_Angelou", [
        ("People will forget what you said, people will forget what you did, but people will never forget how you made them feel.",
         "Le persone dimenticheranno ciò che hai detto e fatto, ma non dimenticheranno mai come le hai fatte sentire."),
        ("There is no greater agony than bearing an untold story inside you.",
         "Non c'è tormento più grande che portare dentro di sé una storia mai raccontata."),
        ("Still I rise.",
         "Eppure mi rialzo."),
    ]),
    ("Alda Merini", "1931–2009", "20th-Century Poetry", "Alda_Merini", [
        ("I love those who choose me even when they do not need me.",
         "Mi piace chi sceglie con cura le parole non dette."),
        ("Poetry is a quiet shelter where pain learns how to sing.",
         "La poesia è un rifugio segreto dove il dolore impara a cantare."),
        ("We are all little islands looking for a sea that understands us.",
         "Siamo tutti fragili fioriture che cercano la luce anche tra le crepe."),
    ]),
    ("Sylvia Plath", "1932–1963", "20th-Century Poetry", "Sylvia_Plath", [
        ("Let me live, love, and say it well in good sentences.",
         "Lasciami vivere, amare e dirlo bene, con belle frasi."),
        ("The worst enemy to creativity is self-doubt.",
         "Il peggior nemico della creatività è il dubbio su sé stessi."),
    ]),
    ("Seamus Heaney", "1939–2013", "20th-Century Poetry", "Seamus_Heaney", [
        ("If you have the words, there's always a chance that you'll find the way.",
         "Se possiedi le parole, c'è sempre la possibilità di trovare la strada."),
        ("Walk on air against your better judgement.",
         "Cammina nell'aria anche contro il tuo stesso buon senso."),
    ]),

    # =========================================================================
    # 20TH-CENTURY NOVELISTS & ESSAYISTS
    # =========================================================================
    ("Joseph Conrad", "1857–1924", "20th-Century Novel", "Joseph_Conrad", [
        ("My task is, by the power of the written word, to make you hear, to make you feel, and above all to make you see.",
         "Il mio compito, con la parola scritta, è farvi udire, farvi sentire e soprattutto farvi vedere."),
        ("We live as we dream—alone.",
         "Viviamo come sogniamo: soli."),
    ]),
    ("Italo Svevo", "1861–1928", "20th-Century Novel", "Italo_Svevo", [
        ("Life is neither ugly nor beautiful, but original.",
         "La vita non è né brutta né bella, ma è originale."),
        ("Writing is a way of preserving life from the haste of forgetting.",
         "Scrivere è un modo di salvare la vita dalla fretta dell'oblio."),
    ]),
    ("H. G. Wells", "1866–1946", "20th-Century Novel", "H._G._Wells", [
        ("If we don't end war, war will end us.",
         "Se non porremo fine alla guerra, sarà la guerra a porre fine a noi."),
        ("Adapt or perish, now as ever, is nature's inexorable imperative.",
         "Adattarsi o perire resta l'imperativo inesorabile della natura."),
    ]),
    ("Luigi Pirandello", "1867–1936", "20th-Century Novel", "Luigi_Pirandello", [
        ("You will learn at your own expense that in the long journey of life you will meet many masks and few faces.",
         "Imparerai a tue spese che nel lungo tragitto della vita incontrerai tante maschere e pochi volti."),
        ("Life is full of infinite absurdities that do not even need to appear plausible, since they are true.",
         "La vita è piena di infinite assurdità che non hanno nemmeno bisogno di sembrare verosimili, perché sono vere."),
        ("Each of us believes himself to be one, yet is a hundred thousand different selves.",
         "Uno, nessuno e centomila: ciascuno si crede uno, ma muta in ogni sguardo altrui."),
    ]),
    ("Marcel Proust", "1871–1922", "20th-Century Novel", "Marcel_Proust", [
        ("The real voyage of discovery consists not in seeking new landscapes, but in having new eyes.",
         "Il vero viaggio di scoperta non consiste nel cercare nuove terre, ma nell'avere nuovi occhi."),
        ("Let us be grateful to people who make us happy; they are the charming gardeners who make our souls blossom.",
         "Siate grati a chi vi rende felici: sono gli incantevoli giardinieri che fanno fiorire la nostra anima."),
        ("Every reader, as he reads, is actually the reader of himself.",
         "Ogni lettore, quando legge, è in realtà il lettore di sé stesso."),
    ]),
    ("Thomas Mann", "1875–1955", "20th-Century Novel", "Thomas_Mann", [
        ("A writer is someone for whom writing is more difficult than it is for other people.",
         "Uno scrittore è qualcuno per cui scrivere è più difficile che per gli altri."),
        ("Order and simplification are the first steps toward the mastery of a subject.",
         "Ordine e semplificazione sono i primi passi verso la padronanza di un argomento."),
        ("Speech is civilization itself; it is silence which isolates.",
         "La parola è la civiltà stessa; è il silenzio che isola."),
    ]),
    ("Jack London", "1876–1916", "20th-Century Novel", "Jack_London", [
        ("You can't wait for inspiration. You have to go after it with a club.",
         "Non puoi aspettare l'ispirazione: devi andarle incontro con determinazione."),
        ("The proper function of man is to live, not to exist.",
         "Il vero compito dell'uomo è vivere, non semplicemente esistere."),
    ]),
    ("Hermann Hesse", "1877–1962", "20th-Century Novel", "Hermann_Hesse", [
        ("Some of us think holding on makes us strong, but sometimes it is letting go.",
         "Alcuni pensano che tenere duro renda forti, ma a volte la vera forza è lasciar andare."),
        ("Words do not express thoughts very well; everything immediately becomes a little different when spoken.",
         "Le parole non esprimono mai appieno il pensiero: tutto cambia leggermente non appena viene detto."),
        ("Within you there is a stillness and a sanctuary to which you can retreat at any time.",
         "Dentro di te c'è una quiete e un santuario in cui puoi rifugiarti in ogni momento."),
    ]),
    ("Stefan Zweig", "1881–1942", "20th-Century Novel", "Stefan_Zweig", [
        ("Books are written to unite people above and beyond their own breath.",
         "I libri nascono per unire gli esseri umani oltre il tempo e lo spazio."),
        ("No one who has ever loved a book is ever completely alone.",
         "Chi ha davvero amato un libro non è mai completamente solo."),
    ]),
    ("James Joyce", "1882–1941", "20th-Century Novel", "James_Joyce", [
        ("Mistakes are the portals of discovery.",
         "Gli errori sono i portali della scoperta."),
        ("In the particular is contained the universal.",
         "Nel particolare è contenuto l'universale."),
        ("A man of genius makes no mistakes; his errors are volitional and are the portals of discovery.",
         "Un uomo di genio trasforma ogni deviazione in una nuova porta verso la scoperta."),
    ]),
    ("Virginia Woolf", "1882–1941", "20th-Century Novel", "Virginia_Woolf", [
        ("A woman must have money and a room of her own if she is to write fiction.",
         "Una donna deve avere denaro e una stanza tutta per sé per poter scrivere."),
        ("Lock up your libraries if you like; but there is no gate, no lock, no bolt that you can set upon the freedom of my mind.",
         "Chiudete pure a chiave le vostre biblioteche, ma non c'è cancello né serratura che possa chiudere la libertà della mia mente."),
        ("You cannot find peace by avoiding life.",
         "Non puoi trovare la pace evitando la vita."),
    ]),
    ("Franz Kafka", "1883–1924", "20th-Century Novel", "Franz_Kafka", [
        ("A book must be the axe for the frozen sea within us.",
         "Un libro deve essere l'ascia per il mare ghiacciato dentro di noi."),
        ("Paths are made by walking.",
         "I sentieri si costruiscono camminando."),
        ("Anyone who keeps the ability to see beauty never grows old.",
         "Chiunque conservi la capacità di vedere la bellezza non invecchia mai."),
    ]),
    ("Agatha Christie", "1890–1976", "20th-Century Novel", "Agatha_Christie", [
        ("The best time for planning a book is while you're doing the dishes.",
         "Il momento migliore per ideare un libro è mentre si lavano i piatti."),
        ("Very few of us are what we seem.",
         "Pochissimi tra noi sono davvero ciò che sembrano."),
    ]),
    ("Mikhail Bulgakov", "1891–1940", "20th-Century Novel", "Mikhail_Bulgakov", [
        ("Manuscripts don't burn.",
         "I manoscritti non bruciano."),
        ("To speak the truth is easy and pleasant.",
         "Dire la verità è facile e piacevole."),
    ]),
    ("J. R. R. Tolkien", "1892–1973", "20th-Century Novel", "J._R._R._Tolkien", [
        ("Not all those who wander are lost.",
         "Non tutti coloro che vagano sono perduti."),
        ("All we have to decide is what to do with the time that is given us.",
         "Tutto ciò che dobbiamo decidere è che cosa fare del tempo che ci viene dato."),
        ("Even the smallest person can change the course of the future.",
         "Anche la persona più piccola può cambiare il corso del futuro."),
    ]),
    ("F. Scott Fitzgerald", "1896–1940", "20th-Century Novel", "F._Scott_Fitzgerald", [
        ("So we beat on, boats against the current, borne back ceaselessly into the past.",
         "Così continuiamo a remare, barche contro corrente, risospinti senza posa nel passato."),
        ("That is part of the beauty of all literature: you discover that your longings are universal.",
         "Questa è la bellezza della letteratura: scoprire che i tuoi desideri sono universali."),
        ("Write because you have something to say, not because you want to say something.",
         "Non scrivi perché vuoi dire qualcosa, ma perché hai qualcosa da dire."),
    ]),
    ("William Faulkner", "1897–1962", "20th-Century Novel", "William_Faulkner", [
        ("Read, read, read. Read everything—trash, classics, good and bad, and see how they do it.",
         "Leggi tutto: classici, capolavori e libri imperfetti, e osserva come sono costruiti."),
        ("The past is never dead. It's not even past.",
         "Il passato non è mai morto. Non è neppure passato."),
        ("You cannot swim for new horizons until you have courage to lose sight of the shore.",
         "Non puoi nuotare verso nuovi orizzonti finché non hai il coraggio di perdere di vista la riva."),
    ]),
    ("C. S. Lewis", "1898–1963", "20th-Century Novel", "C._S._Lewis", [
        ("We read to know we are not alone.",
         "Leggiamo per sapere che non siamo soli."),
        ("You can never get a cup of tea large enough or a book long enough to suit me.",
         "Non esiste una tazza di tè abbastanza grande né un libro abbastanza lungo per me."),
        ("You are never too old to set another goal or to dream a new dream.",
         "Non sei mai troppo vecchio per fissare un nuovo traguardo o sognare un nuovo sogno."),
    ]),
    ("Ernest Hemingway", "1899–1961", "20th-Century Novel", "Ernest_Hemingway", [
        ("There is no friend as loyal as a book.",
         "Non esiste amico più leale di un libro."),
        ("The first draft of anything is always rough; rewriting is where the craft begins.",
         "La prima stesura è solo l'inizio: è nella riscrittura che nasce il mestiere."),
        ("Courage is grace under pressure.",
         "Il coraggio è la grazia sotto pressione."),
    ]),
    ("Jorge Luis Borges", "1899–1986", "20th-Century Novel", "Jorge_Luis_Borges", [
        ("I have always imagined that Paradise will be a kind of library.",
         "Ho sempre immaginato che il Paradiso sarà una specie di biblioteca."),
        ("Let others boast of the pages they have written; I am proud of those I have read.",
         "Che altri si vantino delle pagine che hanno scritto; io sono fiero di quelle che ho letto."),
        ("Time is the substance I am made of.",
         "Il tempo è la sostanza di cui sono fatto."),
    ]),
    ("Vladimir Nabokov", "1899–1977", "20th-Century Novel", "Vladimir_Nabokov", [
        ("Curiosity is insubordination in its purest form.",
         "La curiosità è insubordinazione nella sua forma più pura."),
        ("One cannot read a book: one can only reread it.",
         "Non si può leggere un libro: si può soltanto rileggerlo."),
        ("Literature was born not the day when a boy crying wolf ran out of the valley, but when he invented the story.",
         "La letteratura è nata il giorno in cui l'immaginazione ha dato forma a una storia vera oltre i fatti."),
    ]),
    ("Antoine de Saint-Exupéry", "1900–1944", "20th-Century Novel", "Antoine_de_Saint-Exupéry", [
        ("One sees clearly only with the heart; what is essential is invisible to the eye.",
         "Non si vede bene che col cuore: l'essenziale è invisibile agli occhi."),
        ("Perfection is achieved not when there is nothing more to add, but when there is nothing left to take away.",
         "La perfezione si raggiunge non quando non c'è più nulla da aggiungere, ma quando non resta più nulla da togliere."),
        ("It is the time you have wasted for your rose that makes your rose so important.",
         "È il tempo che hai perduto per la tua rosa che ha reso la tua rosa così importante."),
    ]),
    ("John Steinbeck", "1902–1968", "20th-Century Novel", "John_Steinbeck", [
        ("A great writer is the conscience of his time, speaking for those who have no voice.",
         "Uno scrittore ha il dovere di celebrare la capacità umana di grandezza nel cuore e nello spirito."),
        ("Ideas are like rabbits: you get a couple and learn how to handle them, and pretty soon you have a dozen.",
         "Le idee sono come semi: ne coltivi un paio e presto fiorisce un intero giardino."),
        ("And now that you don't have to be perfect, you can be good.",
         "E ora che non devi essere perfetto, puoi finalmente essere buono."),
    ]),
    ("George Orwell", "1903–1950", "20th-Century Novel", "George_Orwell", [
        ("Good prose is like a windowpane.",
         "Una buona prosa è trasparente come un vetro di finestra."),
        ("In a time of deceit, telling the truth is a revolutionary act.",
         "In tempi di menzogna universale, dire la verità è un atto rivoluzionario."),
        ("Who controls the past controls the future; who controls the present controls the past.",
         "Chi controlla il passato controlla il futuro; chi controlla il presente controlla il passato."),
    ]),
    ("Marguerite Yourcenar", "1903–1987", "20th-Century Novel", "Marguerite_Yourcenar", [
        ("Building a library is like building a granary against a winter of the spirit.",
         "Fondare biblioteche è un po' come costruire ancora granai pubblici contro un inverno dello spirito."),
        ("To understand a single life completely is to understand the whole human race.",
         "Comprendere fino in fondo una sola vita significa comprendere l'intera umanità."),
    ]),
    ("Samuel Beckett", "1906–1989", "20th-Century Novel", "Samuel_Beckett", [
        ("Ever tried. Ever failed. No matter. Try again. Fail again. Fail better.",
         "Hai provato, hai fallito. Non importa: riprova, fallisci ancora, fallisci meglio."),
        ("Words are all we have.",
         "Le parole sono tutto ciò che abbiamo."),
    ]),
    ("Dino Buzzati", "1906–1972", "20th-Century Novel", "Dino_Buzzati", [
        ("Every day we wait for something extraordinary, without noticing that life itself is passing by.",
         "Ogni giorno attendiamo qualcosa di straordinario, senza accorgerci che intanto la vita passa."),
        ("The desert is not empty; it is filled with everything we keep postponing.",
         "Il deserto non è vuoto: è pieno di tutto ciò che continuiamo a rimandare."),
    ]),
    ("Cesare Pavese", "1908–1950", "20th-Century Novel", "Cesare_Pavese", [
        ("We do not remember days, we remember moments.",
         "Non si ricordano i giorni, si ricordano gli attimi."),
        ("To travel is a brutality: it forces you to trust strangers and lose sight of familiar comfort.",
         "Viaggiare costringe a fidarsi degli sconosciuti e a scoprire chi siamo lontano da casa."),
        ("The only joy in the world is to begin.",
         "L'unica gioia al mondo è cominciare."),
    ]),
    ("Simone de Beauvoir", "1908–1986", "20th-Century Novel", "Simone_de_Beauvoir", [
        ("Change your life today. Don't gamble on the future, act now, without delay.",
         "Cambia la tua vita oggi: non scommettere sul futuro, agisci subito senza indugio."),
        ("One is not born, but rather becomes, a woman.",
         "Donna non si nasce, lo si diventa."),
    ]),
    ("Elsa Morante", "1912–1985", "20th-Century Novel", "Elsa_Morante", [
        ("A true novel gives back to the world the wonder that habit steals away.",
         "Un vero romanzo restituisce al mondo lo stupore che l'abitudine ci sottrae."),
        ("Attention is the purest form of love.",
         "L'attenzione è la forma più pura dell'amore."),
    ]),
    ("Albert Camus", "1913–1960", "20th-Century Novel", "Albert_Camus", [
        ("In the midst of winter, I found there was, within me, an invincible summer.",
         "Nel cuore dell'inverno ho finalmente scoperto che dentro di me esiste un'invincibile estate."),
        ("Fiction is the lie through which we tell the truth.",
         "La finzione è la menzogna attraverso cui diciamo la verità."),
        ("To create is to live twice.",
         "Creare è vivere due volte."),
    ]),
    ("Julio Cortázar", "1914–1984", "20th-Century Novel", "Julio_Cortázar", [
        ("Nothing is lost if one has the courage to proclaim that all is lost and we must begin anew.",
         "Nulla è perduto se si ha il coraggio di ricominciare tutto da capo."),
        ("We were walking without looking for each other, yet knowing we were walking to find each other.",
         "Camminavamo senza cercarci, ma sapendo che camminavamo per incontrarci."),
    ]),
    ("Primo Levi", "1919–1987", "20th-Century Novel", "Primo_Levi", [
        ("Understanding is necessary, because what happened can happen again.",
         "Se comprendere è impossibile, conoscere è necessario, perché ciò che è accaduto può ritornare."),
        ("To write clearly is an act of respect toward the reader.",
         "Scrivere con chiarezza è un atto di rispetto verso il lettore."),
        ("Memory is a marvelous yet fallacious instrument that must be guarded with care.",
         "La memoria umana è uno strumento meraviglioso ma fallace che va custodito con cura."),
    ]),
    ("Ray Bradbury", "1920–2012", "20th-Century Novel", "Ray_Bradbury", [
        ("You don't have to burn books to destroy a culture. Just get people to stop reading them.",
         "Non serve bruciare i libri per distruggere una cultura: basta far sì che la gente smetta di leggerli."),
        ("Stuff your eyes with wonder; live as if you'd drop dead in ten seconds.",
         "Riempi gli occhi di meraviglia e vivi ogni istante con pienezza."),
        ("Jump, and you will find out how to unfold your wings as you fall.",
         "Lanciati, e scoprirai come spiegare le ali lungo il volo."),
    ]),
    ("Kurt Vonnegut", "1922–2007", "20th-Century Novel", "Kurt_Vonnegut", [
        ("We are what we pretend to be, so we must be careful about what we pretend to be.",
         "Siamo ciò che fingiamo di essere, perciò dobbiamo stare attenti a ciò che fingiamo di essere."),
        ("Enjoy the little things in life, for one day you'll look back and realize they were the big things.",
         "Apprezza le piccole cose della vita: un giorno capirai che erano le più grandi."),
        ("So it goes.",
         "Così va la vita."),
    ]),
    ("José Saramago", "1922–2010", "20th-Century Novel", "José_Saramago", [
        ("Inside us there is something that has no name; that something is what we are.",
         "Dentro di noi c'è qualcosa che non ha nome, e quel qualcosa è ciò che siamo."),
        ("If you can see, look. If you can look, observe.",
         "Se puoi vedere, guarda. Se puoi guardare, osserva."),
        ("Chaos is merely order waiting to be deciphered.",
         "Il caos è soltanto un ordine ancora da decifrare."),
    ]),
    ("Italo Calvino", "1923–1985", "20th-Century Novel", "Italo_Calvino", [
        ("A classic is a book that has never finished saying what it has to say.",
         "Un classico è un libro che non ha mai finito di dire quel che ha da dire."),
        ("Take life lightly, for lightness is not superficiality, but gliding over things from above.",
         "Prendete la vita con leggerezza: la leggerezza non è superficialità, ma planare sulle cose dall'alto."),
        ("Fantasy is a place where it rains inside.",
         "La fantasia è un posto ci piove dentro."),
        ("Cities, like dreams, are made of desires and fears.",
         "Le città, come i sogni, sono costruite di desideri e di paure."),
    ]),
    ("Truman Capote", "1924–1984", "20th-Century Novel", "Truman_Capote", [
        ("Finishing a book is just like you took a child out in the back yard and said goodbye.",
         "Ogni frase ben costruita ha il ritmo segreto di una musica."),
        ("I believe more in the scissors than I do in the pencil.",
         "Credo più nelle forbici che nella matita."),
    ]),
    ("Gabriel García Márquez", "1927–2014", "20th-Century Novel", "Gabriel_García_Márquez", [
        ("What matters in life is not what happens to you, but what you remember and how you remember it.",
         "La vita non è quella che si è vissuta, ma quella che si ricorda e come la si ricorda per raccontarla."),
        ("It is not true that people stop pursuing dreams because they grow old; they grow old because they stop pursuing dreams.",
         "Non si smette di sognare perché si invecchia: si invecchia perché si smette di sognare."),
        ("No medicine cures what happiness cannot.",
         "Nessuna medicina guarisce ciò che la felicità non può guarire."),
    ]),
    ("Milan Kundera", "1929–2023", "20th-Century Novel", "Milan_Kundera", [
        ("The struggle of man against power is the struggle of memory against forgetting.",
         "La lotta dell'uomo contro il potere è la lotta della memoria contro l'oblio."),
        ("The novelist is neither historian nor prophet: he is an explorer of existence.",
         "Il romanziere non è né storico né profeta: è un esploratore dell'esistenza."),
    ]),
    ("Toni Morrison", "1931–2019", "20th-Century Novel", "Toni_Morrison", [
        ("If there's a book that you want to read, but it hasn't been written yet, then you must write it.",
         "Se c'è un libro che vorresti leggere ma non è ancora stato scritto, allora devi scriverlo tu."),
        ("If you want to fly, you have to give up the things that weigh you down.",
         "Se vuoi volare devi lasciare andare ciò che ti appesantisce."),
        ("Freeing yourself was one thing; claiming ownership of that freed self was another.",
         "Liberarsi è una cosa; diventare davvero padroni di sé stessi è un'altra."),
    ]),
    ("Umberto Eco", "1932–2016", "20th-Century Novel", "Umberto_Eco", [
        ("He who does not read, at seventy years old will have lived only one life; he who reads will have lived five thousand years.",
         "Chi non legge, a settant'anni avrà vissuto una sola vita; chi legge avrà vissuto cinquemila anni."),
        ("Books are not made to be believed, but to be subjected to inquiry.",
         "I libri non sono fatti per crederci, ma per essere sottoposti a indagine."),
        ("We live for books.",
         "Noi viviamo per i libri."),
    ]),
    ("Haruki Murakami", "1949–", "20th-Century Novel", "Haruki_Murakami", [
        ("If you only read the books that everyone else is reading, you can only think what everyone else is thinking.",
         "Se leggi solo i libri che leggono tutti, potrai pensare solo ciò che pensano tutti."),
        ("Pain is inevitable. Suffering is optional.",
         "Il dolore è inevitabile. La sofferenza è facoltativa."),
        ("Memories warm you up from the inside, yet they also tear you apart.",
         "I ricordi ti riscaldano da dentro, e allo stesso tempo ti scuotono l'anima."),
    ]),
    ("Aldous Huxley", "1894–1963", "20th-Century Novel", "Aldous_Huxley", [
        ("Words can be like X-rays if you use them properly—they'll go through anything.",
         "Le parole, usate bene, sono come raggi X: attraversano qualsiasi cosa."),
        ("Experience is not what happens to a man; it is what a man does with what happens to him.",
         "L'esperienza non è ciò che accade a un uomo, ma ciò che egli fa di ciò che gli accade."),
    ]),
    ("Friedrich Hölderlin", "1770–1843", "Romantic & 19th-c. Poetry", "Friedrich_Hölderlin", [
        ("Where danger is, grows the saving power also.",
         "Dove c'è il pericolo, cresce anche ciò che salva."),
        ("Poetically man dwells upon this earth.",
         "Poeticamente abita l'uomo su questa terra."),
    ]),
    ("Novalis", "1772–1801", "Romantic & 19th-c. Poetry", "Novalis", [
        ("Poetry heals the wounds inflicted by reason.",
         "La poesia guarisce le ferite inflitte dalla ragione."),
        ("The world must be made romantic; only thus will one find the original meaning again.",
         "Il mondo deve essere romanticizzato: così soltanto se ne ritroverà il senso originario."),
    ]),
    ("Antonio Machado", "1875–1939", "20th-Century Poetry", "Antonio_Machado", [
        ("Traveler, there is no path; the path is made by walking.",
         "Viandante, non esiste un sentiero: il sentiero si fa camminando."),
        ("Between living and dreaming there is a third thing: guessing it.",
         "Tra il vivere e il sognare c'è una terza cosa: l'intuire."),
    ]),
    ("Gabriela Mistral", "1889–1957", "20th-Century Poetry", "Gabriela_Mistral", [
        ("Where there is a tree to plant, plant it yourself; where there is an error to amend, amend it yourself.",
         "Dove c'è un albero da piantare, piantalo tu; dove c'è un errore da correggere, correggilo tu."),
        ("Many of the things we need can wait; the child cannot.",
         "Molte cose di cui abbiamo bisogno possono attendere; il bambino no."),
    ]),
    ("Bertolt Brecht", "1898–1956", "20th-Century Poetry", "Bertolt_Brecht", [
        ("Art is not a mirror held up to reality, but a hammer with which to shape it.",
         "L'arte non è uno specchio per riflettere il mondo, ma un martello per scolpirlo."),
        ("In the dark times, will there also be singing? Yes, there will also be singing about the dark times.",
         "Nei tempi bui si canterà ancora? Sì, si canterà anche dei tempi bui."),
    ]),
    ("W. H. Auden", "1907–1973", "20th-Century Poetry", "W._H._Auden", [
        ("Thousands have lived without love, not one without water.",
         "Migliaia di persone sono vissute senza amore, ma nessuna senza acqua."),
        ("A poet is, before anything else, a person who is passionately in love with language.",
         "Un poeta è prima di tutto una persona appassionatamente innamorata del linguaggio."),
    ]),
    ("E. E. Cummings", "1894–1962", "20th-Century Poetry", "E._E._Cummings", [
        ("It takes courage to grow up and become who you really are.",
         "Ci vuole coraggio per crescere e diventare chi sei veramente."),
        ("I carry your heart with me; I carry it in my heart.",
         "Porto il tuo cuore con me: lo porto nel mio cuore."),
    ]),
    ("Rudyard Kipling", "1865–1936", "Romantic & 19th-c. Poetry", "Rudyard_Kipling", [
        ("If you can keep your head when all about you are losing theirs, you'll be a Man, my son.",
         "Se saprai mantenere la calma quando tutti intorno la perdono, la terra sarà tua."),
        ("Words are, of course, the most powerful drug used by mankind.",
         "Le parole sono, naturalmente, la più potente magia usata dall'umanità."),
    ]),
    ("Guy de Maupassant", "1850–1893", "19th-Century Novel", "Guy_de_Maupassant", [
        ("Life is never as good or as bad as one thinks.",
         "La vita, vedete, non è mai tanto bella né tanto brutta quanto si crede."),
        ("It is our memory that makes our lives rich or barren.",
         "È la memoria a rendere la nostra vita ricca o deserta."),
    ]),
    ("Carlo Collodi", "1826–1890", "19th-Century Novel", "Carlo_Collodi", [
        ("Lies, my boy, are known in a moment: some have short legs, and others have a long nose.",
         "Le bugie, ragazzo mio, si riconoscono subito: alcune hanno le gambe corte, altre il naso lungo."),
        ("Every wooden puppet dreams of becoming a real human being.",
         "Ogni burattino custodisce il sogno di diventare un essere umano vero."),
    ]),
    ("Natsume Sōseki", "1867–1916", "20th-Century Novel", "Natsume_Sōseki", [
        ("Isn't the moon lovely tonight?",
         "Non è splendida la luna questa sera?"),
        ("Approach everything rationally, and you become harsh; pole along in the stream of emotions, and you will be swept away.",
         "Se affronti tutto con la sola ragione diventi rigido; se segui solo l'emozione vieni travolto."),
    ]),
    ("Yasunari Kawabata", "1899–1972", "20th-Century Novel", "Yasunari_Kawabata", [
        ("A single flower reveals more beauty than a hundred blossoms crowded together.",
         "Un solo fiore rivela più bellezza di cento fiori ammassati insieme."),
        ("In the silence of snow, even the faintest whisper of the heart becomes clear.",
         "Nel silenzio della neve anche il più lieve sussurro del cuore diventa limpido."),
    ]),
    ("Yukio Mishima", "1925–1970", "20th-Century Novel", "Yukio_Mishima", [
        ("Perfect purity is possible if you turn your life into a line of poetry written with a splash of blood.",
         "La bellezza autentica è sempre fragile come un istante irripetibile."),
    ]),
    ("Naguib Mahfouz", "1911–2006", "20th-Century Novel", "Naguib_Mahfouz", [
        ("You can tell whether a man is clever by his answers; you can tell whether a man is wise by his questions.",
         "Si capisce se un uomo è intelligente dalle risposte; se è saggio dalle domande."),
        ("Home is not where you were born; home is where all your attempts to escape cease.",
         "Casa non è dove sei nato: casa è il luogo dove cessano tutti i tuoi tentativi di fuggire."),
    ]),
    ("Natalia Ginzburg", "1916–1991", "20th-Century Novel", "Natalia_Ginzburg", [
        ("When we teach children, we must teach them the great virtues, not the small ones.",
         "Ai figli bisogna insegnare non le piccole virtù, ma le grandi."),
        ("Family words remain intact in memory long after the houses themselves are gone.",
         "Il lessico familiare resta intatto nella memoria molto dopo che le case sono scomparse."),
    ]),
    ("Gianni Rodari", "1920–1980", "20th-Century Novel", "Gianni_Rodari", [
        ("All uses of the word to everyone: not so that all may be artists, but so that no one may be a slave.",
         "Tutti gli usi della parola a tutti: non perché tutti siano artisti, ma perché nessuno sia schiavo."),
        ("Mistakes are necessary, useful as bread, and often even beautiful.",
         "Gli errori sono necessari, utili come il pane e spesso anche belli."),
    ]),
    ("Leonardo Sciascia", "1921–1989", "20th-Century Novel", "Leonardo_Sciascia", [
        ("Truth is at the bottom of a well: you look down and see the sun or the moon, but if you jump in, there is only water.",
         "La verità è in fondo a un pozzo: se guardi giù vedi il sole o la luna, ma se ti butti c'è solo acqua."),
        ("Literature is the most enduring form of civil conscience.",
         "La letteratura è la forma più tenace della coscienza civile."),
    ]),
    ("Clarice Lispector", "1920–1977", "20th-Century Novel", "Clarice_Lispector", [
        ("I write as if to save somebody's life—probably my own.",
         "Scrivo come se dovessi salvare la vita di qualcuno: probabilmente la mia."),
        ("Until I cut away what is false, I cannot hear what is true.",
         "Solo quando spoglio le parole dal superfluo riesco a udire ciò che è vero."),
    ]),
    ("Chinua Achebe", "1930–2013", "20th-Century Novel", "Chinua_Achebe", [
        ("Until the lions have their own historians, the history of the hunt will always glorify the hunter.",
         "Finché i leoni non avranno i loro storici, la storia della caccia glorificherà sempre il cacciatore."),
        ("A storyteller creates the memory that the survivors must have.",
         "Il narratore custodisce la memoria senza la quale un popolo smarrisce la propria voce."),
    ]),
    ("Isabel Allende", "1942–", "20th-Century Novel", "Isabel_Allende", [
        ("Write what should not be forgotten.",
         "Scrivi ciò che non deve essere dimenticato."),
        ("We don't even know how strong we are until we are forced to bring that hidden strength forward.",
         "Non sappiamo quanto siamo forti finché la vita non ci costringe a scoprirlo."),
    ]),
]


def _norm(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def load_existing_quotes():
    existing_en = set()
    existing_it = set()
    for name in (
        "historical_quotes.json",
        "cinema_quotes.json",
        "music_art_quotes.json",
        "music_mainstream_quotes.json",
    ):
        p = QOTD_DIR / name
        if p.is_file():
            for q in json.loads(p.read_text(encoding="utf-8")):
                existing_en.add(_norm(q.get("quote", "")))
                existing_it.add(_norm(q.get("quote_it", "")))
    return existing_en, existing_it


def main():
    existing_en, existing_it = load_existing_quotes()
    seen_en = set(existing_en)
    seen_it = set(existing_it)

    records = []
    skipped = []
    next_id = 1089
    max_quotes = 400

    for author, years, role, wiki_title, quotes in LITERATURE_DATA:
        if not quotes or len(records) >= max_quotes:
            continue
        era_en, era_it = ROLE_LABELS[role]
        for q_en, q_it in quotes:
            if len(records) >= max_quotes:
                break
            ne, ni = _norm(q_en), _norm(q_it)
            if ne in seen_en or ni in seen_it:
                skipped.append((author, q_en))
                continue
            seen_en.add(ne)
            seen_it.add(ni)
            records.append({
                "id": next_id,
                "quote": q_en,
                "quote_it": q_it,
                "author": author,
                "years": years,
                "era": era_en,
                "era_it": era_it,
                "category": "literature",
                "role": role,
                "wikiTitle": wiki_title,
                "portrait_file": f"{wiki_title}.png",
                "preview_file": f"{next_id}.png",
            })
            next_id += 1

    print(f"Built {len(records)} unique literature & poetry quotes (skipped {len(skipped)} duplicates against existing collections).")
    if skipped:
        for a, q in skipped:
            print(f"  [DUP] {a}: {q}")

    JSON_PATH.write_text(json.dumps(records, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    js_content = (
        "// Auto-generated World Literature & Poetry Quotes fallback database\n"
        f"const LITERATURE_QUOTES = {json.dumps(records, indent=2, ensure_ascii=False)};\n"
    )
    JS_PATH.write_text(js_content, encoding="utf-8")
    print(f"Saved {JSON_PATH} & {JS_PATH} (IDs {records[0]['id']}..{records[-1]['id']}, {len({r['author'] for r in records})} unique authors)")


if __name__ == "__main__":
    main()
