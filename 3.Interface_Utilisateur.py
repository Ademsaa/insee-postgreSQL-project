import psycopg2
import psycopg2.extras



# ===== Connexion ===== #
print('Connexion à la base de données...')
USERNAME="jufonteneau"
PASSWORD="inutiledebz" 
try:
    conn = psycopg2.connect(host='pgsql', dbname=USERNAME,user=USERNAME,
    password=PASSWORD)
except Exception as e :

    exit("Connexion impossible à la base de données: " + str(e))
print('Connecté à la base de données')

cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)



# ===== Afficher la liste des regions ===== #
command = 'SELECT * FROM regions'
print('Exécution sur la base de données de la requête: ',command)
try:
    cur.execute(command)
except Exception as e :
    cur.close()
    conn.close()
    exit("error when running: " + command + " : " + str(e))
rows = cur.fetchall()
for r in rows:
    print(f"Région n°{r['reg']} : {r['libelle']}")



# ===== Choisir une region et en afficher les departements ===== # 
command = 'SELECT * FROM departements WHERE reg = %s'  
print(f"Saisissez le numéro de la région dont vous souhaitez connaître les départements :")
NumeroDeRegion = [input()]
try:
    cur.execute(command, NumeroDeRegion)
except Exception as e :
    cur.close()
    conn.close()
    exit("error when running: " + command + " : " + str(e))
resultats = cur.fetchall()
for i in resultats :
    print(f"Departement n°{i['dep']} : {i['libelle']}")



# ===== Choisir un département de la région et en afficher les années disponibles ===== # 
print(f"Saisissez le numéro du departement dont vous souhaitez connaître les années disponibles :")
NumeroDeDepartement = [input()]
command = "SELECT column_name, table_name FROM information_schema.columns WHERE table_name = 'evo_dep' OR table_name = 'dd_economie_departement' OR table_name = 'dd_social_departement' AND column_name LIKE '%20%'"  
ListeDesAnnees = []
try:
    cur.execute(command)
except Exception as e :
    cur.close()
    conn.close()
    exit("error when running: " + command + " : " + str(e))
resultats = cur.fetchall()
for i in resultats :
    ListeDesAnnees.append(i[0])
print(f"Voici les données disponibles :{ListeDesAnnees}")

# ===== Choix : Social ou economie ===== #

print(f"Voulez-vous consulter des données sociales ('s'), économiques ('e') ou d'évolution de la population (evo_pop)? ")
choix = input()
if choix not in ['e', 's', 'evo_pop'] :
    while choix not in ['e', 's', 'evo_pop'] :
        print("Saisie invalide veuillez réessayer")
        choix = input()
if choix == "e" :
    command = "SELECT column_name, table_name FROM information_schema.columns WHERE table_name = 'dd_economie_departement' AND column_name LIKE '%20%'"
if choix == "s" :
    command = "SELECT column_name, table_name FROM information_schema.columns WHERE table_name = 'dd_social_department' AND column_name LIKE '%20%'"
if choix == "evo_pop" :
    command = "SELECT column_name, table_name FROM information_schema.columns WHERE table_name = 'evo_dep' AND column_name LIKE '%20%'"
ListeDonneesAccessibles = []
try:
    cur.execute(command)
except Exception as e :
    cur.close()
    conn.close()
    exit("error when running: " + command + " : " + str(e))
resultats = cur.fetchall()
for i in resultats :
    ListeDonneesAccessibles.append(i[0])
print(f"Voici les années disponibles :{ListeDonneesAccessibles}")

# ===== Choix d'une année et affichage des données ===== # 
print("Choisissez une année précédemment citée :")
if choix == "e" :
    AnneeChoisie = "dd_economie_departement."+input()
    command = f"SELECT {AnneeChoisie} FROM dd_economie_departement JOIN departements d ON d.libelle = dd_economie_departement.regions WHERE dep = %s"
if choix == "s" :
    AnneeChoisie = "dd_social_departement."+input()
    command = f"SELECT {AnneeChoisie} FROM dd_social_departement JOIN departements d ON d.libelle = dd_social_departement.annee WHERE dep = %s"
if choix == "evo_pop" :
    AnneeChoisie = "evo_dep."+input()
    command = f"SELECT {AnneeChoisie} FROM evo_dep WHERE code = %s"
try:
    cur.execute(command, NumeroDeDepartement)
except Exception as e :
    cur.close()
    conn.close()
    exit("error when running: " + command + " : " + str(e))
resultats = cur.fetchall()
for i in resultats :
    print(f"Voici les données stockées concernant le département selectionné :{i}")

# ===== Fermeture de la connexion à la base de données ===== #
cur.close()
conn.commit()
conn.close()
print("La connexion PostgreSQL est fermée")