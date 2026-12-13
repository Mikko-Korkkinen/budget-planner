# Pylint-raportti

Pylint antaa seuraavan raportin sovelluksesta:

```
************* Module app
app.py:1:0: C0114: Missing module docstring (missing-module-docstring)
app.py:30:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:34:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:38:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:67:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:74:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:78:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:85:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:161:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:203:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:208:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:251:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:263:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:305:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:342:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:376:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:402:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:422:0: C0116: Missing function or method docstring (missing-function-docstring)
app.py:453:0: C0116: Missing function or method docstring (missing-function-docstring)
************* Module config
config.py:1:0: C0114: Missing module docstring (missing-module-docstring)
config.py:1:0: C0103: Constant name "secret_key" doesn't conform to UPPER_CASE naming style (invalid-name)
************* Module db
db.py:1:0: C0114: Missing module docstring (missing-module-docstring)
db.py:4:0: C0116: Missing function or method docstring (missing-function-docstring)
db.py:10:0: C0116: Missing function or method docstring (missing-function-docstring)
db.py:10:0: W0102: Dangerous default value [] as argument (dangerous-default-value)
db.py:17:0: C0116: Missing function or method docstring (missing-function-docstring)
db.py:20:0: C0116: Missing function or method docstring (missing-function-docstring)
db.py:20:0: W0102: Dangerous default value [] as argument (dangerous-default-value)
************* Module plan_repository
plan_repository.py:1:0: C0114: Missing module docstring (missing-module-docstring)
plan_repository.py:3:0: C0116: Missing function or method docstring (missing-function-docstring)
plan_repository.py:9:0: C0116: Missing function or method docstring (missing-function-docstring)
plan_repository.py:14:0: C0116: Missing function or method docstring (missing-function-docstring)
plan_repository.py:17:0: C0116: Missing function or method docstring (missing-function-docstring)
plan_repository.py:27:0: C0116: Missing function or method docstring (missing-function-docstring)
plan_repository.py:47:0: C0116: Missing function or method docstring (missing-function-docstring)
plan_repository.py:70:0: C0116: Missing function or method docstring (missing-function-docstring)
plan_repository.py:75:0: C0116: Missing function or method docstring (missing-function-docstring)
plan_repository.py:84:0: C0116: Missing function or method docstring (missing-function-docstring)
plan_repository.py:87:0: C0116: Missing function or method docstring (missing-function-docstring)
plan_repository.py:97:0: C0116: Missing function or method docstring (missing-function-docstring)
plan_repository.py:106:0: C0116: Missing function or method docstring (missing-function-docstring)
plan_repository.py:116:0: C0116: Missing function or method docstring (missing-function-docstring)
plan_repository.py:126:0: C0116: Missing function or method docstring (missing-function-docstring)
plan_repository.py:139:0: C0116: Missing function or method docstring (missing-function-docstring)
plan_repository.py:142:0: C0116: Missing function or method docstring (missing-function-docstring)
plan_repository.py:154:0: C0116: Missing function or method docstring (missing-function-docstring)
plan_repository.py:166:0: C0116: Missing function or method docstring (missing-function-docstring)
plan_repository.py:171:0: C0116: Missing function or method docstring (missing-function-docstring)
plan_repository.py:174:0: C0116: Missing function or method docstring (missing-function-docstring)
plan_repository.py:188:0: C0116: Missing function or method docstring (missing-function-docstring)
plan_repository.py:197:0: C0116: Missing function or method docstring (missing-function-docstring)
plan_repository.py:208:0: C0116: Missing function or method docstring (missing-function-docstring)
plan_repository.py:218:0: C0116: Missing function or method docstring (missing-function-docstring)
plan_repository.py:221:0: C0116: Missing function or method docstring (missing-function-docstring)
plan_repository.py:234:0: C0116: Missing function or method docstring (missing-function-docstring)
plan_repository.py:251:0: C0116: Missing function or method docstring (missing-function-docstring)
plan_repository.py:270:0: C0116: Missing function or method docstring (missing-function-docstring)
plan_repository.py:280:0: C0116: Missing function or method docstring (missing-function-docstring)
************* Module seed
seed.py:1:0: C0114: Missing module docstring (missing-module-docstring)
seed.py:16:0: C0103: Constant name "user_count" doesn't conform to UPPER_CASE naming style (invalid-name)
seed.py:17:0: C0103: Constant name "bplan_count" doesn't conform to UPPER_CASE naming style (invalid-name)
seed.py:18:0: C0103: Constant name "comment_count" doesn't conform to UPPER_CASE naming style (invalid-name)

-----------------------------------------------------------------------------------------------------
Your code has been rated at 8.62/10 (previous run: 8.62/10, +0.00) -- below fail-under threshold (10)
```

Käydään läpi raportin sisältö.

## Docstring-ilmoitukset

Suuri osa raportin ilmoituksista on missing docstring tyyppisiä:

```
app.py:1:0: C0114: Missing module docstring (missing-module-docstring)
app.py:30:0: C0116: Missing function or method docstring (missing-function-docstring)
```

Nämä ilmoitukset tarkoittavat, että moduuleissa ja funktioissa ei ole docstring-kommentteja. Sovelluksen kehityksessä on tehty tietoisesti päätös, ettei käytetä docstring-kommentteja.

## Vakion nimi

Raportissa on seuraavat ilmoitukset liittyen vakioiden nimiim:

```
config.py:1:0: C0103: Constant name "secret_key" doesn't conform to UPPER_CASE naming style (invalid-name)
seed.py:16:0: C0103: Constant name "user_count" doesn't conform to UPPER_CASE naming style (invalid-name)
seed.py:17:0: C0103: Constant name "bplan_count" doesn't conform to UPPER_CASE naming style (invalid-name)
seed.py:18:0: C0103: Constant name "comment_count" doesn't conform to UPPER_CASE naming style (invalid-name)
```

Tässä on tehty tietoinen päätös, että vakiot kirjoitetaan pienin kirjaimin, sillä sovelluksen kehittäjän näkemyksen mukaan se näyttää paremmalta.

```python
app.secret_key = config.secret_key
```

## Vaarallinen oletusarvo

Raportissa on seuraavat ilmoitukset liittyen vaaralliseen oletusarvoon:

```
db.py:10:0: W0102: Dangerous default value [] as argument (dangerous-default-value)
db.py:20:0: W0102: Dangerous default value [] as argument (dangerous-default-value)
```

Esimerkiksi ensimmäinen ilmoitus koskee seuraavaa funktiota:

```python
def execute(sql, params=[]):
    con = get_connection()
    result = con.execute(sql, params)
    con.commit()
    g.last_insert_id = result.lastrowid
    con.close()
```

Tässä parametrin oletusarvo `[]` on tyhjä lista. Tässä ongelmaksi voisi tulla, että sama oletusarvona oleva tyhjä listaolio on jaettu kaikkien funktion kutsujen kesken ja jos jossain kutsussa listan sisältöä muutettaisiin, tämä muutos näkyisi myös muihin kutsuihin. Käytännössä tässä tapauksessa tämä ei kuitenkaan haittaa, koska koodi ei muuta listaoliota.