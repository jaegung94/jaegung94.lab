"""한 종류의 책을 파는 주문 실습. 실행마다 빈 메모리 DB로 시작한다."""

import sqlite3
from contextlib import closing


def prepare(db):
    db.executescript("""
        CREATE TABLE inventory (
            product TEXT PRIMARY KEY,
            stock INTEGER NOT NULL CHECK (stock >= 0)
        );
        INSERT INTO inventory VALUES ('book', 5);
        CREATE TABLE orders (
            id INTEGER PRIMARY KEY,
            user_id TEXT NOT NULL,
            request_key TEXT NOT NULL,
            quantity INTEGER NOT NULL CHECK (quantity > 0),
            UNIQUE (user_id, request_key)
        );
    """)


def order(db, user, key, quantity):
    if type(quantity) is not int or quantity <= 0:
        raise ValueError("수량은 양의 정수여야 합니다")
    with db:
        created = db.execute("""
            INSERT INTO orders (user_id, request_key, quantity) VALUES (?, ?, ?)
            ON CONFLICT (user_id, request_key) DO NOTHING
        """, (user, key, quantity))
        if not created.rowcount:
            number, original = db.execute("""
                SELECT id, quantity FROM orders WHERE user_id = ? AND request_key = ?
            """, (user, key)).fetchone()
            if original != quantity:
                raise ValueError("같은 키에 다른 수량")
            return number

        updated = db.execute("""
            UPDATE inventory SET stock = stock - ?
            WHERE product = 'book' AND stock >= ?
        """, (quantity, quantity))
        if updated.rowcount != 1:
            raise ValueError("재고 부족")
        return created.lastrowid


def totals(db):
    return db.execute("""
        SELECT (SELECT count(*) FROM orders), stock
        FROM inventory WHERE product = 'book'
    """).fetchone()


def demo(db):
    order(db, "민지", "A", 2)  # 커밋 후 응답을 받지 못한 상황
    print("응답 유실 후 주문 수와 재고", totals(db))
    print("재전송으로 받은 주문 번호", order(db, "민지", "A", 2))
    assert totals(db) == (1, 3)
    for key, quantity, reason in [("A", 1, "같은 키에 다른 수량"), ("B", 4, "재고 부족")]:
        try:
            order(db, "민지", key, quantity)
        except ValueError as error:
            assert str(error) == reason
            print(reason, totals(db))
        else:
            raise AssertionError("주문이 거절되어야 합니다")
        assert totals(db) == (1, 3)
    print("새 구매의 주문 번호", order(db, "민지", "B", 2))
    assert totals(db) == (2, 1)
    print("최종 주문 수와 재고", totals(db))


if __name__ == "__main__":
    with closing(sqlite3.connect(":memory:")) as connection:
        prepare(connection)
        demo(connection)
