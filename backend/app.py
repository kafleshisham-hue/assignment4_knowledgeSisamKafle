from flask import Flask
from flask_cors import CORS
import db
import routes

app = Flask(__name__)
CORS(app)

db.init_db()
app.register_blueprint(routes.bp)

if __name__ == "__main__":
    app.run(debug=True)
