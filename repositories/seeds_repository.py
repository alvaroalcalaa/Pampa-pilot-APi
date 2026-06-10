from app.core.d1_client import execute_query


def get_seeds_by_crop(crop: str):
    sql = """
    SELECT *
    FROM seeds
    WHERE crop = ?
    """
    return execute_query(sql, [crop])