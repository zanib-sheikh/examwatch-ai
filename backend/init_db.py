from database import Base, engine, SessionLocal
from models import Student, Seat

Base.metadata.create_all(bind=engine)

def seed():
    db = SessionLocal()
    try:
        if db.query(Student).count() == 0:
            students = [
                Student(name="Zanib Zubair", roll_no="302-221129", class_section="BSSE 7th B"),
                Student(name="Mahnoor Rafique", roll_no="302-221130", class_section="BSSE 7th B"),
                Student(name="Ali Student", roll_no="302-221131", class_section="BSSE 7th B"),
                Student(name="Sara Student", roll_no="302-221132", class_section="BSSE 7th B"),
            ]
            db.add_all(students)
        if db.query(Seat).count() == 0:
            seats = [
                Seat(seat_id="A1", room_id="ROOM-101", x1=80, y1=120, x2=300, y2=300, student_roll_no="302-221129"),
                Seat(seat_id="A2", room_id="ROOM-101", x1=340, y1=120, x2=560, y2=300, student_roll_no="302-221130"),
                Seat(seat_id="B1", room_id="ROOM-101", x1=80, y1=340, x2=300, y2=560, student_roll_no="302-221131"),
                Seat(seat_id="B2", room_id="ROOM-101", x1=340, y1=340, x2=560, y2=560, student_roll_no="302-221132"),
            ]
            db.add_all(seats)
        db.commit()
    finally:
        db.close()

if __name__ == "__main__":
    seed()
    print("Database created and seeded.")
