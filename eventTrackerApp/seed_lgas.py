import csv
from eventTrackerApp import create_app, db
from eventTrackerApp.models import LGA

app = create_app()

def seed_lgas():
    with app.app_context():
        with open('nigeria_lgas.csv', newline='', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)

            inserted = 0
            skipped = 0

            for row in reader:
                state_id = int(row['state_id'])
                lga_name = row['lga_name'].strip()

                # Prevent duplicates
                exists = LGA.query.filter_by(
                    state_id=state_id,
                    lga_name=lga_name
                ).first()

                if exists:
                    skipped += 1
                    continue

                lga = LGA(
                    state_id=state_id,
                    lga_name=lga_name
                )
                db.session.add(lga)
                inserted += 1

            db.session.commit()

            print(f"✅ LGAs inserted: {inserted}")
            print(f"⚠️ LGAs skipped (duplicates): {skipped}")


if __name__ == "__main__":
    seed_lgas()
