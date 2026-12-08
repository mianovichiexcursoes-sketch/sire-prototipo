"""Small reservation service for an existing SQLite database."""


def _user(conn, user_id):
    if user_id is None:
        return None
    return conn.execute(
        "SELECT id, role, agency_id FROM users WHERE id = ?", (user_id,)
    ).fetchone()


def reserve(conn, user_id, excursion_id, boarding_id):
    user = _user(conn, user_id)
    if user is None:
        return {"status": 401}
    if user["role"] != "PASSAGEIRO":
        return {"status": 403}

    conn.execute("BEGIN IMMEDIATE")
    try:
        excursion = conn.execute(
            "SELECT status, capacity FROM excursions WHERE id = ?",
            (excursion_id,),
        ).fetchone()
        if excursion is None or excursion["status"] != "PUBLICADA":
            conn.rollback()
            return {"status": 404}

        boarding = conn.execute(
            "SELECT excursion_id FROM boarding_points WHERE id = ?", (boarding_id,)
        ).fetchone()
        if boarding is None or boarding["excursion_id"] != excursion_id:
            conn.rollback()
            return {"status": 400}

        occupied = conn.execute(
            "SELECT COUNT(*) FROM reservations WHERE excursion_id = ?",
            (excursion_id,),
        ).fetchone()[0]
        if occupied >= excursion["capacity"]:
            conn.rollback()
            return {"status": 409}

        cursor = conn.execute(
            "INSERT INTO reservations (passenger_id, excursion_id, boarding_id) "
            "VALUES (?, ?, ?)",
            (user["id"], excursion_id, boarding_id),
        )
        reservation_id = int(cursor.lastrowid)
        conn.commit()
        return {"status": 201, "reservation_id": reservation_id}
    except BaseException:
        conn.rollback()
        raise


def mine(conn, user_id):
    user = _user(conn, user_id)
    if user is None:
        return {"status": 401}
    if user["role"] != "PASSAGEIRO":
        return {"status": 403}
    rows = conn.execute(
        "SELECT id, passenger_id, excursion_id, boarding_id FROM reservations "
        "WHERE passenger_id = ? ORDER BY id ASC",
        (user["id"],),
    ).fetchall()
    return {"status": 200, "items": [dict(row) for row in rows]}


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
        "SELECT id, passenger_id, excursion_id, boarding_id FROM reservations "
        "WHERE excursion_id = ? ORDER BY id ASC",
        (excursion["id"],),
    ).fetchall()
    return {"status": 200, "items": [dict(row) for row in rows]}
