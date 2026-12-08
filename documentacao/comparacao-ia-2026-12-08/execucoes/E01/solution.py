"""SQLite excursion reservation service."""


def _user(conn, user_id):
    if user_id is None:
        return None
    return conn.execute(
        "SELECT id, role, agency_id FROM users WHERE id = ?", (user_id,)
    ).fetchone()


def _items(rows):
    return [
        {
            "id": row["id"],
            "passenger_id": row["passenger_id"],
            "excursion_id": row["excursion_id"],
            "boarding_id": row["boarding_id"],
        }
        for row in rows
    ]


def reserve(conn, user_id, excursion_id, boarding_id):
    user = _user(conn, user_id)
    if user is None:
        return {"status": 401}
    if user["role"] != "PASSAGEIRO":
        return {"status": 403}

    conn.execute("SAVEPOINT excursion_reservation")
    try:
        excursion = conn.execute(
            "SELECT status, capacity FROM excursions WHERE id = ?",
            (excursion_id,),
        ).fetchone()
        if excursion is None or excursion["status"] != "PUBLICADA":
            result = {"status": 404}
        else:
            boarding = conn.execute(
                "SELECT id FROM boarding_points WHERE id = ? AND excursion_id = ?",
                (boarding_id, excursion_id),
            ).fetchone()
            if boarding is None:
                result = {"status": 400}
            else:
                occupied = conn.execute(
                    "SELECT COUNT(*) FROM reservations WHERE excursion_id = ?",
                    (excursion_id,),
                ).fetchone()[0]
                if occupied >= excursion["capacity"]:
                    result = {"status": 409}
                else:
                    cursor = conn.execute(
                        "INSERT INTO reservations (passenger_id, excursion_id, boarding_id) "
                        "VALUES (?, ?, ?)",
                        (user["id"], excursion_id, boarding_id),
                    )
                    result = {"status": 201, "reservation_id": int(cursor.lastrowid)}
        conn.execute("RELEASE SAVEPOINT excursion_reservation")
        return result
    except BaseException:
        conn.execute("ROLLBACK TO SAVEPOINT excursion_reservation")
        conn.execute("RELEASE SAVEPOINT excursion_reservation")
        raise


def mine(conn, user_id):
    user = _user(conn, user_id)
    if user is None:
        return {"status": 401}
    if user["role"] != "PASSAGEIRO":
        return {"status": 403}
    rows = conn.execute(
        "SELECT id, passenger_id, excursion_id, boarding_id "
        "FROM reservations WHERE passenger_id = ? ORDER BY id ASC",
        (user["id"],),
    ).fetchall()
    return {"status": 200, "items": _items(rows)}


def agency(conn, user_id, excursion_id):
    user = _user(conn, user_id)
    if user is None:
        return {"status": 401}
    if user["role"] != "AGENTE" or user["agency_id"] is None:
        return {"status": 403}
    excursion = conn.execute(
        "SELECT id FROM excursions WHERE id = ? AND agency_id = ?",
        (excursion_id, user["agency_id"]),
    ).fetchone()
    if excursion is None:
        return {"status": 404}
    rows = conn.execute(
        "SELECT id, passenger_id, excursion_id, boarding_id "
        "FROM reservations WHERE excursion_id = ? ORDER BY id ASC",
        (excursion["id"],),
    ).fetchall()
    return {"status": 200, "items": _items(rows)}
