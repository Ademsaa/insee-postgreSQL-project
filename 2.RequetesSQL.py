import psycopg2
import psycopg2.extras
import pandas as pd

# Connexion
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

# ===== 1 Velo 1% - 4% 2022 ===== #
command1 = 'SELECT regions , velo_2022 FROM dd_economie_departement WHERE velo_2022 BETWEEN 1 AND 4 ORDER BY velo_2022 DESC' # 
try:
    cur.execute(command1)
except Exception as e :
    cur.close()
    conn.close()
    exit("error when running: " + command1 + " : " + str(e))
result = cur.fetchall()
for r in result :
    print (f"Le département {r['regions']} a un taux d'utilisation du vélo de : {r['velo_2022']}% en 2022")

df1 = pd.read_sql(command1, conn)

# ===== 2 Part diplomé > 78 et taux emploi ===== #
command2 = 'SELECT regions, te_2014, te_2022, part_des_diplomés FROM dd_economie_departement WHERE part_des_diplomés >= 78' # 
try:
    cur.execute(command2)
except Exception as e :
    cur.close()
    conn.close()
    exit("error when running: " + command2 + " : " + str(e))
result = cur.fetchall()
for r in result :
    print (f"Le département {r['regions']} a une part de diplomés de {r['part_des_diplomés']} sachant que ses taux d'emploi sont de {r['te_2014']} en 2014 et {r['te_2022']} en 2022")

df2 = pd.read_sql(command2, conn)

# ===== 3 Afficher diff esperance de vie H/F en 2019 pour tous les départements de la région au taux pauvreté le plus fort en 2018 ===== # MARCHE PAS 
command3 = "SELECT d.libelle, s.evh2019 - s.evf2019 AS difference FROM dd_social_department s JOIN departements d ON d.libelle = s.annee JOIN regions r ON r.reg = d.reg WHERE r.libelle = (SELECT r2.annee FROM dd_social_region r2 ORDER BY r2.taux_pauvrete_2018 DESC LIMIT 1);" 
try:
    cur.execute(command3)
except Exception as e :
    cur.close()
    conn.close()
    exit("error when running: " + command3 + " : " + str(e))
result = cur.fetchall()
print(result)
for r in result :
    print (f"Voici les differences d'esperance de vie Hommes/Femmes pour le département {['d.libelle']} : {r['difference']}")

df3 = pd.read_sql(command3, conn)

# =====  4 Estimation population 2023 evh >= 80 ===== # 
command4 = 'SELECT d.annee, d.evh2024, e.estimation_pop_2023_million, e.department FROM dd_social_department d JOIN evo_dep e ON e.department = d.annee WHERE d.evh2024 >= 80' # 
try:
    cur.execute(command4)
except Exception as e :
    cur.close()
    conn.close()
    exit("error when running: " + command4 + " : " + str(e))
result = cur.fetchall()
for r in result :
    print (f"L'estimation de la population en 2023 vaut {r['estimation_pop_2023_million']} pour le departement {r['department']} dont l'esperance de vie des hommes est de {r['evh2024']}")
df4 = pd.read_sql(command4, conn)

# ===== 5 ===== # 
command5 = 'SELECT annee, t1.evh2024, t1.evf2024, t2.ta_2019, t2.pes_2022 FROM dd_social_region t1 JOIN dd_economie_regions t2 ON t2.regions = t1.annee WHERE ta_2019 <= 73.5 AND pes_2022 > 10' # 
try:
    cur.execute(command5)
except Exception as e :
    cur.close()
    conn.close()
    exit("error when running: " + command5 + " : " + str(e))
result = cur.fetchall()
for r in result :
    print (f"La region {r['annee']} affiche une espérance de vie des Hommes de {r['evh2024']} et des Femmes de {r['evf2024']} en 2024, pour un taux d'activité de {r['ta_2019']} en 2019 et un Poids de l'économie de {r['pes_2022']} en 2022")

df5 = pd.read_sql(command5, conn)

# ===== 6 ===== # 
#Positif :
command6P = 'SELECT e.totale_1, e.department, d.libelle, d.reg, r.libelle, r.reg FROM evo_dep e JOIN departements d ON d.libelle = e.department JOIN regions r ON r.reg = d.reg WHERE d.reg IN (SELECT d.reg FROM evo_dep e JOIN departements d ON d.libelle = e.department GROUP BY d.reg HAVING MIN(e.totale_1) > 0)'
try:
    cur.execute(command6P)
except Exception as e :
    cur.close()
    conn.close()
    exit("error when running: " + command6P + " : " + str(e))
result = cur.fetchall()
for r in result :
    print(r)
    print (f"La region {r['libelle']} a une variation relative annuelle > 0 avec {r['totale_1']}")
df6P = pd.read_sql(command6P, conn)

#Negatif :
command6N = 'SELECT e.totale_1, e.department, d.libelle, d.reg, r.libelle, r.reg FROM evo_dep e JOIN departements d ON d.libelle = e.department JOIN regions r ON r.reg = d.reg WHERE d.reg IN (SELECT d.reg FROM evo_dep e JOIN departements d ON d.libelle = e.department GROUP BY d.reg HAVING MAX(e.totale_1) < 0)'
try:
    cur.execute(command6N)
except Exception as e :
    cur.close()
    conn.close()
    exit("error when running: " + command6N + " : " + str(e))
result = cur.fetchall()
for r in result :
    print(r)
    print (f"La region {r['libelle']} a une variation relative annuelle < 0 avec {r['totale_1']}")
df6N = pd.read_sql(command6N, conn)

with open("resultats.html", "w", encoding="utf-8") as res : 
    res.write(f"""<!DOCTYPE html>
<meta charset='utf-8'>

<br>1. Afficher la liste des départements ou le part de vélo dans les transport domicile-travail en 2022 était compris entre 1% et 4 %, classés du plus fort taux au plus faible.<br>
{df1.to_html(index=False)}
Requête : {command1}<br>

<br>2. Quels sont les départements dont la région avait une Part des diplomés strictement supérieure à 78 % en 2017 ? Afficher aussi le taux d'emploi en 2017 et 2022 pour ces départements<br>
{df2.to_html(index=False)}
Requête : {command2}<br>

<br>3. Afficher la différence entre l’espérance de vie des hommes et des femmes en 2019 pour tous les départements de la région ayant le plus grand taux de pauvreté en 2018.<br>
{df3.to_html(index=False)}
Requête : {command3}<br>

<br>4. Quelle est l’estimation de population en 2023 de tous les départements ou l’espérance de vie des hommes était supérieure ou égale à 80 ans en 2024<br>
{df4.to_html(index=False)}
Requête : {command4}<br>

<br>5. Quelle était l’espérance de vie des femmes et des hommes en 2024 dans les régions ou le taux d’activité était inférieur ou égal a 73.5% en 2019 et ou le Poids de l'économie sociale dans les emplois salariés du territoire était de plus de 10% (strictement) en 2022.<br>
{df5.to_html(index=False)}
Requête : {command5}<br>

<br>6-Positif. Quelles sont les régions pour lesquelles l'ensemble de leur départements ont une variation relative annuelle 2020-2023 (en %) totale positive ?<br>
{df6P.to_html(index=False)}
Requête : {command6P}<br>

<br>6-Negatif. Meme question avec la meme variation negative?<br>
{df6N.to_html(index=False)}
Requête : {command6N}<br>
""")


# Fermeture de la connexion à la base de données
cur.close()
conn.commit()
conn.close()
print("La connexion PostgreSQL est fermée")