from flask import Flask, render_template, request, redirect, jsonify
from flaskext.mysql import MySQL

app = Flask(__name__)

# Configuration MySQL
app.config['MYSQL_DATABASE_HOST'] = 'localhost'
app.config['MYSQL_DATABASE_PORT'] = 3306
app.config['MYSQL_DATABASE_USER'] = 'root'
app.config['MYSQL_DATABASE_PASSWORD'] = 'pass_root'
app.config['MYSQL_DATABASE_DB'] = 'db_persons'

mysql = MySQL()
mysql.init_app(app)

# Route principale : affiche toutes les personnes
@app.route('/')
def index():
    conn = mysql.connect()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM person")
    data = cursor.fetchall()
    cursor.close()
    return render_template('index.html', persons=data)

# Route pour afficher le formulaire d'ajout
@app.route('/formAdd')
def formAdd():
    return render_template('formAdd.html')

# Route pour traiter l'ajout d'une personne
@app.route('/addPerson', methods=['POST'])
def addPerson():
    try:
        nom = request.form['valNom']
        prenom = request.form['valPrenom']
        points = request.form['valPoints']

        conn = mysql.connect()
        cursor = conn.cursor()

        # Récupérer le dernier ID pour incrémenter
        cursor.execute("SELECT MAX(id) FROM person")
        result = cursor.fetchone()
        
        if result and result[0] is not None:
            new_id = result[0] + 1
        else:
            new_id = 1

        cursor.execute("INSERT INTO person (id, nom, prenom, points) VALUES (%s, %s, %s, %s)", 
                       (new_id, nom, prenom, points))
        conn.commit()
        cursor.close()
        conn.close()
        
        print(f"Personne ajoutée : ID={new_id}, Nom={nom}, Prénom={prenom}, Points={points}")
        return redirect('/')
        
    except Exception as e:
        print(f"ERREUR dans addPerson: {e}")
        return f"Erreur lors de l'ajout : {e}", 500
# Route pour afficher le formulaire de modification
@app.route('/formUpdate')
def formUpdate():
    return render_template('formUpdate.html')

# Route pour traiter la modification
@app.route('/updatePerson', methods=['POST'])
def updatePerson():
    id = request.form['valid']
    nom = request.form['valNom']
    prenom = request.form['valPrenom']
    points = request.form['valPoints']

    conn = mysql.connect()
    cursor = conn.cursor()
    cursor.execute("UPDATE person SET nom=%s, prenom=%s, points=%s WHERE id=%s", (nom, prenom, points, id))
    conn.commit()
    cursor.close()
    return redirect('/')

# Route pour afficher le formulaire de suppression
@app.route('/formDelete')
def formDelete():
    return render_template('formDelete.html')

# Route pour traiter la suppression
@app.route('/deletePerson', methods=['POST'])
def deletePerson():
    id = request.form['valid']
    conn = mysql.connect()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM person WHERE id=%s", (id,))
    conn.commit()
    cursor.close()
    return redirect('/')

# Route pour afficher les données en JSON
@app.route('/dataJson')
def dataJson():
    conn = mysql.connect()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM person")
    data = cursor.fetchall()
    cursor.close()
    # Convertir en liste de dictionnaires
    persons_list = []
    for row in data:
        persons_list.append({
            'id': row[0],
            'nom': row[1],
            'prenom': row[2],
            'points': row[3]
        })
    return render_template('dataJson.html', data=persons_list)

if __name__ == '__main__':
    app.run(debug=True, port=5000)