from app.core.d1_client import execute_query


def get_all_lots():
    sql = """
    SELECT id, name, crop, area, lat, lon
    FROM lots
    """
    return execute_query(sql)


def get_lot_by_id(lot_id: int):
    sql = """
    SELECT *
    FROM lots
    WHERE id = ?
    """
    results = execute_query(sql, [lot_id])
    return results[0] if results else None