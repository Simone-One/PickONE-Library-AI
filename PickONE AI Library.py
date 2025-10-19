import sqlite3
from datetime import datetime
import ollama
import time

# Setup ollama
client = ollama.Client()
model = "gemma3:4b"

# Crea o si connette al database (il file .db verrà creato automaticamente)
conn = sqlite3.connect("PickONE_DATABASE.db")
cursor = conn.cursor()

# Note
print("""
Note importanti:
Questo codice e questo programma è di proprietà di Simone Carassale. Uso illecito o non consentito di questo programma comporterà delle conseguenze.
Non è consentito modificare il programma e i relativi dati/file senza autorizzazione esplcita.
""")

# GUI
print("""
==============================================================================================================
==============================================================================================================
██████╗ ██╗ ██████╗██╗  ██╗ ██████╗ ███╗   ██╗███████╗    ██╗     ██╗██████╗ ██████╗  █████╗ ██████╗ ██╗   ██╗®
██╔══██╗██║██╔════╝██║ ██╔╝██╔═══██╗████╗  ██║██╔════╝    ██║     ██║██╔══██╗██╔══██╗██╔══██╗██╔══██╗╚██╗ ██╔╝
██████╔╝██║██║     █████╔╝ ██║   ██║██╔██╗ ██║█████╗      ██║     ██║██████╔╝██████╔╝███████║██████╔╝ ╚████╔╝ 
██╔═══╝ ██║██║     ██╔═██╗ ██║   ██║██║╚██╗██║██╔══╝      ██║     ██║██╔══██╗██╔══██╗██╔══██║██╔══██╗  ╚██╔╝  
██║     ██║╚██████╗██║  ██╗╚██████╔╝██║ ╚████║███████╗    ███████╗██║██████╔╝██║  ██║██║  ██║██║  ██║   ██║   
╚═╝     ╚═╝ ╚═════╝╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═══╝╚══════╝    ╚══════╝╚═╝╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝   ╚═╝   
==============================================================================================================
==============================================================================================================
██████╗  ██████╗ ██╗    ██╗███████╗██████╗ ███████╗██████╗     
██╔══██╗██╔═══██╗██║    ██║██╔════╝██╔══██╗██╔════╝██╔══██╗    
██████╔╝██║   ██║██║ █╗ ██║█████╗  ██████╔╝█████╗  ██║  ██║    
██╔═══╝ ██║   ██║██║███╗██║██╔══╝  ██╔══██╗██╔══╝  ██║  ██║    
██║     ╚██████╔╝╚███╔███╔╝███████╗██║  ██║███████╗██████╔╝    
╚═╝      ╚═════╝  ╚══╝╚══╝ ╚══════╝╚═╝  ╚═╝╚══════╝╚═════╝     
                                                               
██████╗ ██╗   ██╗     ██████╗ ███╗   ██╗███████╗     █████╗ ██╗®
██╔══██╗╚██╗ ██╔╝    ██╔═══██╗████╗  ██║██╔════╝    ██╔══██╗██║
██████╔╝ ╚████╔╝     ██║   ██║██╔██╗ ██║█████╗      ███████║██║
██╔══██╗  ╚██╔╝      ██║   ██║██║╚██╗██║██╔══╝      ██╔══██║██║
██████╔╝   ██║       ╚██████╔╝██║ ╚████║███████╗    ██║  ██║██║
╚═════╝    ╚═╝        ╚═════╝ ╚═╝  ╚═══╝╚══════╝    ╚═╝  ╚═╝╚═╝                                   by SimoneONE
==============================================================================================================
==============================================================================================================
""")


# Funzioni

# Funzione di Pulzia del valore dal database
def clear(variabile):
    variabile = str(variabile).replace("(", "").replace(")", "").replace('"', "").replace(",", "").replace("'", "")
    return variabile

# Funzione di controllo compatibilità basata su ONE AI®
def controllo_compatibilità(model, descrizione, titolo, autore, genere, trama):
    system_prompt = """
    Sei un bibliotecario esperto che assegna un valore di compatibilità tra una persona e un libro. 
    Devi rispondere SOLO e SOLTANTO con un numero intero tra 0 e 100. Non includere testo aggiuntivo, spiegazioni o punteggiatura.
    """
    user_prompt = f"""
    Analizza i seguenti dati e fornisci il valore di compatibilità:
    Persona:
    - Caratteristiche della persona: {descrizione}
    Libro:
    - Titolo del libro: {titolo}
    - Autore: {autore}
    - Genere: {genere}
    - Trama: {trama}
    """
    messages = [
    {'role': 'system', 'content': system_prompt},
    {'role': 'user', 'content': user_prompt}
    ]
    compatibilità = client.chat(model=model, messages=messages, options={'temperature': 0.1})['message']['content']
    compatibilità = "".join(c for c in compatibilità if c.isdigit())
    return compatibilità

