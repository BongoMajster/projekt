from flask import Flask, url_for, request, redirect, render_template, flash
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SECRET_KEY'] = "KluczTrudnyDoZlamania"

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///data/car_ads_portal.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)


class Offer(db.Model):
	__tablename__ = "offers"

	id = db.Column(db.Integer, primary_key=True)
	brand = db.Column(db.String(100))
	price = db.Column(db.Integer)
	user = db.Column(db.String(100))

	def __repr__(self):
		return f"<Offer {self.id} {self.brand} {self.price}>"


class CarBrand:
	def __init__(self, code, name, logo):
		self.code = code
		self.name = name
		self.logo = logo

	def __repr__(self):
		return f'<CarBrand {self.code}>'


class CarBrandsOffer:

	def __init__(self):
		self.brands = []
		self.denied_codes = []

	def load_offer(self):
		self.brands.append(CarBrand("BMW", "BMW", 'cars/bmw.svg'))
		self.brands.append(CarBrand("Audi", "Audi", 'cars/audi.svg'))
		self.brands.append(CarBrand("Toyota", "Toyota", 'cars/toyota.svg'))
		self.brands.append(CarBrand("Mercedes", "Mercedes", 'cars/mercedes.svg'))

		self.denied_codes.append('LADA')

	def get_by_code(self, code):
		for brand in self.brands:
			if brand.code == code:
				return brand

		return CarBrand("UNKNOWN", "Unknown", "cars/unknown.svg")


@app.route("/")
def index():
	return render_template('index.html')


@app.route('/offer/<string:brand>/<int:price>')
def offer(brand, price):
	return render_template(
		"exchange_offer.html",
		brand=brand,
		price=price
	)


@app.route("/create_offer", methods=['GET', 'POST'])
def create_offer():
	offer_helper = CarBrandsOffer()
	offer_helper.load_offer()

	if request.method == 'GET':
		return render_template('create_offer.html', offer=offer_helper)

	flash("Debug: starting process in POST mode")
	brand = request.form.get("brand", "BMW")
	price = request.form.get("price", "0")

	if brand in offer_helper.denied_codes:
		flash(f"The brand {brand} cannot be accepted")
	else:
		flash(f"Request to process: {brand} was accepted")

	new_offer = Offer(brand=brand, price=int(price), user='admin')
	db.session.add(new_offer)
	db.session.commit()

	return render_template(
		"exchange_offer.html",
		brand=brand,
		price=price,
		offer_info=offer_helper.get_by_code(brand)
	)


@app.route("/history")
def history():
	offers = Offer.query.all()
	return render_template("history.html", offers=offers)


@app.route("/edit_offer/<int:offer_id>", methods=['GET', 'POST'])
def edit_offer(offer_id):
	spinner = CarBrandsOffer()
	spinner.load_offer()

	offer = Offer.query.get(offer_id)
	if offer is None:
		flash("No such offer!")
		return redirect(url_for('history'))

	if request.method == "GET":
		return render_template("edit_offer.html", offer=offer, spinner=spinner)

	flash("Debug: starting process in POST mode")
	brand = request.form.get("brand", "BMW")
	price = request.form.get("price", "0")

	if brand in spinner.denied_codes:
		flash(f"The brand {brand} cannot be accepted")
	else:
		flash(f"Request to process: {brand} was accepted")

	offer.brand = brand
	offer.price = int(price)
	offer.user = 'admin'
	db.session.commit()

	flash("Transaction was updated")
	return redirect(url_for('history'))


@app.route("/delete_offer/<int:offer_id>", methods=["POST"])
def delete_offer(offer_id):
	offer = Offer.query.get(offer_id)
	if offer:
		db.session.delete(offer)
		db.session.commit()

	return redirect(url_for('history'))


if __name__ == '__main__':
	with app.app_context():
		db.create_all()  # tworzy tabelę jeśli nie istnieje
	app.run(debug=True, port=5001)
