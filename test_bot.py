import unittest
from bot import connect, reply, SERVICES, TEAM, days, TIMES


class BookingTest(unittest.TestCase):
    def test_booking(self):
        db, sessions = connect(":memory:"), {}
        def send(client, msg):
            return reply(db, client, msg, sessions)[0]
        for client in (1, 2):
            for text in ["Book a visit", SERVICES[0], TEAM[0], days()[0], TIMES[0]]:
                send(client, text)
        self.assertIn("Booked!", send(1, "Confirm booking"))
        self.assertIn("taken", send(2, "Confirm booking"))
        send(2, "Cancel #1")
        self.assertIn("#1", send(1, "My bookings"))
        self.assertIn("No upcoming", send(1, "Cancel #1"))
        db.close()


if __name__ == "__main__":
    unittest.main()