# Creazioni delle tabelle del database

# Tabella per i libri
cursor.execute("""
CREATE TABLE IF NOT EXISTS libri (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    titolo TEXT NOT NULL,
    autore TEXT NOT NULL,
    genere TEXT,
    trama TEXT,
    numero_biblioteca TEXT UNIQUE NOT NULL,
    disponibile INTEGER DEFAULT 1
)
""")

# Tabella per gli utenti
cursor.execute("""
CREATE TABLE IF NOT EXISTS utenti (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    cognome TEXT NOT NULL,
    classe TEXT,
    descrizione TEXT,
    id_utente TEXT UNIQUE NOT NULL
)
""")

# Tabella per i prestiti
cursor.execute("""
CREATE TABLE IF NOT EXISTS prestiti (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    utente_id INTEGER,
    libro_id INTEGER,
    data_prestito TEXT DEFAULT CURRENT_TIMESTAMP,
    data_restituzione TEXT,
    stato TEXT DEFAULT 'attivo',
    FOREIGN KEY (utente_id) REFERENCES utenti (id),
    FOREIGN KEY (libro_id) REFERENCES libri (id)
)
""")

# Inserimento di libri e persone nel database se mancanti

# Insermineto libro "Il Nome della Rosa"
cursor.execute("""
INSERT OR IGNORE INTO libri (titolo, autore, genere, trama, numero_biblioteca, disponibile)
VALUES (?, ?, ?, ?, ?, ?)
""", ("Il Nome della Rosa", "Umberto Eco", "giallo", "Nel novembre 1327, in una cupa abbazia benedettina del Nord Italia, il giovane monaco Adso da Melk accompagna il sagace frate Guglielmo da Baskerville, incaricato di una delicata investigazione diplomatica. La narrazione si sviluppa attraverso sette intense giornate scandite dalla ritualità monastica, dove una serie di omicidi misteriosi si intrecciano con il labirintico mondo della biblioteca dell’abbazia, ricca di volumi proibiti e segreti letali. Guglielmo, ex inquisitore dotato di profondo acume logico e spirito razionale, analizza indizi criptici, tradizioni eretiche, comportamenti ambigui dei monaci e segnali nascosti tra le pagine antiche, arrivando a svelare verità oscure sull’avidità, la superstizione e la corruzione del potere ecclesiastico. Il romanzo alterna momenti di senso gotico, atmosfere misteriose e riflessioni argute sulla fede, la conoscenza, la manipolazione dell’informazione e la natura della verità—tematiche che lo rendono compatibile con profili che apprezzano il pensiero critico, l’introspezione, e le ambientazioni storiche ricche di suspense.", "1", "1")) 

# Iserimento libro "Harry Potter e la pietra filosofale"
cursor.execute("""
INSERT OR IGNORE INTO libri (titolo, autore, genere, trama, numero_biblioteca, disponibile)
VALUES (?, ?, ?, ?, ?, ?)
""", ("Harry Potter e la pietra filosofale", "J.K. Rowling", "fantasy", "Un giovane orfano sfortunato di nome Harry Potter vive una vita miserabile presso i suoi crudeli zii Dursley fino al suo undicesimo compleanno, quando scopre di essere un potente mago destinato a frequentare la prestigiosa scuola di magia di Hogwarts. La storia segue Harry mentre esplora il meraviglioso mondo magico, stringendo profonde amicizie con Ron Weasley e Hermione Granger, e scoprendo la tragica verità sulla morte dei suoi genitori per mano del malvagio Lord Voldemort. Durante il suo primo anno scolastico, Harry deve affrontare pericolose sfide per proteggere la leggendaria Pietra Filosofale da chi vuole usarla per scopi oscuri. Profilo di compatibilità: Ideale per lettori che apprezzano storie di crescita personale, avventure magiche, amicizia, e lotta tra bene e male. Contiene elementi di mistero, suspense e scoperta di sé. Adatto a chi cerca narrativa coinvolgente con protagonisti coraggiosi e mondi immaginativi. Raccomandato per profili interessati a fantasy accessibile, temi di appartenenza e destino, con toni prevalentemente ottimistici nonostante elementi drammatici.", "2", "1"))

# Inserimento persona "Simone Carassale"
cursor.execute("""
INSERT OR IGNORE INTO utenti (nome, cognome, classe, descrizione, id_utente)
VALUES (?, ?, ?, ?, ?)
""", ("Simone", "Carassale", "3E", "Gli piacciono i libri investigativi storici e AMA i gialli e i libri cupi.", "1"))

# Selezione del nome
cursor.execute("""
SELECT nome FROM utenti
""")
nome1 = cursor.fetchone()
nome1 = clear(nome1)

# Selezione del cognome
cursor.execute("""
SELECT cognome FROM utenti
""")
cognome1 = cursor.fetchone()
cognome1 = clear(cognome1)

# Selezione della classe
cursor.execute("""
SELECT classe FROM utenti
""")
classe1 = cursor.fetchone()
classe1 = clear(classe1)

# Selezione della descrizione
cursor.execute("""
SELECT descrizione FROM utenti
""")
descrizione1 = cursor.fetchone()
descrizione1 = clear(descrizione1)

# GUI UTENTE
print(f"""

----- UTENTE -----
Nome utente: {nome1}
Cognome utente: {cognome1}
Classe utente: {classe1}
Descrizione utente: {descrizione1}
------------------
""")

# Richiesta libro, GUI RICERCA
print(f"""

----- CERCA LIBRO -----
{nome1}, cerca un libro e ONE AI® calcolerà quanto sarà compatibile in base al tuo profilo.
""")
nome = input(">>> ")
print(f"""
Cerco libro che nel titolo contiene: "{nome}"...""")
time.sleep(2)

# Selezione del titolo
cursor.execute("""
SELECT titolo FROM libri WHERE titolo LIKE ?
""", (f"%{nome}%",))
titolo1 = cursor.fetchone()
titolo1 = clear(titolo1)

# Selezione dell'autore
cursor.execute("""
SELECT autore FROM libri WHERE titolo LIKE ?
""", (f"%{nome}%",))
autore1 = cursor.fetchone()
autore1 = clear(autore1)

# Selezione del genere
cursor.execute("""
SELECT genere FROM libri WHERE titolo LIKE ?
""", (f"%{nome}%",))
genere1 = cursor.fetchone()
genere1 = clear(genere1)

# Selezione della trama
cursor.execute("""
SELECT trama FROM libri WHERE titolo LIKE ?
""", (f"%{nome}%",))
trama1 = cursor.fetchone()
trama1 = clear(trama1)

# GUI LIBRO
print(f"""
{nome1},
Ecco le informazioni sul libro trovato:
- Titolo: {titolo1}
- Autore: {autore1}
- Genere: {genere1}

Ecco la trama di {titolo1}:
{trama1}
------------------
""")

# Chiamata funzione compatibilità AI, GUI CONTROLLO COMPATIBILITÀ
print("""

----- CONTROLLO COMPATIBILITÀ powered by ONE AI® ------
Il controllo di compatibilità basato sulla tecnologia ONE AI®
è in corso, potrebbero essere necessari alcuni secondi...
""")
num_compatibilità = controllo_compatibilità(model, descrizione1, titolo1, autore1, genere1, trama1)
print(f"""Compatibilità con il libro: {num_compatibilità}%
""")
num_compatibilità_int = int(num_compatibilità)
if num_compatibilità_int < 20:
    print("██░░░░░░░░░░░░░░░░░")
elif num_compatibilità_int < 30 and num_compatibilità_int >= 20:
    print("████░░░░░░░░░░░░░░")
elif num_compatibilità_int < 40 and num_compatibilità_int >= 30:
    print("██████░░░░░░░░░░░░")
elif num_compatibilità_int < 50 and num_compatibilità_int >= 40:
    print("████████░░░░░░░░░░")
elif num_compatibilità_int < 60 and num_compatibilità_int >= 50:
    print("██████████░░░░░░░░")
elif num_compatibilità_int < 70 and num_compatibilità_int >= 60:
    print("████████████░░░░░░")
elif num_compatibilità_int < 80 and num_compatibilità_int >= 70:
    print("██████████████░░░░")
elif num_compatibilità_int < 90 and num_compatibilità_int >= 80:
    print("████████████████░░")
elif num_compatibilità_int < 100 and num_compatibilità_int >= 90:
    print("█████████████████░")
elif num_compatibilità_int == 100:
    print("██████████████████")
print("-------------------------------------------------------")

# Operazioni di chiusura per evitare di corrompere il database

# Salvataggio
conn.commit()
# Chiusura
conn.close()